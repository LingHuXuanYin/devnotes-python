# -*- coding: utf-8 -*-
"""侧边栏 - 分类列表"""
import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
from theme import COLORS
from db import Category


class Sidebar(ctk.CTkFrame):
    """侧边栏"""
    
    def __init__(self, master, db, on_select=None, on_change=None, defer_load=False):
        super().__init__(master, width=200, fg_color=COLORS["bg_card"], corner_radius=0)
        self.db = db
        self.on_select = on_select
        self.on_change = on_change
        
        self._selected_id = None
        self._cat_buttons = {}
        
        self._build_ui()
        
        if not defer_load:
            self.load_categories()
    
    def _build_ui(self):
        # 标题
        title = ctk.CTkLabel(
            self, text="DevNotes",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=COLORS["text_primary"],
        )
        title.pack(pady=(20, 16), padx=16, anchor="w")
        
        # 分隔线
        ctk.CTkFrame(self, height=1, fg_color=COLORS["border"]).pack(fill="x", padx=16)
        
        # 分类容器
        self.cat_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.cat_frame.pack(fill="both", expand=True, pady=8)
        
        # 底部：新建分类按钮
        add_btn = ctk.CTkButton(
            self, text="+ 新建分类",
            fg_color="transparent",
            text_color=COLORS["text_secondary"],
            hover_color=COLORS["bg_dark"],
            anchor="w",
            command=self._add_category,
        )
        add_btn.pack(fill="x", padx=8, pady=(8, 16))
    
    def load_categories(self):
        """加载分类列表"""
        # 清空旧的
        for btn in self._cat_buttons.values():
            btn.destroy()
        self._cat_buttons.clear()
        
        # "全部" 分类（不可删除重命名）
        all_btn = self._create_all_button()
        self._cat_buttons[0] = all_btn
        
        # 实际分类
        for cat in self.db.get_categories():
            btn = self._create_cat_button(cat)
            self._cat_buttons[cat.id] = btn
        
        # 默认选中"全部"
        if self._selected_id is None:
            self._select(0)

    def refresh_counts(self):
        """刷新所有分类的便签计数（不重建列表）"""
        all_btn = self._cat_buttons.get(0)
        if all_btn:
            total = self.db.count_notes()
            all_btn.configure(text=f"📋 全部  {total}")
        for cat_id, btn in self._cat_buttons.items():
            if cat_id == 0:
                continue
            # text 格式: "{icon} {name}  {count}" — 取 icon 部分
            text = btn.cget("text")
            parts = text.strip().split("  ")   # 双空格分隔 name 和 count
            icon_part = parts[0] if parts else "📁"
            count = self.db.count_notes(cat_id)
            btn.configure(text=f"{icon_part}  {count}")
    
    def _create_all_button(self):
        """创建「全部」按钮"""
        total = self.db.count_notes()
        btn = ctk.CTkButton(
            self.cat_frame,
            text=f"📋 全部  {total}",
            fg_color="transparent",
            text_color=COLORS["text_secondary"],
            hover_color=COLORS["bg_dark"],
            anchor="w",
            height=36,
            command=lambda: self._select(0),
        )
        btn.pack(fill="x", padx=8, pady=2)
        return btn
    
    def _create_cat_button(self, cat: Category):
        """创建分类按钮（支持右键菜单）"""
        count = self.db.count_notes(cat.id)
        btn = ctk.CTkButton(
            self.cat_frame,
            text=f"{cat.icon} {cat.name}  {count}",
            fg_color="transparent",
            text_color=COLORS["text_secondary"],
            hover_color=COLORS["bg_dark"],
            anchor="w",
            height=36,
            command=lambda: self._select(cat.id),
        )
        btn.pack(fill="x", padx=8, pady=2)
        
        # 右键菜单
        def show_context_menu(event):
            ctx = tk.Menu(btn, tearoff=0,
                          bg=COLORS["bg_card"], fg=COLORS["text_primary"],
                          activebackground=COLORS["accent"],
                          activeforeground=COLORS["text_primary"])
            ctx.add_command(label="重命名",
                            command=lambda: self._rename_category(cat))
            ctx.add_command(label="删除",
                            command=lambda: self._delete_category(cat))
            ctx.tk_popup(event.x_root, event.y_root)
        
        btn.bind("<Button-3>", show_context_menu)
        return btn
    
    def _select(self, cat_id: int):
        """选中分类"""
        for cid, btn in self._cat_buttons.items():
            if cid == cat_id:
                btn.configure(fg_color=COLORS["accent"],
                              text_color=COLORS["text_primary"])
            else:
                btn.configure(fg_color="transparent",
                              text_color=COLORS["text_secondary"])
        
        self._selected_id = cat_id
        if self.on_select:
            self.on_select(cat_id if cat_id > 0 else None)
    
    def _add_category(self):
        """新建分类"""
        dialog = ctk.CTkInputDialog(text="输入分类名称：", title="新建分类")
        name = dialog.get_input()
        if name and name.strip():
            self.db.add_category(name.strip())
            self.load_categories()
            if self.on_change:
                self.on_change()
    
    def _rename_category(self, cat: Category):
        """重命名分类"""
        dialog = ctk.CTkInputDialog(
            text=f"输入新名称（当前：{cat.name}）：",
            title="重命名分类",
        )
        new_name = dialog.get_input()
        if new_name and new.strip():
            self.db.update_category(cat.id, name=new_name.strip())
            self.load_categories()
            if self.on_change:
                self.on_change()
    
    def _delete_category(self, cat: Category):
        """删除分类"""
        notes = self.db.get_notes(category_id=cat.id)
        
        if notes:
            choice = messagebox.askyesnocancel(
                "删除分类",
                f"分类「{cat.name}」下有 {len(notes)} 条便签。\n\n"
                f"选择「是」：删除便签\n"
                f"选择「否」：转移到「无分类」\n"
                f"选择「取消」：不删除",
            )
            if choice is None:
                return
            if choice:
                for note in notes:
                    self.db.delete_note(note.id)
            else:
                for note in notes:
                    self.db.update_note(note.id, category_id=None)
        
        self.db.delete_category(cat.id)
        if self._selected_id == cat.id:
            self._select(0)
        self.load_categories()
        if self.on_change:
            self.on_change()
