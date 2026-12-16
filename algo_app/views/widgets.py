# 自绘圆角按钮 + 全局样式（组长维护，组员禁改）。
# tkinter 原生按钮做不出真圆角，这里用 Canvas 画圆角矩形当按钮，
# 自带悬停变亮 / 按下变深 / 手型光标 / 禁用灰化。
# 对外接口与 ttk.Button 兼容：configure(text=..., state=...) / cget / pack。

import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk

from algo_app import config


def _rr_points(x0, y0, x1, y1, r):
    """圆角矩形的多边形顶点（配 smooth=True 画出圆角）。"""
    r = max(0, min(r, (x1 - x0) / 2, (y1 - y0) / 2))
    if r < 1:
        return [x0, y0, x1, y0, x1, y1, x0, y1]
    return [x0 + r, y0, x1 - r, y0, x1, y0, x1, y0 + r,
            x1, y1 - r, x1, y1, x1 - r, y1, x0 + r, y1,
            x0, y1, x0, y1 - r, x0, y0 + r, x0, y0]


class RoundedButton(tk.Canvas):
    """kind="primary" 蓝底白字（主操作）；kind="ghost" 白底描边（次操作）。"""

    _PALETTES = {
        "primary": (config.ACCENT, config.ACCENT_HOVER, config.ACCENT_PRESS, "#ffffff"),
        "ghost": (config.BTN_BG, config.BTN_HOVER, config.BTN_PRESS, config.TEXT_MAIN),
    }

    def __init__(self, parent, text="", command=None, kind="ghost",
                 height=32, padx=16, radius=None, font=("Microsoft YaHei", 10)):
        self._text = text
        self._command = command
        self._kind = kind
        self._state = "normal"
        self._hover = False
        self._pressed = False
        self._font = font
        self._radius = radius if radius is not None else config.CORNER_R
        self._padx = padx
        self._height = height
        width = max(64, tkfont.Font(font=font).measure(text) + 2 * padx)
        super().__init__(parent, width=width, height=height,
                         highlightthickness=0, bg=config.PAGE_BG)
        self._bg_item = self.create_polygon(_rr_points(1, 1, width - 1, height - 1, self._radius),
                                            smooth=True, fill=config.BTN_BG,
                                            outline=config.BORDER if kind == "ghost" else "")
        self._txt_item = self.create_text(width / 2, height / 2, text=text,
                                          font=font, fill=config.TEXT_MAIN)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)
        self._paint()

    # ---- 外观 ----
    def _paint(self) -> None:
        base, hover, press, fg = self._PALETTES[self._kind]
        if self._state == "disabled":
            fill, fg = config.BTN_DISABLED_BG, config.BTN_DISABLED_FG
            outline = ""
        else:
            fill = press if self._pressed else (hover if self._hover else base)
            outline = config.BORDER if self._kind == "ghost" and not self._pressed else ""
        self.itemconfigure(self._bg_item, fill=fill, outline=outline)
        self.itemconfigure(self._txt_item, fill=fg)
        self.configure(cursor="hand2" if self._state == "normal" else "")

    def _on_enter(self, _e):
        if self._state == "normal":
            self._hover = True
            self._paint()

    def _on_leave(self, _e):
        self._hover = False
        self._pressed = False
        self._paint()

    def _on_press(self, _e):
        if self._state == "normal":
            self._pressed = True
            self._paint()

    def _on_release(self, e):
        was_pressed = self._pressed
        self._pressed = False
        self._paint()
        # 在按钮范围内松开才算一次点击
        if was_pressed and self._state == "normal" and self._command \
                and 0 <= e.x <= self.winfo_width() and 0 <= e.y <= self.winfo_height():
            self._command()

    # ---- 与 ttk.Button 兼容的接口 ----
    def configure(self, cnf=None, **kw):
        if cnf:
            kw.update(cnf)
        if "text" in kw:
            self._text = kw.pop("text")
            self.itemconfigure(self._txt_item, text=self._text)
            width = max(64, tkfont.Font(font=self._font).measure(self._text) + 2 * self._padx)
            super().configure(width=width)
            self.coords(self._bg_item, *_rr_points(1, 1, width - 1, self._height - 1, self._radius))
            self.coords(self._txt_item, width / 2, self._height / 2)
        if "state" in kw:
            self._state = str(kw.pop("state"))
            self._hover = self._pressed = False
            self._paint()
        if "command" in kw:
            self._command = kw.pop("command")
        if kw:
            super().configure(**kw)

    config = configure

    def cget(self, key):
        if key == "text":
            return self._text
        if key == "state":
            return self._state
        return super().cget(key)

    def __getitem__(self, key):
        return self.cget(key)


def apply_style(root) -> None:
    """全局 ttk 样式：浅色底、白卡片、蓝色选中。主窗口和单页调试都调它。"""
    style = ttk.Style(root)
    style.theme_use("clam")
    base_font = ("Microsoft YaHei", 10)
    style.configure(".", background=config.PAGE_BG, foreground=config.TEXT_MAIN, font=base_font)
    style.configure("TFrame", background=config.PAGE_BG)
    style.configure("TLabel", background=config.PAGE_BG, foreground=config.TEXT_MAIN)
    style.configure("TLabelframe", background=config.PAGE_BG, bordercolor=config.BORDER,
                    relief="solid", borderwidth=1)
    style.configure("TLabelframe.Label", background=config.PAGE_BG,
                    foreground=config.MUTED, font=("Microsoft YaHei", 9, "bold"))
    style.configure("TEntry", fieldbackground=config.PANEL_BG, bordercolor=config.BORDER,
                    lightcolor=config.BORDER, darkcolor=config.BORDER, padding=4)
    style.configure("TCombobox", fieldbackground=config.PANEL_BG, background=config.PANEL_BG,
                    bordercolor=config.BORDER, arrowcolor=config.MUTED, padding=3)
    style.map("TCombobox", fieldbackground=[("readonly", config.PANEL_BG)])
    style.configure("TScale", background=config.PAGE_BG, troughcolor="#dfe5ec",
                    bordercolor=config.PAGE_BG, lightcolor=config.ACCENT, darkcolor=config.ACCENT)
    style.configure("Treeview", background=config.PANEL_BG, fieldbackground=config.PANEL_BG,
                    rowheight=28, borderwidth=0, font=base_font)
    style.map("Treeview", background=[("selected", config.ACCENT)],
              foreground=[("selected", "#ffffff")])
    style.configure("TProgressbar", troughcolor="#e6ebf2", background=config.ACCENT,
                    bordercolor=config.PAGE_BG, lightcolor=config.ACCENT, darkcolor=config.ACCENT)