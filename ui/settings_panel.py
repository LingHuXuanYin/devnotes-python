# -*- coding: utf-8 -*-
"""设置面板 - 内嵌在主内容区"""
import customtkinter as ctk
from tkinter import filedialog, messagebox
import json, os
from theme import COLORS, CHINESE_FONTS, MONO_FONTS, apply_fonts, get_font


class SettingsPanel(ctk.CTkFrame):
    """内嵌设置面板"""

    def __init__(self, master, db, on_font_change=None):
        super().__init__(master, fg_color=COLORS["bg_dark"])
        self.db = db
        self.on_font_change = on_font_change
        self._build_ui()

    def _build_ui(self):
        # 标题
        title = ctk.CTkLabel(
            self, text="设置",
            font=get_font(22, "bold"),
            text_color=COLORS["text_primary"],
        )
        title.pack(anchor="w", padx=24, pady=(20, 8))

        # 可滚动区域
        scroll = ctk.CTkScrollableFrame(
            self, fg_color="transparent"
        )
        scroll.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        scroll._scrollbar.configure(fg_color=COLORS["bg_card"])

        self._render_appearance(scroll)
        self._render_fonts(scroll)
        self._render_detail(scroll)
        self._render_data(scroll)
        self._render_about(scroll)

    def _section_title(self, parent, text, icon=""):
        label = ctk.CTkLabel(
            parent, text=f"{icon}  {text}" if icon else text,
            font=get_font(15, "bold"),
            text_color=COLORS["accent"],
        )
        label.pack(anchor="w", padx=0, pady=(24, 12))

    def _card(self, parent):
        card = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=8)
        card.pack(fill="x", pady=6)
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=16, pady=12)
        return inner

    # ───────── 外观 ─────────

    def _render_appearance(self, parent):
        self._section_title(parent, "外观", "🎨")
        inner = self._card(parent)

        # 主题
        label = ctk.CTkLabel(inner, text="主题",
                              font=get_font(13),
                              text_color=COLORS["text_secondary"])
        label.pack(anchor="w", pady=(0, 8))

        self.theme_var = ctk.StringVar(value=self.db.get_setting("theme", "dark"))
        for val, text in [("dark", "Dark Mode"), ("light", "Light Mode"), ("system", "跟随系统")]:
            btn = ctk.CTkRadioButton(
                inner, text=text, variable=self.theme_var, value=val,
                fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
                command=self._on_theme_change,
            )
            btn.pack(anchor="w", pady=2)

        # 强调色
        ctk.CTkLabel(inner, text="强调色",
                     font=get_font(13),
                     text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(16, 8))

        colors = [
            ("#7c3aed", "霓虹紫"),
            ("#3b82f6", "科技蓝"),
            ("#ef4444", "橙红"),
            ("#22c55e", "青绿"),
            ("#f59e0b", "琥珀黄"),
            ("#94a3b8", "灰白"),
        ]
        self.accent_var = ctk.StringVar(value=self.db.get_setting("accent_color", "#7c3aed"))
        frame = ctk.CTkFrame(inner, fg_color="transparent")
        frame.pack(anchor="w")
        for hex_val, name in colors:
            btn = ctk.CTkRadioButton(
                frame, text=name, variable=self.accent_var, value=hex_val,
                fg_color=hex_val, hover_color=hex_val,
                command=self._on_accent_change,
            )
            btn.pack(side="left", padx=(0, 12))

    def _on_theme_change(self):
        mode = self.theme_var.get()
        self.db.set_setting("theme", mode)
        import customtkinter as ctk
        ctk.set_appearance_mode(mode)

    def _on_accent_change(self):
        self.db.set_setting("accent_color", self.accent_var.get())

    # ───────── 字体 ─────────

    def _render_fonts(self, parent):
        self._section_title(parent, "字体", "🔤")
        inner = self._card(parent)

        # 中文字体
        ctk.CTkLabel(inner, text="中文正文",
                     font=get_font(13),
                     text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(0, 6))

        chinese_val = self.db.get_setting("chinese_font", "Microsoft YaHei")
        self.chinese_var = ctk.StringVar(value=chinese_val)
        chinese_frame = ctk.CTkFrame(inner, fg_color="transparent")
        chinese_frame.pack(fill="x", pady=(0, 12))

        for display_name, font_key in CHINESE_FONTS:
            btn = ctk.CTkRadioButton(
                chinese_frame, text=display_name, variable=self.chinese_var,
                value=font_key,
                fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
                command=self._on_font_change,
            )
            btn.pack(side="left", padx=(0, 16))

        # 代码等宽字体
        ctk.CTkLabel(inner, text="代码字体",
                     font=get_font(13),
                     text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(0, 6))

        mono_val = self.db.get_setting("mono_font", "Consolas")
        self.mono_var = ctk.StringVar(value=mono_val)
        mono_frame = ctk.CTkFrame(inner, fg_color="transparent")
        mono_frame.pack(fill="x")

        for display_name, font_key in MONO_FONTS:
            btn = ctk.CTkRadioButton(
                mono_frame, text=display_name, variable=self.mono_var,
                value=font_key,
                fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
                command=self._on_font_change,
            )
            btn.pack(side="left", padx=(0, 16))

        self.font_preview = ctk.CTkLabel(
            inner, text="预览：简体中文 ABCDEFG 1234567890",
            font=get_font(12), text_color=COLORS["text_muted"],
        )
        self.font_preview.pack(anchor="w", pady=(12, 0))

    def _on_font_change(self):
        self.db.set_setting("chinese_font", self.chinese_var.get())
        self.db.set_setting("mono_font", self.mono_var.get())
        apply_fonts(self.db)
        if self.on_font_change:
            self.on_font_change(self.chinese_var.get(), self.mono_var.get())

    # ───────── 详情页 ─────────

    def _render_detail(self, parent):
        self._section_title(parent, "详情页", "📄")
        inner = self._card(parent)

        ctk.CTkLabel(inner, text="详情显示模式",
                     font=get_font(13),
                     text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(0, 8))

        self.detail_mode_var = ctk.StringVar(value=self.db.get_setting("detail_mode", "modal"))
        for val, text in [("modal", "全屏模态"), ("sidebar", "右侧滑入")]:
            btn = ctk.CTkRadioButton(
                inner, text=text, variable=self.detail_mode_var, value=val,
                fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
                command=lambda v=val: self.db.set_setting("detail_mode", v),
            )
            btn.pack(anchor="w", pady=2)

        ctk.CTkLabel(inner, text="代码高亮主题",
                     font=get_font(13),
                     text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(16, 8))

        self.code_theme_var = ctk.StringVar(value=self.db.get_setting("code_theme", "dracula"))
        for val in ["dracula", "monokai", "default", "github-dark"]:
            btn = ctk.CTkRadioButton(
                inner, text=val, variable=self.code_theme_var, value=val,
                fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
                command=lambda v=val: self.db.set_setting("code_theme", v),
            )
            btn.pack(anchor="w", pady=2)

        self.md_render = ctk.BooleanVar(
            value=self.db.get_setting("md_render", "true") == "true"
        )
        ctk.CTkCheckBox(
            inner, text="开启 Markdown 渲染（推荐）",
            variable=self.md_render,
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
            command=lambda: self.db.set_setting("md_render", str(self.md_render.get()).lower()),
        ).pack(anchor="w", pady=(16, 0))

    # ───────── 数据管理 ─────────

    def _render_data(self, parent):
        self._section_title(parent, "数据管理", "💾")
        inner = self._card(parent)

        btn_row = ctk.CTkFrame(inner, fg_color="transparent")
        btn_row.pack(fill="x")

        for text, cmd in [
            ("导出 Markdown", self._export_md),
            ("导出 JSON", self._export_json),
            ("导入", self._import),
        ]:
            b = ctk.CTkButton(
                btn_row, text=text,
                fg_color=COLORS["bg_dark"],
                hover_color=COLORS["accent"],
                width=110,
            )
            b.pack(side="left", padx=(0, 8))

        danger = ctk.CTkButton(
            inner, text="清空所有数据",
            fg_color=COLORS["danger"],
            hover_color="#dc2626",
            text_color="white",
            command=self._clear_all,
        )
        danger.pack(anchor="w", pady=(12, 0))

    def _export_md(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".md",
            filetypes=[("Markdown", "*.md")],
            title="导出为 Markdown",
        )
        if path:
            notes = self.db.get_notes()
            with open(path, "w", encoding="utf-8") as f:
                for note in notes:
                    cat = self.db.get_category(note.category_id) if note.category_id else None
                    cat_name = cat.name if cat else "无分类"
                    f.write(f"# {note.title}\n\n")
                    f.write(f"**分类:** {cat_name}  |  **标签:** {', '.join(note.tag_list)}\n\n")
                    f.write(note.content)
                    f.write("\n\n---\n\n")
            messagebox.showinfo("导出成功", f"已导出到：{path}")

    def _export_json(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON", "*.json")],
            title="导出为 JSON",
        )
        if path:
            notes = self.db.get_notes()
            data = []
            for note in notes:
                cat = self.db.get_category(note.category_id) if note.category_id else None
                data.append({
                    "title": note.title,
                    "content": note.content,
                    "category": cat.name if cat else None,
                    "tags": note.tag_list,
                    "created_at": note.created_at,
                    "updated_at": note.updated_at,
                })
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("导出成功", f"已导出到：{path}")

    def _import(self):
        path = filedialog.askopenfilename(
            filetypes=[("JSON", "*.json")],
            title="导入 JSON",
        )
        if path:
            try:
                with open(path, "r", encoding="utf-8") as f:
                    items = json.load(f)
                count = 0
                for item in items:
                    cat_id = None
                    cat_name = item.get("category")
                    if cat_name:
                        cats = self.db.get_categories()
                        for c in cats:
                            if c.name == cat_name:
                                cat_id = c.id
                                break
                        if cat_id is None:
                            cat_id = self.db.add_category(cat_name)
                    self.db.add_note(
                        title=item.get("title", ""),
                        content=item.get("content", ""),
                        category_id=cat_id,
                        tags=item.get("tags", []),
                    )
                    count += 1
                messagebox.showinfo("导入成功", f"成功导入 {count} 条便签")
            except Exception as e:
                messagebox.showerror("导入失败", str(e))

    def _clear_all(self):
        if messagebox.askyesno("确认", "确定清空所有便签和分类？此操作不可恢复！"):
            notes = self.db.get_notes()
            for note in notes:
                self.db.delete_note(note.id)
            for cat in self.db.get_categories():
                self.db.delete_category(cat.id)
            messagebox.showinfo("已清空", "所有数据已清除。")

    # ───────── 关于 ─────────

    def _render_about(self, parent):
        self._section_title(parent, "关于", "ℹ️")
        inner = self._card(parent)

        ctk.CTkLabel(inner, text="DevNotes v2",
                     font=get_font(14, "bold"),
                     text_color=COLORS["text_primary"]).pack(anchor="w")
        ctk.CTkLabel(inner, text="开发者便签工具 - 记录技术与灵感",
                     font=get_font(12),
                     text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(4, 0))
        ctk.CTkLabel(inner, text="Powered by Python + CustomTkinter",
                     font=get_font(11),
                     text_color=COLORS["text_muted"]).pack(anchor="w", pady=(4, 0))