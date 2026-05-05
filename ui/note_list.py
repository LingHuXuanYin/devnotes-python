# -*- coding: utf-8 -*-
"""便签列表"""
import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
from theme import COLORS
from db import Note


class NoteList(ctk.CTkFrame):
    """便签列表"""
    
    def __init__(self, master, db, on_note_click=None, on_note_add=None,
                 on_note_edit=None, on_note_delete=None):
        super().__init__(master, fg_color=COLORS["bg_dark"])
        self.db = db
        self.on_note_click = on_note_click
        self.on_note_add = on_note_add
        self.on_note_edit = on_note_edit
        self.on_note_delete = on_note_delete
        
        self._category_id = None
        self._view_mode = "grid"
        self._notes = []
        
        self._build_ui()
    
    def _build_ui(self):
        # 顶部工具栏
        toolbar = ctk.CTkFrame(self, fg_color="transparent", height=48)
        toolbar.pack(fill="x", padx=16, pady=(12, 8))
        
        # 搜索框
        self.search_var = ctk.StringVar()
        self.search_var.trace("w", lambda *_: self.refresh())
        
        search = ctk.CTkEntry(
            toolbar,
            placeholder_text="搜索便签...",
            textvariable=self.search_var,
            width=240,
            fg_color=COLORS["bg_card"],
            border_color=COLORS["border"],
        )
        search.pack(side="left")
        self.search_entry = search
        
        # 右侧：视图切换 + 新建按钮
        right = ctk.CTkFrame(toolbar, fg_color="transparent")
        right.pack(side="right")
        
        # 视图切换
        self.view_seg = ctk.CTkSegmentedButton(
            right,
            values=["网格", "列表"],
            command=self._on_view_change,
            fg_color=COLORS["bg_card"],
            selected_color=COLORS["accent"],
            selected_hover_color=COLORS["accent_hover"],
        )
        self.view_seg.set("网格")
        self.view_seg.pack(side="left", padx=(0, 8))
        
        # 新建按钮
        add_btn = ctk.CTkButton(
            right, text="+ 新建",
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            command=self.on_note_add,
        )
        add_btn.pack(side="left")
        
        # 内容区域
        self.content = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.content.pack(fill="both", expand=True, padx=16)
        
        # 初始加载
        self.refresh()
    
    def set_category(self, category_id: int):
        self._category_id = category_id
        self.refresh()
    
    def set_view_mode(self, mode: str):
        self._view_mode = mode
        self.view_seg.set("网格" if mode == "grid" else "列表")
        self._render()  # 同步刷新视图
    
    def focus_search(self):
        self.search_entry.focus_set()
    
    def refresh(self):
        """刷新列表"""
        search = self.search_var.get().strip()
        self._notes = self.db.get_notes(self._category_id, search or None)
        self._render()
    
    def _render(self):
        """渲染便签列表"""
        for child in self.content.winfo_children():
            child.destroy()
        
        if not self._notes:
            empty = ctk.CTkLabel(
                self.content,
                text="暂无便签\n点击「+ 新建」创建第一条",
                text_color=COLORS["text_muted"],
                font=ctk.CTkFont(size=14),
            )
            empty.pack(pady=60)
            return
        
        if self._view_mode == "grid":
            self._render_grid()
        else:
            self._render_list()
    
    def _render_grid(self):
        """网格视图"""
        cols = 3
        for i, note in enumerate(self._notes):
            row = i // cols
            col = i % cols
            card = NoteCard(
                self.content, note=note,
                on_click=self.on_note_click,
                on_edit=self.on_note_edit,
                on_delete=self._handle_delete,
            )
            card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
        
        for col in range(cols):
            self.content.grid_columnconfigure(col, weight=1)
    
    def _render_list(self):
        """列表视图"""
        for note in self._notes:
            card = NoteListCard(
                self.content, note=note,
                on_click=self.on_note_click,
                on_edit=self.on_note_edit,
                on_delete=self._handle_delete,
            )
            card.pack(fill="x", pady=4)
    
    def _handle_delete(self, note):
        """删除便签（带确认）"""
        if messagebox.askyesno("删除确认", f"确定删除便签「{note.title}」？"):
            self.db.delete_note(note.id)
            self.refresh()
            if self.on_note_delete:
                self.on_note_delete(note.id)
    
    def _on_view_change(self, value):
        self._view_mode = "grid" if value == "网格" else "list"
        self.db.set_setting("view_mode", self._view_mode)
        self._render()


