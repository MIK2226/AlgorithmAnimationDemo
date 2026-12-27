# -*- coding: utf-8 -*-
"""希尔排序页面【组员 B 前端】—— 照 bubble_view.py 样板抄结构。

看点（后端已埋好）：
  gap 由大到小收缩。每轮先拿 key（紫）跨 gap 找落点，比 key 大的右移 gap 格。
  gap=1 那轮退化为普通插入排序，此时数组已基本有序，移动次数很少。
"""

# 允许直接运行本文件：把仓库根加入模块搜索路径
if __package__ in (None, ""):
    import sys as _sys
    from pathlib import Path as _Path
    _sys.path.insert(0, str(_Path(__file__).resolve().parent.parent.parent))

import tkinter as tk

from algo_app.algorithms import shell
from algo_app.views.base_view import BaseView, draw_bars, parse_numbers
from algo_app.views.widgets import apply_style

class ShellView(BaseView):
    title = "希尔排序"

    def __init__(self, parent):
        self._values: list[int] = []
        super().__init__(parent)

    def default_input(self) -> str:
        return "5 2 9 1 7 3"

    def presets(self) -> list[tuple[str, str]]:
        return [
            ("默认示例", "5 2 9 1 7 3"),
            ("已排序", "1 2 3 5 7 9"),
            ("逆序", "9 7 5 3 2 1"),
        ]

    def c_code(self) -> str:
        return shell.C_CODE

    def on_start(self) -> None:
        values = parse_numbers(self.input_var.get())
        if values is None:
            return
        self._values = values
        steps = shell.make_steps(values)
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
    root.title("希尔排序 - 单页调试")
    root.geometry("1000x640")
    apply_style(root)
    ShellView(root).pack(fill="both", expand=True)
    root.mainloop()