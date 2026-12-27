# -*- coding: utf-8 -*-
"""插入排序页面【组员 B 前端】—— 照 bubble_view.py 样板抄结构。

看点（后端已埋好）：
  紫色 key = 本轮要插入的牌；比它大的元素逐个右移腾位（红色 swap），不是两两交换。
  左边 0~i-1 始终已排好（绿色）。
"""

# 允许直接运行本文件：把仓库根加入模块搜索路径
if __package__ in (None, ""):
    import sys as _sys
    from pathlib import Path as _Path
    _sys.path.insert(0, str(_Path(__file__).resolve().parent.parent.parent))

import tkinter as tk

from algo_app.algorithms import insertion
from algo_app.views.base_view import BaseView, draw_bars, parse_numbers
from algo_app.views.widgets import apply_style

class InsertionView(BaseView):
    title = "插入排序"

    def __init__(self, parent):
        self._values: list[int] = []
        super().__init__(parent)

    def default_input(self) -> str:
        return "5 2 9 1 7 3"

    def presets(self) -> list[tuple[str, str]]:
        return [
            ("默认示例", "5 2 9 1 7 3"),
            ("已排序（移动 0 次）", "1 2 3 5 7 9"),
            ("逆序（最坏情况）", "9 7 5 3 2 1"),
        ]

    def c_code(self) -> str:
        return insertion.C_CODE

    def on_start(self) -> None:
        values = parse_numbers(self.input_var.get())
        if values is None:
            return
        self._values = values
        steps = insertion.make_steps(values)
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
    root.title("插入排序 - 单页调试")
    root.geometry("1000x640")
    apply_style(root)
    InsertionView(root).pack(fill="both", expand=True)
    root.mainloop()