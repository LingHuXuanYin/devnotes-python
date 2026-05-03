# -*- coding: utf-8 -*-
"""便签编辑器"""
import customtkinter as ctk
from theme import COLORS


class NoteEditor(ctk.CTkToplevel):
    """便签编辑器"""
    
    def __init__(self, master, db, note=None, on_save=None):
        super().__init__(master)
        self.db = db
        self.note = note  # 编辑时传入
        self.on_save = on_save
        
        # 窗口配置
        self.title("编辑便签" if note else "新建便签")
        self.geometry("700x500")
        self.minsize(500, 400)
        self.transient(master)
        self.attributes("-topmost", True)
        self.focus_force()
        
        self.configure(fg_color=COLORS["bg_dark"])
        
        self._build_ui()
        
        # 填充数据（编辑模式）
        if note:
            self.title_entry.insert(0, note.title)
            self.content_text.insert("1.0", note.content)
        
        # 快捷键
        self.bind("<Control-s>", lambda e: self._save())
        self.bind("<Escape>", lambda e: self.destroy())
    
    def _build_ui(self):
        # 顶部工具栏
        toolbar = ctk.CTkFrame(self, fg_color="transparent", height=44)
        toolbar.pack(fill="x", padx=20, pady=(16, 0))
        toolbar.pack_propagate(False)
        
        # 取消按钮
        cancel_btn = ctk.CTkButton(
            toolbar, text="取消",
            fg_color="transparent",
            text_color=COLORS["text_secondary"],
            hover_color=COLORS["bg_card"],
            command=self.destroy,
        )
        cancel_btn.pack(side="left")
        
        # 保存按钮
        save_btn = ctk.CTkButton(
            toolbar, text="保存 (Ctrl+S)",
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            command=self._save,
        )
        save_btn.pack(side="right")
        
        # 分类选择
        categories = self.db.get_categories()
        cat_names = ["无分类"] + [f"{c.icon} {c.name}" for c in categories]
        
        self.cat_var = ctk.StringVar(value=cat_names[0])
        cat_menu = ctk.CTkOptionMenu(
            toolbar,
            values=cat_names,
            variable=self.cat_var,
            width=140,
            fg_color=COLORS["bg_card"],
            button_color=COLORS["accent"],
        )
        cat_menu.pack(side="right", padx=(0, 8))
        
        # 编辑时选中分类
        if self.note and self.note.category_id:
            for c in categories:
                if c.id == self.note.category_id:
                    self.cat_var.set(f"{c.icon} {c.name}")
                    break
        
        # 内容区域
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=16)
        
        # 标题输入
        title_label = ctk.CTkLabel(
            content, text="标题",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["text_secondary"],
        )
        title_label.pack(anchor="w")
        
        self.title_entry = ctk.CTkEntry(
            content,
            placeholder_text="输入标题...",
            height=36,
            fg_color=COLORS["bg_card"],
            border_color=COLORS["border"],
        )
        self.title_entry.pack(fill="x", pady=(4, 16))
        
        # 内容输入
        content_label = ctk.CTkLabel(
            content, text="内容 (支持 Markdown)",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["text_secondary"],
        )
        content_label.pack(anchor="w")
        
        self.content_text = ctk.CTkTextbox(
            content,
            fg_color=COLORS["bg_card"],
            border_width=1,
            border_color=COLORS["border"],
            font=ctk.CTkFont(size=13),
        )
        self.content_text.pack(fill="both", expand=True, pady=(4, 0))
        
        # 聚焦标题
        self.title_entry.focus_set()
    
    def _save(self):
        title = self.title_entry.get().strip()
        if not title:
            return
        
        content = self.content_text.get("1.0", "end-1c")
        
        # 分类
        cat_text = self.cat_var.get()
        category_id = None
        if cat_text != "无分类":
            categories = self.db.get_categories()
            for c in categories:
                if f"{c.icon} {c.name}" == cat_text:
                    category_id = c.id
                    break
        
        if self.note:
            # 编辑
            self.db.update_note(self.note.id, title, content, category_id)
            note_id = self.note.id
        else:
            # 新建
            note_id = self.db.add_note(title, content, category_id)
        
        self.destroy()
        
        if self.on_save:
            self.on_save(note_id)
