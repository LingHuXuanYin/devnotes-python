# -*- coding: utf-8 -*-
"""数据库层 - 数据模型 + CRUD 操作"""
import sqlite3
import json
import os
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List


@dataclass
class Category:
    id: int
    name: str
    color: str = "#7c3aed"
    icon: str = "📁"
    sort_order: int = 0


@dataclass
class Note:
    id: int
    title: str
    content: str = ""
    category_id: Optional[int] = None
    tags: List[str] = field(default_factory=list)
    created_at: str = ""
    updated_at: str = ""
    color: Optional[str] = None
    
    @property
    def preview(self) -> str:
        """内容预览（前 100 字符）"""
        text = self.content or ""
        return text[:100] + ("..." if len(text) > 100 else "")
    
    @property
    def tag_list(self) -> List[str]:
        return self.tags if isinstance(self.tags, list) else []


class Database:
    """SQLite 数据库管理"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.conn = None
        self._init_db()
    
    def _get_conn(self):
        if self.conn is None:
            self.conn = sqlite3.connect(self.db_path)
            self.conn.row_factory = sqlite3.Row
        return self.conn
    
    def _init_db(self):
        """初始化数据库表"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        conn = self._get_conn()
        cursor = conn.cursor()
        
        # 分类表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                color TEXT DEFAULT '#7c3aed',
                icon TEXT DEFAULT '📁',
                sort_order INTEGER DEFAULT 0
            )
        """)
        
        # 便签表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT DEFAULT '',
                category_id INTEGER,
                tags TEXT DEFAULT '[]',
                created_at TEXT DEFAULT (datetime('now', 'localtime')),
                updated_at TEXT DEFAULT (datetime('now', 'localtime')),
                FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL
            )
        """)
        
        # 设置表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        """)
        
        conn.commit()
        
        # 初始化默认分类
        if not self.get_categories():
            self.add_category("技术笔记", "#3b82f6", "💡")
            self.add_category("代码片段", "#22c55e", "💻")
            self.add_category("GitHub", "#f59e0b", "🚀")
        
        # 初始化默认设置
        defaults = {
            "theme": "dark",
            "detail_mode": "modal",
            "view_mode": "grid",
            "chinese_font": "Microsoft YaHei",
            "mono_font": "Consolas",
        }
        for key, value in defaults.items():
            if not self.get_setting(key):
                self.set_setting(key, value)
    
    # ───────── 分类 CRUD ─────────
    
    def get_categories(self) -> List[Category]:
        conn = self._get_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM categories ORDER BY sort_order, id")
        rows = cursor.fetchall()
        return [Category(**dict(row)) for row in rows]
    
    def get_category(self, cat_id: int) -> Optional[Category]:
        conn = self._get_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM categories WHERE id = ?", (cat_id,))
        row = cursor.fetchone()
        return Category(**dict(row)) if row else None
    
    def add_category(self, name: str, color: str = "#7c3aed", icon: str = "📁") -> int:
        conn = self._get_conn()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO categories (name, color, icon) VALUES (?, ?, ?)",
            (name, color, icon)
        )
        conn.commit()
        return cursor.lastrowid
    
    def update_category(self, cat_id: int, name: str = None, color: str = None, icon: str = None):
        conn = self._get_conn()
        cursor = conn.cursor()
        if name:
            cursor.execute("UPDATE categories SET name = ? WHERE id = ?", (name, cat_id))
        if color:
            cursor.execute("UPDATE categories SET color = ? WHERE id = ?", (color, cat_id))
        if icon:
            cursor.execute("UPDATE categories SET icon = ? WHERE id = ?", (icon, cat_id))
        conn.commit()
    
    def delete_category(self, cat_id: int):
        conn = self._get_conn()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM categories WHERE id = ?", (cat_id,))
        conn.commit()
    
    # ───────── 便签 CRUD ─────────
    
    def get_notes(self, category_id: int = None, search: str = None) -> List[Note]:
        conn = self._get_conn()
        cursor = conn.cursor()
        
        sql = "SELECT * FROM notes WHERE 1=1"
        params = []
        
        if category_id:
            sql += " AND category_id = ?"
            params.append(category_id)
        
        if search:
            sql += " AND (title LIKE ? OR content LIKE ?)"
            params.extend([f"%{search}%", f"%{search}%"])
        
        sql += " ORDER BY updated_at DESC"
        
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        
        notes = []
        for row in rows:
            data = dict(row)
            data['tags'] = json.loads(data.get('tags', '[]'))
            notes.append(Note(**data))
        
        return notes
    
    def get_note(self, note_id: int) -> Optional[Note]:
        conn = self._get_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM notes WHERE id = ?", (note_id,))
        row = cursor.fetchone()
        if row:
            data = dict(row)
            data['tags'] = json.loads(data.get('tags', '[]'))
            return Note(**data)
        return None
    
    def add_note(self, title: str, content: str = "", category_id: int = None, tags: List[str] = None) -> int:
        conn = self._get_conn()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO notes (title, content, category_id, tags) VALUES (?, ?, ?, ?)",
            (title, content, category_id, json.dumps(tags or []))
        )
        conn.commit()
        return cursor.lastrowid
    
    def update_note(self, note_id: int, title: str = None, content: str = None, 
                    category_id: int = None, tags: List[str] = None):
        conn = self._get_conn()
        cursor = conn.cursor()
        
        if title is not None:
            cursor.execute("UPDATE notes SET title = ?, updated_at = datetime('now','localtime') WHERE id = ?", 
                          (title, note_id))
        if content is not None:
            cursor.execute("UPDATE notes SET content = ?, updated_at = datetime('now','localtime') WHERE id = ?",
                          (content, note_id))
        if category_id is not None:
            cursor.execute("UPDATE notes SET category_id = ?, updated_at = datetime('now','localtime') WHERE id = ?",
                          (category_id, note_id))
        if tags is not None:
            cursor.execute("UPDATE notes SET tags = ?, updated_at = datetime('now','localtime') WHERE id = ?",
                          (json.dumps(tags), note_id))
        
        conn.commit()
    
    def delete_note(self, note_id: int):
        conn = self._get_conn()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        conn.commit()

    def count_notes(self, category_id: int = None) -> int:
        """统计便签数量（category_id=None 时统计全部）"""
        conn = self._get_conn()
        cursor = conn.cursor()
        if category_id:
            cursor.execute("SELECT COUNT(*) FROM notes WHERE category_id = ?", (category_id,))
        else:
            cursor.execute("SELECT COUNT(*) FROM notes")
        return cursor.fetchone()[0]
    
    # ───────── 设置 ─────────
    
    def get_setting(self, key: str, default: str = None) -> Optional[str]:
        conn = self._get_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT value FROM settings WHERE key = ?", (key,))
        row = cursor.fetchone()
        return row['value'] if row else default
    
    def set_setting(self, key: str, value: str):
        conn = self._get_conn()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
            (key, value)
        )
        conn.commit()
    
    def close(self):
        if self.conn:
            self.conn.close()
            self.conn = None
