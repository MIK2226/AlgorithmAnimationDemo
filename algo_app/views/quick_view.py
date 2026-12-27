# -*- coding: utf-8 -*-
"""快速排序页面【组员 B 前端】—— 照 bubble_view.py 样板抄结构。

看点（后端已埋好）：
  紫色 pivot = 当前基准（固定取区间末尾 a[high]）。黄色 j 与基准比较，
  红色 = 实际交换位置。基准归位后变绿，后续递归不再碰它。
  后端用 Lomuto + 末尾基准：已排序输入会退化为 O(n²)，正好当反例演示。
"""

# 允许直接运行本文件：把仓库根加入模块搜索路径
if __package__ in (None, ""):
    import sys as _sys
    from pathlib import Path as _Path
    _sys.path.insert(0, str(_Path(__file__).resolve().parent.parent.parent))

import tkinter as tk

from algo_app.algorithms import quick
from algo_app.views.base_view import BaseView, draw_bars, parse_numbers
from algo_app.views.widgets import apply_style

class QuickView(BaseView):
    title = "快速排序"

    def __init__(self, parent):
        self._values: list[int] = []
        super().__init__(parent)

    def default_input(self) -> str:
        return "5 2 9 1 7 3"

    def presets(self) -> list[tuple[str, str]]:
        return [
            ("默认示例", "5 2 9 1 7 3"),
            ("已排序（退化为 O(n²)）", "1 2 3 5 7 9"),
            ("逆序", "9 7 5 3 2 1"),
        ]

    def c_code(self) -> str:
        return quick.C_CODE

    def on_start(self) -> None:
        values = parse_numbers(self.input_var.get())
        if values is None:
            return
        self._values = values
        steps = quick.make_steps(values)
        self.player.set_steps(steps)
        self.draw_initial()

    def draw_step(self, step) -> None:
        draw_bars(self.canvas, step.state, step.highlights)

    def draw_initial(self) -> None:
        if self._values:
            draw_bars(self.canvas, self._values)
        else:
            super().draw_initial()

if __name__ == "__main__":
    root = tk.Tk()
    root.title("快速排序 - 单页调试")
    root.geometry("1000x640")
    apply_style(root)
    QuickView(root).pack(fill="both", expand=True)
    root.mainloop()