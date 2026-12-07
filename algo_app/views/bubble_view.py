# -*- coding: utf-8 -*-
"""冒泡排序【样板页面】—— 组长写，界面端组员（B/D）照这个抄结构。

组员写自己页面时，复制本文件改名，然后只改这几处（都有 TODO 标记）：
  TODO-1  类名（改成 XxxView，和 app.py 注册表里登记的一致）
  TODO-2  default_input / presets：自己算法的示例数据
  TODO-3  c_code：换成自己算法的 C 源码（行号要和后端 Step.line 对齐）
  TODO-4  on_start：调自己后端的 make_steps
  TODO-5  draw_step：用画图函数画自己算法的一步
其余（播放条/解说/统计/代码高亮）全部自动，一行都不用动。

单独调试本页：python -m algo_app.views.bubble_view
"""

# 允许直接运行本文件：把仓库根加入模块搜索路径
if __package__ in (None, ""):
    import sys as _sys
    from pathlib import Path as _Path
    _sys.path.insert(0, str(_Path(__file__).resolve().parent.parent.parent))

import tkinter as tk

from algo_app.algorithms import bubble
from algo_app.views.base_view import BaseView, draw_bars, parse_numbers
from algo_app.views.widgets import apply_style


class BubbleView(BaseView):                    # TODO-1 组员改类名
    title = "冒泡排序"

    def __init__(self, parent):
        self._values: list[int] = []
        super().__init__(parent)

    # ---- TODO-2 示例数据：换成自己算法的 ----
    def default_input(self) -> str:
        return "5 2 9 1 7 3"

    def presets(self) -> list[tuple[str, str]]:
        return [
            ("默认示例", "5 2 9 1 7 3"),
            ("已排序（看提前终止）", "1 2 3 5 7 9"),
            ("逆序（最坏情况）", "9 7 5 3 2 1"),
            ("全部相同（0 次交换）", "3 3 3 3 3"),
        ]

    # ---- TODO-3 C 源码：行号必须和后端 Step.line 对齐 ----
    def c_code(self) -> str:
        return bubble.C_CODE

    # ---- TODO-4 点[开始]：读输入 → 调后端 → 装步骤 ----
    def on_start(self) -> None:
        values = parse_numbers(self.input_var.get())
        if values is None:
            return
        self._values = values
        steps = bubble.make_steps(values)      # 组员换成自己后端的 make_steps
        self.player.set_steps(steps)
        self.draw_initial()

    # ---- TODO-5 核心：把一步画出来。本页用柱状图，查找页可换 draw_row ----
    def draw_step(self, step) -> None:
        draw_bars(self.canvas, step.state, step.highlights)

    def draw_initial(self) -> None:
        if self._values:
            draw_bars(self.canvas, self._values)
        else:
            super().draw_initial()


# ======================= 单独调试入口 =======================
# 运行：python -m algo_app.views.bubble_view
if __name__ == "__main__":
    root = tk.Tk()
    root.title("冒泡排序 - 单页调试")
    root.geometry("1000x640")
    apply_style(root)
    BubbleView(root).pack(fill="both", expand=True)
    root.mainloop()