class NoteCard(ctk.CTkFrame):
    """便签卡片（网格）"""
    
    def __init__(self, master, note, on_click=None, on_edit=None, on_delete=None):
        super().__init__(master, fg_color=COLORS["bg_card"], corner_radius=8, width=280, height=160)
        self.note = note
        self.on_click = on_click
        self.on_edit = on_edit
        self.on_delete = on_delete
        
        self._build_ui()
        self._bind_all()
    
    def _bind_all(self):
        """绑定所有事件到自身和所有子控件"""
        # hover
        self.bind("<Enter>", lambda e: self.configure(fg_color=COLORS["bg_card_hover"]))
        self.bind("<Leave>", lambda e: self.configure(fg_color=COLORS["bg_card"]))
        # 左键点击
        self.bind("<Button-1>", lambda e: self._do_click())
        # 右键菜单
        self.bind("<Button-3>", self._show_context_menu)
        
        # 遍历所有子控件绑定相同事件
        def bind_child(w):
            w.bind("<Button-1>", lambda e: self._do_click())
            w.bind("<Button-3>", self._show_context_menu)
            for child in w.winfo_children():
                bind_child(child)
        
        for child in self.winfo_children():
            bind_child(child)
    
    def _build_ui(self):
        # 标题
        title = ctk.CTkLabel(
            self, text=self.note.title,
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLORS["text_primary"],
            wraplength=250, anchor="w",
        )
        title.pack(fill="x", padx=12, pady=(12, 4))
        
        # 预览
        if self.note.preview:
            preview = ctk.CTkLabel(
                self, text=self.note.preview,
                font=ctk.CTkFont(size=12),
                text_color=COLORS["text_secondary"],
                wraplength=250, anchor="w",
            )
            preview.pack(fill="x", padx=12, pady=(0, 8))
        
        # 底部：标签 + 时间
        bottom = ctk.CTkFrame(self, fg_color="transparent")
        bottom.pack(fill="x", padx=12, pady=(4, 12))
        
        tags = self.note.tag_list[:3]
        if tags:
            tag_text = " ".join(f"#{t}" for t in tags)
            tag_label = ctk.CTkLabel(
                bottom, text=tag_text,
                font=ctk.CTkFont(size=10),
                text_color=COLORS["accent"],
            )
            tag_label.pack(side="left")
        
        time_text = self.note.updated_at[5:10] if self.note.updated_at else ""
        if time_text:
            time_label = ctk.CTkLabel(
                bottom, text=time_text,
                font=ctk.CTkFont(size=10),
                text_color=COLORS["text_muted"],
            )
            time_label.pack(side="right")
    
    def _do_click(self):
        if self.on_click:
            self.on_click(self.note)
    
    def _show_context_menu(self, event):
        ctx = tk.Menu(self, tearoff=0,
                      bg=COLORS["bg_card"], fg=COLORS["text_primary"],
                      activebackground=COLORS["accent"],
                      activeforeground=COLORS["text_primary"])
        ctx.add_command(label="查看", command=self._do_click)
        ctx.add_command(label="编辑", command=self._do_edit)
        ctx.add_separator()
        ctx.add_command(label="删除", command=self._do_delete)
        ctx.tk_popup(event.x_root, event.y_root)
    
    def _do_edit(self):
        if self.on_edit:
            self.on_edit(self.note)
    
    def _do_delete(self):
        if self.on_delete:
            self.on_delete(self.note)


class NoteListCard(ctk.CTkFrame):
    """便签卡片（列表）"""
    
    def __init__(self, master, note, on_click=None, on_edit=None, on_delete=None):
        super().__init__(master, fg_color=COLORS["bg_card"], corner_radius=6, height=48)
        self.note = note
        self.on_click = on_click
        self.on_edit = on_edit
        self.on_delete = on_delete
        
        self.pack_propagate(False)
        self._build_ui()
        self._bind_all()
    
    def _bind_all(self):
        """绑定所有事件到自身和所有子控件"""
        self.bind("<Enter>", lambda e: self.configure(fg_color=COLORS["bg_card_hover"]))
        self.bind("<Leave>", lambda e: self.configure(fg_color=COLORS["bg_card"]))
        self.bind("<Button-1>", lambda e: self._do_click())
        self.bind("<Button-3>", self._show_context_menu)
        
        # 遍历所有子控件绑定相同事件
        def bind_child(w):
            w.bind("<Button-1>", lambda e: self._do_click())
            w.bind("<Button-3>", self._show_context_menu)
            for child in w.winfo_children():
                bind_child(child)
        
        for child in self.winfo_children():
            bind_child(child)
    
    def _build_ui(self):
        title = ctk.CTkLabel(
            self, text=self.note.title,
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=COLORS["text_primary"],
            anchor="w",
        )
        title.pack(side="left", padx=12, fill="x", expand=True)
        
        time_text = self.note.updated_at[5:10] if self.note.updated_at else ""
        if time_text:
            time_label = ctk.CTkLabel(
                self, text=time_text,
                font=ctk.CTkFont(size=11),
                text_color=COLORS["text_muted"],
            )
            time_label.pack(side="right", padx=12)
    
    def _do_click(self):
        if self.on_click:
            self.on_click(self.note)
    
    def _show_context_menu(self, event):
        ctx = tk.Menu(self, tearoff=0,
                      bg=COLORS["bg_card"], fg=COLORS["text_primary"],
                      activebackground=COLORS["accent"],
                      activeforeground=COLORS["text_primary"])
        ctx.add_command(label="查看", command=self._do_click)
        ctx.add_command(label="编辑", command=self._do_edit)
        ctx.add_separator()
        ctx.add_command(label="删除", command=self._do_delete)
        ctx.tk_popup(event.x_root, event.y_root)
    
    def _do_edit(self):
        if self.on_edit:
            self.on_edit(self.note)
    
    def _do_delete(self):
        if self.on_delete:
            self.on_delete(self.note)
