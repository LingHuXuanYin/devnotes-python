# -*- coding: utf-8 -*-
"""主题配置"""
import customtkinter as ctk

LIGHT_COLORS = {
    "bg_dark": "#ffffff",
    "bg_card": "#f1f5f9",
    "bg_card_hover": "#e2e8f0",
    "border": "#cbd5e1",
    "text_primary": "#1e293b",
    "text_secondary": "#475569",
    "text_muted": "#94a3b8",
    "accent": "#7c3aed",
    "accent_hover": "#6d28d9",
    "success": "#22c55e",
    "danger": "#ef4444",
    "warning": "#f59e0b",
}

DARK_COLORS = {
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

# 默认 dark
COLORS = DARK_COLORS.copy()


def apply_theme():
    """根据当前 appearance_mode 同步 COLORS"""
    mode = ctk.get_appearance_mode().lower()
    palette = LIGHT_COLORS if mode == "light" else DARK_COLORS
    COLORS.clear()
    COLORS.update(palette)
