# -*- coding: utf-8 -*-
"""顺序查找【组员 D 前端】—— 照 bubble_view.py 样板抄结构。

本页只负责"画"，计算全部来自后端 algorithms/sequential.py（组员 A）。
输入格式：数组 + "找" + 目标值，例如：5 2 9 1 7 3 找 7

看点（答辩可讲）：
  1. 指针从左到右逐个扫，命中立即停（break），不会比完整数组。
  2. 全部比完都没命中才判定"没找到"，共比较 n 次。
  3. 顺序查找不要求数组有序——任何数组都能查。
"""

# 允许直接运行本文件：把仓库根加入模块搜索路径
if __package__ in (None, ""):
    import sys as _sys
    from pathlib import Path as _Path
    _sys.path.insert(0, str(_Path(__file__).resolve().parent.parent.parent))

import tkinter as tk
from tkinter import messagebox

from algo_app import config
from algo_app.algorithms import sequential
from algo_app.views.base_view import BaseView, draw_row
from algo_app.views.widgets import apply_style


def _csize(canvas: tk.Canvas) -> tuple[int, int]:
    """画布当前宽高；窗口还没布局时给默认值。"""
    w, h = canvas.winfo_width(), canvas.winfo_height()
    return (w if w > 1 else 600), (h if h > 1 else 400)


def _parse_search(text: str):
    """把"数组 + 找 + 目标"的输入文字拆成 (数组列表, 目标值)。
    格式不对就弹窗提示并返回 None。"""
    raw = text.replace("，", " ").replace(",", " ").split()
    if "找" not in raw:
        messagebox.showwarning("缺目标", "输入格式：数组 + “找” + 目标值。\n例如：5 2 9 1 7 3 找 7")
        return None
    idx = raw.index("找")
    arr_tokens, tgt_tokens = raw[:idx], raw[idx + 1:]
    if not arr_tokens:
        messagebox.showwarning("数组为空", "“找”前面没有数组。\n例如：1 2 3 找 3")
        return None
    if len(tgt_tokens) != 1:
        messagebox.showwarning("目标不对", "“找”后面必须恰好一个整数目标。\n例如：1 2 3 找 3")
        return None
    try:
        arr = [int(x) for x in arr_tokens]
        target = int(tgt_tokens[0])
    except ValueError:
        messagebox.showwarning("格式不对", "只能输入整数。\n例如：1 2 3 找 3")
        return None
    if len(arr) > 60:
        messagebox.showwarning("数据太多", "演示最多支持 60 个数，太多画面就挤成一团了。")
        return None
    return arr, target


class SequentialView(BaseView):
    """顺序查找页：横排格子 + 当前比较位置指针。"""

    title = "顺序查找"

    def __init__(self, parent):
        self._values: list[int] = []
        self._target: int | None = None
        super().__init__(parent)

    # ---- 示例数据 ----
    def default_input(self) -> str:
        return "5 2 9 1 7 3 找 7"

    def presets(self) -> list[tuple[str, str]]:
        return [
            ("默认示例（7 在第 4 位）", "5 2 9 1 7 3 找 7"),
            ("目标在开头（一步命中）", "9 5 2 1 7 3 找 9"),
            ("目标不存在（比完整个数组）", "10 20 30 40 找 25"),
            ("全部相同（第一个就命中）", "3 3 3 3 3 找 3"),
        ]

    # ---- C 源码：直接引用后端文件里的 C_CODE ----
    def c_code(self) -> str:
        return sequential.C_CODE

    # ---- 点[开始]：读输入 → 调后端 → 装步骤 ----
    def on_start(self) -> None:
        parsed = _parse_search(self.input_var.get())
        if parsed is None:
            return
        self._values, self._target = parsed
        steps = sequential.make_steps(self._values, self._target)
        self.player.set_steps(steps)
        self.draw_initial()

    # ---- 核心：画一步。横排格子 + 当前指针 ----
    def draw_step(self, step) -> None:
        state = step.state
        arr, cur = state["数组"], state["当前"]
        target = state["目标"]
        if not arr:
            self.canvas.delete("all")
            w, h = _csize(self.canvas)
            self.canvas.create_text(w / 2, h / 2, fill=config.COLOR_TEXT,
                                    text=f"数组为空：没有可比较的元素，没找到 {target}")
            return
        markers = {cur: "当前 i"} if 0 <= cur < len(arr) else {}
        draw_row(self.canvas, arr, step.highlights, markers)
        w, _h = _csize(self.canvas)
        self.canvas.create_text(w / 2, 24, fill=config.COLOR_TEXT,
                                font=("Microsoft YaHei", 11, "bold"),
                                text=f"目标：{target}　（黄=正在比较，绿=命中）")

    def draw_initial(self) -> None:
        if self._values:
            draw_row(self.canvas, self._values)
            w, _h = _csize(self.canvas)
            self.canvas.create_text(w / 2, 24, fill=config.COLOR_TEXT,
                                    font=("Microsoft YaHei", 11, "bold"),
                                    text=f"目标：{self._target}　点【开始】逐个比较")
        else:
            super().draw_initial()


# ======================= 单独调试入口 =======================
# 运行：python -m algo_app.views.sequential_view
if __name__ == "__main__":
    root = tk.Tk()
    root.title("顺序查找 - 单页调试")
    root.geometry("1000x640")
    apply_style(root)
    SequentialView(root).pack(fill="both", expand=True)
    root.mainloop()
