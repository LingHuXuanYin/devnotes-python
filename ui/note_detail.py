# -*- coding: utf-8 -*-
"""便签详情页 - 模态窗口 + 侧边栏面板"""
import customtkinter as ctk
from theme import COLORS


class NoteDetailModal(ctk.CTkToplevel):
    """模态详情页 - 不使用 grab_set，改用 transient + focus"""
    
    def __init__(self, master, db, note, on_edit=None, on_delete=None, on_close=None):
        super().__init__(master)
        self.db = db
        self.note = note
        self.on_edit = on_edit
        self.on_delete = on_delete
        self.on_close = on_close
        
        # 窗口配置
        self.title(note.title[:30])
        self.geometry("800x600")
        self.minsize(600, 400)
        
        # 关键：不使用 grab_set，改用 transient + topmost
        self.transient(master)
        self.attributes("-topmost", True)
        self.focus_force()
        
        self.configure(fg_color=COLORS["bg_dark"])
        
        self._build_ui()
        
        # ESC 关闭
        self.bind("<Escape>", lambda e: self._close())
        
        # 窗口关闭事件
        self.protocol("WM_DELETE_WINDOW", self._close)
    
    def _build_ui(self):
        # 顶部工具栏
        toolbar = ctk.CTkFrame(self, fg_color="transparent", height=44)
        toolbar.pack(fill="x", padx=20, pady=(16, 0))
        toolbar.pack_propagate(False)
        
        # 关闭按钮
        close_btn = ctk.CTkButton(
            toolbar, text="关闭",
            fg_color="transparent",
            text_color=COLORS["text_secondary"],
            hover_color=COLORS["bg_card"],
            command=self._close,
        )
        close_btn.pack(side="left")
        
        # 右侧：编辑按钮
        edit_btn = ctk.CTkButton(
            toolbar, text="编辑",
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            command=self._edit,
        )
        edit_btn.pack(side="right")
        
        # 删除按钮
        delete_btn = ctk.CTkButton(
            toolbar, text="删除",
            fg_color=COLORS["danger"],
            hover_color="#dc2626",
            command=self._delete,
        )
        delete_btn.pack(side="right", padx=(0, 8))
        
        # 内容区域
        content = ctk.CTkScrollableFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=16)
        
        # 标题
        title = ctk.CTkLabel(
            content, text=self.note.title,
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=COLORS["text_primary"],
            wraplength=720, anchor="w",
        )
        title.pack(fill="x", pady=(0, 12))
        
        # 元信息
        meta = ctk.CTkFrame(content, fg_color="transparent")
        meta.pack(fill="x", pady=(0, 12))
        
        # 标签
        tags = self.note.tag_list
        if tags:
            tag_text = " ".join(f"#{t}" for t in tags)
            tag_label = ctk.CTkLabel(
                meta, text=tag_text,
                font=ctk.CTkFont(size=11),
                text_color=COLORS["accent"],
            )
            tag_label.pack(side="left")
        
        # 时间
        time_text = self.note.updated_at[:16] if self.note.updated_at else ""
        if time_text:
            time_label = ctk.CTkLabel(
                meta, text=time_text,
                font=ctk.CTkFont(size=11),
                text_color=COLORS["text_muted"],
            )
            time_label.pack(side="right")
        
        # 分隔线
        ctk.CTkFrame(content, height=1, fg_color=COLORS["border"]).pack(fill="x", pady=(0, 12))
        
        # 正文
        text_content = self.note.content or "(无内容)"
        body = ctk.CTkLabel(
            content, text=text_content,
            font=ctk.CTkFont(size=13),
            text_color=COLORS["text_secondary"],
            wraplength=720, justify="left", anchor="w",
        )
        body.pack(fill="x")
    
    def _edit(self):
        self._close()
        if self.on_edit:
            self.on_edit(self.note)
    
    def _delete(self):
        from tkinter import messagebox
        if messagebox.askyesno("删除确认", f"确定删除便签「{self.note.title}」？"):
            self.db.delete_note(self.note.id)
            if self.on_delete:
                self.on_delete(self.note.id)
            self._close()
    
    def _close(self):
        self.destroy()
        if self.on_close:
            self.on_close()


class NoteDetailSidebar(ctk.CTkFrame):
    """侧边栏详情页"""
    
    def __init__(self, master, db, note, on_edit=None, on_delete=None, on_close=None):
        super().__init__(master, width=450, fg_color=COLORS["bg_card"], corner_radius=0)
        self.db = db
        self.note = note
        self.on_edit = on_edit
        self.on_delete = on_delete
        self.on_close = on_close
        
        self.grid_propagate(False)
        self._build_ui()
    
    def _build_ui(self):
        # 顶部工具栏
        toolbar = ctk.CTkFrame(self, fg_color="transparent", height=44)
        toolbar.pack(fill="x", padx=16, pady=(12, 0))
        toolbar.pack_propagate(False)
        
        # 关闭按钮
        close_btn = ctk.CTkButton(
            toolbar, text="X",
            fg_color="transparent",
            text_color=COLORS["text_secondary"],
            hover_color=COLORS["bg_dark"],
            width=32, command=self._close,
        )
        close_btn.pack(side="left")
        
        # 右侧：编辑按钮
        edit_btn = ctk.CTkButton(
            toolbar, text="编辑",
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            command=self._edit,
        )
        edit_btn.pack(side="right")
        
        # 内容区域
        content = ctk.CTkScrollableFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=16, pady=12)
        
        # 标题
        self.title_label = ctk.CTkLabel(
            content, text=self.note.title,
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=COLORS["text_primary"],
            wraplength=400, anchor="w",
        )
        self.title_label.pack(fill="x", pady=(0, 8))
        
        # 分隔线
        ctk.CTkFrame(content, height=1, fg_color=COLORS["border"]).pack(fill="x", pady=(0, 12))
        
        # 正文
        self.content_label = ctk.CTkLabel(
            content, text=self.note.content or "(无内容)",
            font=ctk.CTkFont(size=13),
            text_color=COLORS["text_secondary"],
            wraplength=400, justify="left", anchor="w",
        )
        self.content_label.pack(fill="x")
    
    def load_note(self, note):
        """切换便签"""
        self.note = note
        self.title_label.configure(text=note.title)
        self.content_label.configure(text=note.content or "(无内容)")
    
    def _edit(self):
        if self.on_edit:
            self.on_edit(self.note)
    
    def _close(self):
        if self.on_close:
            self.on_close()
