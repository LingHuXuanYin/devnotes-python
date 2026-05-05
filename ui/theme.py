# -*- coding: utf-8 -*-
"""主题配置"""
import customtkinter as ctk
from typing import Optional

# 暗色配色（默认）
COLORS = {
    "bg_dark": "#1a1a2e",
    "bg_card": "#16213e",
    "bg_card_hover": "#1f2b4d",
    "border": "#2d3a5c",
    "text_primary": "#e2e8f0",
    "text_secondary": "#94a3b8",
    "text_muted": "#64748b",
    "accent": "#7c3aed",
    "accent_hover": "#6d28d9",
    "success": "#22c55e",
    "danger": "#ef4444",
    "warning": "#f59e0b",
}

# 亮色配色
LIGHT_COLORS = {
    "bg_dark": "#ffffff",
    "bg_card": "#f8fafc",
    "bg_card_hover": "#f1f5f9",
    "border": "#e2e8f0",
    "text_primary": "#1e293b",
    "text_secondary": "#475569",
    "text_muted": "#94a3b8",
    "accent": "#7c3aed",
    "accent_hover": "#6d28d9",
    "success": "#22c55e",
    "danger": "#ef4444",
    "warning": "#f59e0b",
}

# 中文字体选项
CHINESE_FONTS = [
    ("微软雅黑", "Microsoft YaHei"),
    ("宋体", "SimSun"),
    ("黑体", "SimHei"),
    ("楷体", "KaiTi"),
]

# 代码等宽字体选项
MONO_FONTS = [
    ("Consolas", "Consolas"),
    ("Courier New", "Courier New"),
    ("Source Code Pro", "Source Code Pro"),
    ("Fira Code", "Fira Code"),
    ("JetBrains Mono", "JetBrains Mono"),
    ("Menlo", "Menlo"),
    ("Monaco", "Monaco"),
]

# ───────── 字体系统 ─────────
# 共享字体实例，key = (family, size, weight)
# 每个实例在首次创建后永久持有，apply_fonts() 直接修改其 family 属性
_FONT_INSTANCES: dict = {}

# 当前字体设置（从 DB 读，启动时由 apply_fonts 写入）
_current_chinese: str = "Microsoft YaHei"
_current_mono: str = "Consolas"


def get_font(size: int = 13, weight: str = "normal", family: Optional[str] = None) -> ctk.CTkFont:
    """获取共享字体实例（lazy 创建）。
    - family=None  → 用当前 chinese_font
    - family="mono" → 用当前 mono_font
    - 传入具体 family 名 → 直接用该字体
    实例一旦创建，后续 apply_fonts() 会直接修改其 family 属性，所有绑定的 widget 自动跟随。
    """
    if family == "mono":
        family = _current_mono
    elif family is None:
        family = _current_chinese

    key = (family, size, weight)
    if key not in _FONT_INSTANCES:
        _FONT_INSTANCES[key] = ctk.CTkFont(family=family, size=size, weight=weight)
    return _FONT_INSTANCES[key]


def apply_theme():
    """根据当前 appearance mode 刷新 COLORS 配色"""
    mode = ctk.get_appearance_mode().lower()
    target = LIGHT_COLORS if mode == "light" else COLORS
    COLORS.clear()
    COLORS.update(target)


def apply_fonts(db=None):
    """切换字体时调用，直接修改所有已有字体实例的 family 属性。
    - 不重建 widget，不清缓存，所有 widget 自动跟随新字体
    - db: Database 实例，用于读取 chinese_font / mono_font 设置
    """
    global _current_chinese, _current_mono
    if db is not None:
        _current_chinese = db.get_setting("chinese_font", "Microsoft YaHei")
        _current_mono = db.get_setting("mono_font", "Consolas")

    # 遍历所有已有字体实例，修改 family
    for key, font_obj in _FONT_INSTANCES.items():
        orig_family, size, weight = key
        # 判断该实例属于哪个字体类别
        if orig_family in (_current_chinese, _current_mono):
            # 属于当前选中字体，说明用户没换 family 只是换 size/weight，不用动
            continue
        # 根据实例原本的 key 判断应属于哪个类别
        # 如果 key 中记录的是中文类字体名 → 更新为新 chinese_font
        # 如果 key 中记录的是等宽类字体名 → 更新为新 mono_font
        if _is_mono_family(orig_family):
            new_family = _current_mono
        else:
            new_family = _current_chinese
        font_obj.configure(family=new_family)


def _is_mono_family(family: str) -> bool:
    """判断一个字体名是否属于等宽字体"""
    mono_names = {f[1] for f in MONO_FONTS}
    return family in mono_names