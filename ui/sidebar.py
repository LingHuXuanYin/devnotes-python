# -*- coding: utf-8 -*-
"""侧边栏 - 分类列表"""
import customtkinter as ctk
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
        
        # "全部" 分类
        all_btn = self._create_cat_button(0, "全部", "📋", None)
        self._cat_buttons[0] = all_btn
        
        # 实际分类
        for cat in self.db.get_categories():
            btn = self._create_cat_button(cat.id, cat.name, cat.icon, cat.color)
            self._cat_buttons[cat.id] = btn
        
        # 默认选中"全部"
        if self._selected_id is None:
            self._select(0)
    
    def _create_cat_button(self, cat_id: int, name: str, icon: str, color: str):
        btn = ctk.CTkButton(
            self.cat_frame,
            text=f"{icon} {name}",
            fg_color="transparent",
            text_color=COLORS["text_secondary"],
            hover_color=COLORS["bg_dark"],
            anchor="w",
            height=36,
            command=lambda: self._select(cat_id),
        )
        btn.pack(fill="x", padx=8, pady=2)
        return btn
    
    def _select(self, cat_id: int):
        """选中分类"""
        # 更新样式
        for cid, btn in self._cat_buttons.items():
            if cid == cat_id:
                btn.configure(
                    fg_color=COLORS["accent"],
                    text_color=COLORS["text_primary"],
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=COLORS["text_secondary"],
                )
        
        self._selected_id = cat_id
        
        # 回调
        if self.on_select:
            self.on_select(cat_id if cat_id > 0 else None)
    
    def _add_category(self):
        """新建分类"""
        dialog = ctk.CTkInputDialog(
            text="输入分类名称：",
            title="新建分类",
        )
        name = dialog.get_input()
        if name:
            self.db.add_category(name)
            self.load_categories()
            if self.on_change:
                self.on_change()
