# -*- coding: utf-8 -*-
"""主窗口"""
import os
import customtkinter as ctk
from theme import COLORS
from db import Database
from sidebar import Sidebar
from note_list import NoteList
from note_detail import NoteDetailModal, NoteDetailSidebar
from note_editor import NoteEditor


class App(ctk.CTk):
    """DevNotes 主窗口"""
    
    DB_PATH = os.path.join(os.path.expanduser("~"), ".qclaw", "devnotes_v2", "devnotes.db")
    
    def __init__(self):
        super().__init__()
        
        # 数据库
        self.db = Database(self.DB_PATH)
        
        # 窗口配置
        self.title("DevNotes v2")
        self.geometry("1100x700")
        self.minsize(800, 500)
        self.configure(fg_color=COLORS["bg_dark"])
        
        # 详情页引用
        self._detail_window = None  # 模态窗口
        self._detail_panel = None   # 侧边栏面板
        
        # 布局
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        self._build_sidebar()
        self._build_note_list()
        self._bind_shortcuts()
    
    def _build_sidebar(self):
        self.sidebar = Sidebar(
            self,
            db=self.db,
            on_select=self._on_category_select,
            on_change=self._on_category_change,
            defer_load=True,  # 延迟加载
        )
        self.sidebar.grid(row=0, column=0, sticky="ns")
    
    def _build_note_list(self):
        self.note_list = NoteList(
            self,
            db=self.db,
            on_note_click=self._on_note_click,
            on_note_add=self._on_note_add,
            on_note_edit=self._on_note_edit,
            on_note_delete=self._on_note_delete,
        )
        self.note_list.grid(row=0, column=1, sticky="nsew")
        
        # 恢复视图模式
        view_mode = self.db.get_setting("view_mode", "grid")
        self.note_list.set_view_mode(view_mode)
        
        # 现在可以加载分类了
        self.sidebar.load_categories()
    
    def _bind_shortcuts(self):
        self.bind("<Control-n>", lambda e: self._on_note_add())
        self.bind("<Control-f>", lambda e: self.note_list.focus_search())
        self.bind("<Escape>", lambda e: self._close_detail())
    
    # ───────── 事件处理 ─────────
    
    def _on_category_select(self, category_id: int):
        self.note_list.set_category(category_id)
    
    def _on_category_change(self):
        self.note_list.refresh()
    
    def _on_note_click(self, note):
        """点击便签"""
        mode = self.db.get_setting("detail_mode", "modal")
        if mode == "sidebar":
            self._show_sidebar_detail(note)
        else:
            self._show_modal_detail(note)
    
    def _on_note_add(self):
        NoteEditor(self, db=self.db, on_save=lambda _: self.note_list.refresh())
    
    # ───────── 详情页 ─────────
    
    def _show_modal_detail(self, note):
        """显示模态详情页"""
        # 关闭旧的
        if self._detail_window:
            try:
                self._detail_window.destroy()
            except:
                pass
            self._detail_window = None
        
        # 创建新的
        self._detail_window = NoteDetailModal(
            self, db=self.db, note=note,
            on_edit=self._on_note_edit,
            on_delete=self._on_note_delete,
            on_close=self._on_modal_close,
        )
    
    def _show_sidebar_detail(self, note):
        """显示侧边栏详情页"""
        if self._detail_panel:
            # 已有面板，切换内容
            self._detail_panel.load_note(note)
        else:
            # 创建新面板
            self._detail_panel = NoteDetailSidebar(
                self, db=self.db, note=note,
                on_edit=self._on_note_edit,
                on_delete=self._on_note_delete,
                on_close=self._on_sidebar_close,
            )
            self._detail_panel.grid(row=0, column=2, sticky="ns")
    
    def _on_modal_close(self):
        """模态窗口关闭回调"""
        self._detail_window = None
    
    def _on_sidebar_close(self):
        """侧边栏关闭回调"""
        if self._detail_panel:
            self._detail_panel.destroy()
            self._detail_panel = None
    
    def _close_detail(self):
        """关闭详情页"""
        if self._detail_window:
            try:
                self._detail_window.destroy()
            except:
                pass
            self._detail_window = None
        
        if self._detail_panel:
            self._detail_panel.destroy()
            self._detail_panel = None
    
    def _on_note_edit(self, note):
        """编辑便签"""
        self._close_detail()
        NoteEditor(self, db=self.db, note=note, on_save=lambda _: self.note_list.refresh())
    
    def _on_note_delete(self, note_id: int):
        """删除便签"""
        self._close_detail()
        self.note_list.refresh()
    
    def destroy(self):
        try:
            self.db.close()
        except:
            pass
        super().destroy()
