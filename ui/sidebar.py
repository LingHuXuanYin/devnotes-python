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
        self.master_widget = master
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
    
    def _create_all_button(self):
        """创建「全部」按钮"""
        btn = ctk.CTkButton(
            self.cat_frame,
            text="📋 全部",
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
        btn = ctk.CTkButton(
            self.cat_frame,
            text=f"{cat.icon} {cat.name}",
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
            menu = tk.Menu(btn, tearoff=0, bg=COLORS["bg_card"], fg=COLORS["text_primary"],
                          activebackground=COLORS["accent"], activeforeground=COLORS["text_primary"])
            menu.add_command(label="重命名", command=lambda: self._rename_category(cat))
            menu.add_command(label="删除", command=lambda: self._delete_category(cat))
            menu.tk_popup(event.x_root, event.y_root)
        
        btn.bind("<Button-3>", show_context_menu)
        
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
        if new_name and new_name.strip():
            self.db.update_category(cat.id, name=new_name.strip())
            self.load_categories()
            if self.on_change:
                self.on_change()
    
    def _delete_category(self, cat: Category):
        """删除分类"""
        # 检查该分类下是否有便签
        notes = self.db.get_notes(category_id=cat.id)
        
        if notes:
            # 有便签，提示转移或删除
            choice = messagebox.askyesnocancel(
                "删除分类",
                f"分类「{cat.name}」下有 {len(notes)} 条便签。\n\n"
                f"选择「是」：删除便签\n"
                f"选择「否」：转移到「无分类」\n"
                f"选择「取消」：不删除"
            )
            
            if choice is None:  # 取消
                return
            
            if choice:  # 删除便签
                for note in notes:
                    self.db.delete_note(note.id)
            else:  # 转移到无分类
                for note in notes:
                    self.db.update_note(note.id, category_id=None)
        
        # 删除分类
        self.db.delete_category(cat.id)
        
        # 如果删除的是当前选中，更新选中
        if self._selected_id == cat.id:
            self._select(0)
        
        self.load_categories()
        if self.on_change:
            self.on_change()


