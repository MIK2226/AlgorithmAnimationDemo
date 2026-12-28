# -*- coding: utf-8 -*-
"""埃氏筛法求素数【组员 D 前端】—— 照 bubble_view.py 样板抄结构。

本页只负责"画"，计算全部来自后端 algorithms/sieve.py（组员 C）。
输入格式：一个整数 n（筛出 2 ~ n 的素数），例如：30

看点（答辩可讲）：
  1. 从 2 开始，遇到素数就划掉它的全部倍数；1 不是素数。
  2. 划倍数从 p² 开始——比 p² 小的倍数早已被更小的素数划掉（不重不漏）。
  3. 已经被划过的格子不重复计、不重复演示。
"""

# 允许直接运行本文件：把仓库根加入模块搜索路径
if __package__ in (None, ""):
    import sys as _sys
    from pathlib import Path as _Path
    _sys.path.insert(0, str(_Path(__file__).resolve().parent.parent.parent))

import math
import tkinter as tk
from tkinter import messagebox

from algo_app import config
from algo_app.algorithms import sieve
from algo_app.views.base_view import BaseView, draw_grid, parse_numbers
from algo_app.views.widgets import apply_style


def _csize(canvas: tk.Canvas) -> tuple[int, int]:
    """画布当前宽高；窗口还没布局时给默认值。"""
    w, h = canvas.winfo_width(), canvas.winfo_height()
    return (w if w > 1 else 600), (h if h > 1 else 400)


def _grid_layout(canvas: tk.Canvas, count: int) -> tuple[int, int]:
    """挑网格的行数/列数：(行, 列)。
    要求：① 顶部留出 30px 给标题文字（网格不能顶到画布顶）；② 格子边长
    在 22~90px 之间（太小看不清、太大又浪费）。列数从少往多试，第一个
    满足的就是格子最大的方案。"""
    w, h = _csize(canvas)
    for cols in range(4, 31):
        rows = math.ceil(count / cols)
        cell = min((w - 20) / cols, (h - 20) / rows)
        if rows * cell <= h - 60 and 22 <= cell <= 90:
            return rows, cols
    return math.ceil(count / 10), 10   # 兜底：画布异常小的时候用 10 列


class SieveView(BaseView):
    """埃氏筛法页：数字网格 + 逐轮划倍数涂色。"""

    title = "埃氏筛法求素数"

    def __init__(self, parent):
        self._n = 0
        super().__init__(parent)

    # ---- 示例数据 ----
    def default_input(self) -> str:
        return "30"

    def presets(self) -> list[tuple[str, str]]:
        return [
            ("默认示例（n=30）", "30"),
            ("小范围（n=10）", "10"),
            ("最小素数（n=2）", "2"),
            ("一百以内（n=100）", "100"),
        ]

    # ---- C 源码：直接引用后端文件里的 C_CODE ----
    def c_code(self) -> str:
        return sieve.C_CODE

    # ---- 点[开始]：读输入 → 调后端 → 装步骤 ----
    def on_start(self) -> None:
        vals = parse_numbers(self.input_var.get())
        if vals is None:
            return
        if len(vals) != 1:
            messagebox.showwarning("要一个数", "请输入一个整数 n（筛出 2~n 的素数）。\n例如：30")
            return
        n = vals[0]
        if n > 150:
            messagebox.showwarning("太大了", "演示最多筛到 150，不然格子看不清。")
            return
        self._n = n
        steps = sieve.make_steps(n)
        self.player.set_steps(steps)
        self.draw_initial()

    # ---- 核心：画一步。后端高亮的 key 是数字本身，这里换算成网格下标 ----
    def draw_step(self, step) -> None:
        state = step.state
        prime = state.get("prime", [])
        n = state.get("n", 0)
        if not prime:
            self.canvas.delete("all")
            w, h = _csize(self.canvas)
            self.canvas.create_text(w / 2, h / 2, fill=config.COLOR_TEXT,
                                    text=f"n = {n}：小于 2 的范围里没有素数（1 不是素数，2 才是最小的素数）")
            return
        vals = list(range(2, n + 1))
        hl = {k - 2: role for k, role in step.highlights.items() if 2 <= k <= n}
        rows, cols = _grid_layout(self.canvas, len(vals))
        draw_grid(self.canvas, rows, cols, vals, hl)
        w, _h = _csize(self.canvas)
        self.canvas.create_text(w / 2, 22, fill=config.COLOR_TEXT,
                                font=("Microsoft YaHei", 11, "bold"),
                                text=f"筛 2 ~ {n} 的素数　（绿 = 素数候选，红 = 被划掉，紫 = 当前素数 p）")

    def draw_initial(self) -> None:
        if self._n >= 2:
            vals = list(range(2, self._n + 1))
            rows, cols = _grid_layout(self.canvas, len(vals))
            draw_grid(self.canvas, rows, cols, vals)
            w, _h = _csize(self.canvas)
            self.canvas.create_text(w / 2, 22, fill=config.COLOR_TEXT,
                                    font=("Microsoft YaHei", 11, "bold"),
                                    text=f"2 ~ {self._n} 的候选数　点【开始】开始筛")
        else:
            super().draw_initial()


# ======================= 单独调试入口 =======================
# 运行：python -m algo_app.views.sieve_view
if __name__ == "__main__":
    root = tk.Tk()
    root.title("埃氏筛法 - 单页调试")
    root.geometry("1000x640")
    apply_style(root)
    SieveView(root).pack(fill="both", expand=True)
    root.mainloop()
