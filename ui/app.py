# -*- coding: utf-8 -*-
"""主窗口 - 顶部导航栏 + 内嵌设置布局"""
import os
import customtkinter as ctk
from theme import COLORS, apply_theme
from db import Database
from sidebar import Sidebar
from note_list import NoteList
from note_detail import NoteDetailModal, NoteDetailSidebar
from note_editor import NoteEditor
from settings_panel import SettingsPanel


class App(ctk.CTk):
    """DevNotes 主窗口"""

    DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "devnotes.db")

    def __init__(self):
        super().__init__()

        # 数据库
        self.db = Database(self.DB_PATH)

        # 主题初始化（优先读数据库设置，再同步 COLORS 字典）
        import customtkinter as ctk
        saved_theme = self.db.get_setting("theme", "dark")
        ctk.set_appearance_mode(saved_theme)
        apply_theme()

        # 窗口配置
        self.title("DevNotes v2")
        self.geometry("1100x700")
        self.minsize(800, 500)
        self.configure(fg_color=COLORS["bg_dark"])

        # 详情页引用
        self._detail_window = None
        self._detail_panel = None

        # 视图状态
        self._current_view = "notes"  # "notes" | "settings"

        # 布局
        self._build_header()
        self._build_body()

        self._bind_shortcuts()

    # ───────── 顶部导航栏 ─────────

    def _build_header(self):
        """顶部导航栏"""
        # underline 位置根据当前视图决定
        underline_x = 100 if self._current_view == "notes" else 168
        underline_w = 0.05 if self._current_view == "notes" else 0.05
        self.header = ctk.CTkFrame(self, height=48, fg_color=COLORS["bg_card"], corner_radius=0)
        self.header.pack(fill="x", side="top")
        self.header.pack_propagate(False)

        # Logo
        logo = ctk.CTkLabel(
            self.header, text="📋 DevNotes",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=COLORS["text_primary"],
        )
        logo.pack(side="left", padx=16, pady=0)

        # 导航 Tab
        nav = ctk.CTkFrame(self.header, fg_color="transparent")
        nav.pack(side="left", padx=(40, 0))

        self.notes_tab = ctk.CTkButton(
            nav, text="便签",
            fg_color="transparent",
            text_color=COLORS["accent"],
            hover_color=COLORS["bg_dark"],
            font=ctk.CTkFont(size=14, weight="bold"),
            width=60,
            command=lambda: self._switch_view("notes"),
        )
        self.notes_tab.pack(side="left", padx=(0, 4))

        self.settings_tab = ctk.CTkButton(
            nav, text="设置",
            fg_color="transparent",
            text_color=COLORS["text_secondary"],
            hover_color=COLORS["bg_dark"],
            font=ctk.CTkFont(size=14),
            width=60,
            command=lambda: self._switch_view("settings"),
        )
        self.settings_tab.pack(side="left")

        # 搜索框（右侧，仅便签视图显示）
        self.search_entry = ctk.CTkEntry(
            self.header,
            placeholder_text="全局搜索... (Ctrl+F)",
            width=220,
            fg_color=COLORS["bg_dark"],
            border_color=COLORS["border"],
            text_color=COLORS["text_primary"],
            placeholder_text_color=COLORS["text_muted"],
        )
        self.search_entry.pack(side="right", padx=16, pady=8)
        self.search_entry.bind("<KeyRelease>", lambda e: self._on_search())

        # Tab 下划线（用于指示当前选中的 Tab）
        self.tab_underline = ctk.CTkFrame(self.header, height=2, fg_color=COLORS["accent"])
        self.tab_underline.place(x=underline_x, rely=0.96, anchor="nw", relwidth=underline_w)

    def _switch_view(self, view: str):
        """切换便签/设置视图"""
        self._current_view = view

        # 更新 Tab 样式
        if view == "notes":
            self.notes_tab.configure(
                text_color=COLORS["accent"],
                font=ctk.CTkFont(size=14, weight="bold"),
            )
            self.settings_tab.configure(
                text_color=COLORS["text_secondary"],
                font=ctk.CTkFont(size=14),
            )
            # 移动下划线
            self.tab_underline.place(x=100, rely=0.96, anchor="nw", relwidth=0.05)
        else:
            self.settings_tab.configure(
                text_color=COLORS["accent"],
                font=ctk.CTkFont(size=14, weight="bold"),
            )
            self.notes_tab.configure(
                text_color=COLORS["text_secondary"],
                font=ctk.CTkFont(size=14),
            )
            self.tab_underline.place(x=168, rely=0.96, anchor="nw", relwidth=0.05)

        self._update_body()

    def _on_search(self):
        keyword = self.search_entry.get().strip()
        if hasattr(self, 'note_list') and self._current_view == "notes":
            self.note_list.search_var.set(keyword)
            self.note_list.refresh()

    # ───────── 主内容区 ─────────

    def _build_body(self):
        """主内容区（侧边栏 + 主区域）"""
        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.pack(fill="both", expand=True, side="top")
        self.body.grid_rowconfigure(0, weight=1)
        self.body.grid_columnconfigure(0, weight=0)
        self.body.grid_columnconfigure(1, weight=1)
        self.body.grid_columnconfigure(2, weight=0)

        # 侧边栏
        self.sidebar = Sidebar(
            self.body, db=self.db,
            on_select=self._on_category_select,
            on_change=self._on_category_change,
            defer_load=True,
        )
        self.sidebar.grid(row=0, column=0, sticky="ns")

        # 主区域容器（便签列表或设置面板）
        self.main_container = ctk.CTkFrame(self.body, fg_color="transparent")
        self.main_container.grid(row=0, column=1, sticky="nsew")
        self.main_container.grid_rowconfigure(0, weight=1)
        self.main_container.grid_columnconfigure(0, weight=1)

        self._update_body()

        # 加载分类
        self.sidebar.load_categories()

    def _update_body(self):
        """根据当前视图刷新主内容区"""
        for child in self.main_container.winfo_children():
            child.destroy()

        if self._current_view == "settings":
            # 隐藏侧边栏，显示设置面板
            self.sidebar.grid_forget()
            self.main_container.grid_columnconfigure(0, weight=1)
            panel = SettingsPanel(self.main_container, self.db, on_theme_change=self._refresh_theme)
            panel.grid(row=0, column=0, sticky="nsew")
        else:
            # 显示侧边栏 + 便签列表
            self.sidebar.grid(row=0, column=0, sticky="ns")
            self.note_list = NoteList(
                self.main_container, db=self.db,
                on_note_click=self._on_note_click,
                on_note_add=self._on_note_add,
                on_note_edit=self._on_note_edit,
                on_note_delete=self._on_note_delete,
            )
            self.note_list.grid(row=0, column=0, sticky="nsew")

            # 恢复视图模式
            view_mode = self.db.get_setting("view_mode", "grid")
            self.note_list.set_view_mode(view_mode)

    # ───────── 事件 ─────────

    def _on_category_select(self, category_id: int):
        if hasattr(self, 'note_list') and self._current_view == "notes":
            self.note_list.set_category(category_id)

    def _on_category_change(self):
        if hasattr(self, 'note_list') and self._current_view == "notes":
            self.note_list.refresh()

    def _on_note_click(self, note):
        mode = self.db.get_setting("detail_mode", "modal")
        if mode == "sidebar":
            self._show_sidebar_detail(note)
        else:
            self._show_modal_detail(note)

    def _on_note_add(self):
        NoteEditor(self, self.db, on_save=lambda _: self._after_note_change())

    # ───────── 详情页 ─────────

    def _show_modal_detail(self, note):
        if self._detail_window:
            try:
                self._detail_window.destroy()
            except:
                pass
            self._detail_window = None

        self._detail_window = NoteDetailModal(
            self, db=self.db, note=note,
            on_edit=self._on_note_edit,
            on_delete=self._on_note_delete,
            on_close=self._on_modal_close,
        )

    def _show_sidebar_detail(self, note):
        if self._detail_panel:
            self._detail_panel.load_note(note)
        else:
            self._detail_panel = NoteDetailSidebar(
                self.body, db=self.db, note=note,
                on_edit=self._on_note_edit,
                on_delete=self._on_note_delete,
                on_close=self._on_sidebar_close,
            )
            self._detail_panel.grid(row=0, column=2, sticky="ns")

    def _on_modal_close(self):
        self._detail_window = None

    def _on_sidebar_close(self):
        if self._detail_panel:
            self._detail_panel.destroy()
            self._detail_panel = None
            self.body.grid_columnconfigure(2, weight=0)

    def _close_detail(self):
        if self._detail_window:
            try:
                self._detail_window.destroy()
            except:
                pass
            self._detail_window = None
        if self._detail_panel:
            self._detail_panel.destroy()
            self._detail_panel = None
            self.body.grid_columnconfigure(2, weight=0)
            self.body.grid_columnconfigure(1, weight=1)

    def _on_note_edit(self, note):
        self._close_detail()
        NoteEditor(self, self.db, note=note,
                   on_save=lambda _: self._after_note_change())

    def _on_note_delete(self, note_id: int):
        self._close_detail()
        self._after_note_change()

    def _after_note_change(self):
        """便签增/删/改后，刷新列表 + 侧边栏计数"""
        if hasattr(self, 'note_list') and self._current_view == "notes":
            self.note_list.refresh()
        if hasattr(self, 'sidebar'):
            self.sidebar.refresh_counts()

    # ───────── 快捷键 ─────────

    # ───────── 主题热切换 ─────────

    def _refresh_theme(self):
        """重建窗口主体以应用新主题配色（不退出不重启）"""
        # 1. 关闭所有详情页
        self._close_detail()
        # 2. 更新 COLORS 字典
        apply_theme()
        # 3. 刷新窗口背景
        self.configure(fg_color=COLORS["bg_dark"])
        # 4. 重建 header
        self.header.destroy()
        self._build_header()
        # 5. 重建 body（自动刷新当前视图）
        self.body.destroy()
        self._build_body()

    # ───────── 快捷键 ─────────

    def _bind_shortcuts(self):
        self.bind("<Control-n>", lambda e: self._on_note_add())
        self.bind("<Control-f>", lambda e: (self.search_entry.focus(), print("focus")) or self.search_entry.focus_set())
        self.bind("<Escape>", lambda e: self._close_detail())
        self.bind("<Control-comma>", lambda e: self._switch_view("settings"))

    def destroy(self):
        try:
            self.db.close()
        except:
            pass
        super().destroy()