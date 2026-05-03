# -*- coding: utf-8 -*-
"""DevNotes v2 - 开发者便签工具（精简重构版）"""
import sys
import os

# 添加 ui 目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'ui'))

import customtkinter as ctk
from ui.app import App

if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    
    app = App()
    app.mainloop()
