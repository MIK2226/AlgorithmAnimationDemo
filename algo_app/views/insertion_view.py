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

class InsertionView(BaseView):
    title = "插入排序"

    def __init__(self, parent):
        self._values: list[int] = []
        self._key_value = None      # 本轮被拿出来的 key（待插入值）
        self._key_hole = None       # key 当前所在的“洞位”下标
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
        self._key_value = None
        self._key_hole = None
        steps = insertion.make_steps(values)
        self.player.set_steps(steps)
        self.draw_initial()

    def draw_step(self, step) -> None:
        state = list(step.state)
        hl = dict(step.highlights)

        # 跟踪本轮 key：key 步记下它，右移步把洞位移到来源下标，插入步清除。
        if step.line == insertion._L_KEY:
            pivots = [k for k, v in hl.items() if v == "pivot"]
            if pivots:
                self._key_hole = pivots[0]
                self._key_value = state[self._key_hole]
        elif step.line == insertion._L_SHIFT:
            swaps = sorted(k for k, v in hl.items() if v == "swap")
            if len(swaps) >= 2 and self._key_value is not None:
                self._key_hole = swaps[0]   # 右移后留下的洞位 = 较小的来源下标
        elif step.line == insertion._L_INSERT:
            self._key_hole = None
            self._key_value = None

        # 后端 state 在右移时 key 不在数组里（数组会临时出现重复值），
        # 这里把 key 放回洞位，恢复成“真正的一个排列”，弧线动效才正确。
        display = list(state)
        if (self._key_hole is not None and self._key_value is not None
                and 0 <= self._key_hole < len(display)):
            display[self._key_hole] = self._key_value
            for k, v in list(hl.items()):
                if v == "pivot" and k != self._key_hole:
                    hl.pop(k, None)
            hl[self._key_hole] = "pivot"
        draw_bars(self.canvas, display, hl)

    def draw_initial(self) -> None:
        if self._values:
            draw_bars(self.canvas, self._values)
        else:
            super().draw_initial()

if __name__ == "__main__":
    root = tk.Tk()
    root.title("插入排序 - 单页调试")
    root.geometry("1000x640")
    InsertionView(root).pack(fill="both", expand=True)
    root.mainloop()