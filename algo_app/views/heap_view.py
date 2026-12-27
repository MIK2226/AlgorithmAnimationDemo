# -*- coding: utf-8 -*-
"""堆排序页面【组员 B 前端】—— 照 bubble_view.py 样板抄结构。

本页和其它 5 个排序页唯一不同：draw_step 用 draw_tree（层序二叉树）而不是 draw_bars。
堆是"数组当二叉树看"（下标 i 的孩子是 2i+1 / 2i+2），树图能直观看出
"建大顶堆 → 反复把堆顶换到末尾"。
注意：draw_tree 不带弧线移动动画，每步整树重画——这是 base_view 本来的实现。
"""

# 允许直接运行本文件：把仓库根加入模块搜索路径
if __package__ in (None, ""):
    import sys as _sys
    from pathlib import Path as _Path
    _sys.path.insert(0, str(_Path(__file__).resolve().parent.parent.parent))

import tkinter as tk

from algo_app.algorithms import heap
from algo_app.views.base_view import BaseView, draw_tree, parse_numbers
from algo_app.views.widgets import apply_style

class HeapView(BaseView):
    title = "堆排序"

    def __init__(self, parent):
        self._values: list[int] = []
        super().__init__(parent)

    def default_input(self) -> str:
        return "5 2 9 1 7 3"

    def presets(self) -> list[tuple[str, str]]:
        return [
            ("默认示例", "5 2 9 1 7 3"),
            ("已排序", "1 2 3 5 7 9"),
            ("三元素（可手算）", "1 2 3"),
        ]

    def c_code(self) -> str:
        return heap.C_CODE

    def on_start(self) -> None:
        values = parse_numbers(self.input_var.get())
        if values is None:
            return
        self._values = values
        steps = heap.make_steps(values)
        self.player.set_steps(steps)
        self.draw_initial()

    def draw_step(self, step) -> None:
        # 堆页唯一看点：用层序二叉树画，下标 i 的孩子是 2i+1 / 2i+2
        draw_tree(self.canvas, step.state, step.highlights)

    def draw_initial(self) -> None:
        if self._values:
            draw_tree(self.canvas, self._values)
        else:
            super().draw_initial()

if __name__ == "__main__":
    root = tk.Tk()
    root.title("堆排序 - 单页调试")
    root.geometry("1000x640")
    apply_style(root)
    HeapView(root).pack(fill="both", expand=True)
    root.mainloop()