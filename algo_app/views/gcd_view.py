# -*- coding: utf-8 -*-
"""辗转相除求最大公约数【组员 D 前端】—— 照 bubble_view.py 样板抄结构。

本页只负责"画"，计算全部来自后端 algorithms/gcd.py（组员 C）。
输入格式：两个正整数，用空格隔开，例如：1071 462

看点（答辩可讲）：
  1. 每轮只做一次除法，余数急剧变小（1071、462 三轮就缩到 21）。
  2. 余数为 0 时，除数就是答案（最后一轮除尽的那个 b）。
  3. a < b 时第一轮商是 0（如 18 ÷ 48 = 0 余 18），算法自动把两个数换过来。
"""

# 允许直接运行本文件：把仓库根加入模块搜索路径
if __package__ in (None, ""):
    import sys as _sys
    from pathlib import Path as _Path
    _sys.path.insert(0, str(_Path(__file__).resolve().parent.parent.parent))

import tkinter as tk
from tkinter import messagebox

from algo_app import config
from algo_app.algorithms import gcd
from algo_app.views.base_view import BaseView, ROLE_COLORS, parse_numbers
from algo_app.views.widgets import apply_style


def _csize(canvas: tk.Canvas) -> tuple[int, int]:
    """画布当前宽高；窗口还没布局时给默认值。"""
    w, h = canvas.winfo_width(), canvas.winfo_height()
    return (w if w > 1 else 600), (h if h > 1 else 400)


class GcdView(BaseView):
    """辗转相除页：a / b 两个盒子 + 带余数除法的算式。"""

    title = "辗转相除求公约数"

    def __init__(self, parent):
        self._a0 = 0
        self._b0 = 0
        super().__init__(parent)

    # ---- 示例数据 ----
    def default_input(self) -> str:
        return "1071 462"

    def presets(self) -> list[tuple[str, str]]:
        return [
            ("经典：1071 和 462 → 21", "1071 462"),
            ("小数：48 和 18 → 6", "48 18"),
            ("a<b 自动交换：18 和 48", "18 48"),
            ("和 1 互质：100 和 1 → 1", "100 1"),
        ]

    # ---- C 源码：直接引用后端文件里的 C_CODE ----
    def c_code(self) -> str:
        return gcd.C_CODE

    # ---- 点[开始]：读输入 → 调后端 → 装步骤 ----
    def on_start(self) -> None:
        vals = parse_numbers(self.input_var.get())
        if vals is None:
            return
        if len(vals) != 2:
            messagebox.showwarning("要两个数", "请输入两个正整数，用空格隔开。\n例如：1071 462")
            return
        self._a0, self._b0 = vals
        steps = gcd.make_steps(self._a0, self._b0)
        self.player.set_steps(steps)
        self.draw_initial()

    # ---- 核心：画一步。state 是字典 {"a","b","q","r"}，高亮 key 是 "a"/"b" ----
    def draw_step(self, step) -> None:
        state = step.state
        a, b, q, r = state["a"], state["b"], state["q"], state["r"]
        hl = step.highlights
        self.canvas.delete("all")
        self._draw_header()
        self._draw_boxes(a, b, hl)
        w, h = _csize(self.canvas)
        box_bottom = h / 2 + 54
        # 除法算式：只有"做除法"的步骤（a、b 同时被高亮）才显示
        if "a" in hl and "b" in hl and q is not None:
            line = f"{a} ÷ {b} = {q} 余 {r}"
            if r == 0:
                line += "　（除尽！余数为 0，循环结束）"
            self.canvas.create_text(w / 2, box_bottom + 44, text=line,
                                    fill=config.COLOR_TEXT,
                                    font=("Microsoft YaHei", 15, "bold"))
        self.canvas.create_text(w / 2, h - 18, fill=config.MUTED,
                                font=("Microsoft YaHei", 9),
                                text="黄 = 正在做除法；红 = 正在更新 a、b；绿 = 答案已确定")

    def _draw_header(self) -> None:
        w, _h = _csize(self.canvas)
        title = f"求 gcd({self._a0}, {self._b0})" if (self._a0 or self._b0) else "辗转相除求最大公约数"
        self.canvas.create_text(w / 2, 24, fill=config.COLOR_TEXT,
                                font=("Microsoft YaHei", 12, "bold"), text=title)

    def _draw_boxes(self, a, b, hl) -> None:
        """画 a（被除数）、b（除数）两个盒子，颜色按高亮角色。"""
        w, h = _csize(self.canvas)
        box_w, box_h, gap = 150, 84, 70
        y = h / 2 - 30
        x_a = w / 2 - gap / 2 - box_w
        x_b = w / 2 + gap / 2
        for x, key, name, val in ((x_a, "a", "a（被除数）", a), (x_b, "b", "b（除数）", b)):
            color = ROLE_COLORS.get(hl.get(key), config.COLOR_DEFAULT)
            self.canvas.create_rectangle(x, y, x + box_w, y + box_h, fill=color, outline="")
            self.canvas.create_text(x + box_w / 2, y + 18, text=name, fill=config.COLOR_TEXT,
                                    font=("Microsoft YaHei", 10))
            self.canvas.create_text(x + box_w / 2, y + 52, text=str(val), fill=config.COLOR_TEXT,
                                    font=("Microsoft YaHei", 18, "bold"))

    def draw_initial(self) -> None:
        if self._a0 or self._b0:
            self.canvas.delete("all")
            self._draw_header()
            self._draw_boxes(self._a0, self._b0, {})
            w, h = _csize(self.canvas)
            self.canvas.create_text(w / 2, h / 2 + 80, fill=config.MUTED,
                                    font=("Microsoft YaHei", 10),
                                    text="点【开始】：用 b 除 a 取余，余数不为 0 就换着继续除")
        else:
            super().draw_initial()


# ======================= 单独调试入口 =======================
# 运行：python -m algo_app.views.gcd_view
if __name__ == "__main__":
    root = tk.Tk()
    root.title("辗转相除 - 单页调试")
    root.geometry("1000x640")
    apply_style(root)
    GcdView(root).pack(fill="both", expand=True)
    root.mainloop()
