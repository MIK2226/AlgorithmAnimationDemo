# -*- coding: utf-8 -*-
"""插值查找【组员 D 前端】—— 照 bubble_view.py 样板抄结构。

本页只负责"画"，计算全部来自后端 algorithms/interpolation.py（组员 A）。
输入格式：数组 + "找" + 目标值，例如：10 20 30 40 50 60 70 找 30（数组必须有序）。

看点（答辩可讲）：
  1. 和二分"永远取正中"不同，插值按"数值比例"估计位置，分布均匀时往往一步命中。
  2. 分母 a[high]-a[low] 为 0（区间内数值全相同）时不能按比例算，单独判断。
  3. 分布极不均匀时估计会退化——用"不均匀分布"预设可以现场演示。
"""

# 允许直接运行本文件：把仓库根加入模块搜索路径
if __package__ in (None, ""):
    import sys as _sys
    from pathlib import Path as _Path
    _sys.path.insert(0, str(_Path(__file__).resolve().parent.parent.parent))

import tkinter as tk
from tkinter import messagebox

from algo_app import config
from algo_app.algorithms import interpolation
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
        messagebox.showwarning("缺目标", "输入格式：数组 + “找” + 目标值。\n例如：10 20 30 40 50 找 30")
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


class InterpolationView(BaseView):
    """插值查找页：横排格子 + low/pos/high 三指针 + 已丢弃区间标注。"""

    title = "插值查找"

    def __init__(self, parent):
        self._values: list[int] = []
        self._target: int | None = None
        super().__init__(parent)

    # ---- 示例数据 ----
    def default_input(self) -> str:
        return "10 20 30 40 50 60 70 找 30"

    def presets(self) -> list[tuple[str, str]]:
        return [
            ("均匀分布（一步命中）", "10 20 30 40 50 60 70 找 30"),
            ("默认示例（查 7）", "1 2 3 5 7 9 找 7"),
            ("全部相同（分母为 0）", "7 7 7 7 7 找 7"),
            ("全部相同且不存在（分母为 0）", "7 7 7 7 7 找 9"),
            ("不均匀分布（估计退化）", "1 2 3 4 5 100 找 99"),
        ]

    # ---- C 源码：直接引用后端文件里的 C_CODE ----
    def c_code(self) -> str:
        return interpolation.C_CODE

    # ---- 点[开始]：读输入 → 调后端 → 装步骤 ----
    def on_start(self) -> None:
        parsed = _parse_search(self.input_var.get())
        if parsed is None:
            return
        self._values, self._target = parsed
        steps = interpolation.make_steps(self._values, self._target)
        self.player.set_steps(steps)
        self.draw_initial()

    # ---- 核心：画一步（state 里的 "mid" 装的是按比例估计出的 pos）----
    def draw_step(self, step) -> None:
        state = step.state
        arr = state["数组"]
        if not arr:
            self.canvas.delete("all")
            w, h = _csize(self.canvas)
            self.canvas.create_text(w / 2, h / 2, fill=config.COLOR_TEXT,
                                    text="数组为空：没有可查找的元素")
            return
        low, pos, high = state["low"], state["mid"], state["high"]
        # 三指针标记；三个指针重合（只剩一个元素/分母为 0）时合成"重合"标签
        labs: dict[int, str] = {}
        if low == pos == high:
            if 0 <= low < len(arr):
                labs[low] = "重合"
        else:
            for idx, name in ((low, "low"), (high, "high"), (pos, "pos")):
                if 0 <= idx < len(arr):
                    labs[idx] = f"{labs[idx]}/{name}" if idx in labs else name
        draw_row(self.canvas, arr, step.highlights, labs)
        self._decorate(arr, low, pos, high, state["目标"])

    def _decorate(self, arr, low, pos, high, target) -> None:
        """附加信息：目标文字 + "已丢弃区间"的括号标注。"""
        w, h = _csize(self.canvas)
        if low > high:
            self.canvas.create_text(w / 2, 24, fill=config.COLOR_TEXT,
                                    font=("Microsoft YaHei", 11, "bold"),
                                    text=f"目标：{target}　区间已空，没找到")
            return
        self.canvas.create_text(w / 2, 24, fill=config.COLOR_TEXT,
                                font=("Microsoft YaHei", 11, "bold"),
                                text=f"目标：{target}　当前区间 [low, high] = [{low}, {high}]"
                                + ("　（黄=按比例估计的位置正在比较，绿=命中）" if 0 <= pos < len(arr) else ""))
        if pos < 0:
            return  # 还没估计位置（初始步/提示步）：不画丢弃标记
        n = len(arr)
        cell = min(64, (w - 40) / n)
        x_start = (w - n * cell) / 2
        y_top = (h - 44) / 2 - 20
        for lo, hi in ((0, low - 1), (high + 1, n - 1)):
            if lo > hi:
                continue
            x0 = x_start + lo * cell
            x1 = x_start + (hi + 1) * cell
            y = y_top - 26
            self.canvas.create_line(x0, y, x1, y, fill=config.MUTED)
            self.canvas.create_line(x0, y - 5, x0, y + 5, fill=config.MUTED)
            self.canvas.create_line(x1, y - 5, x1, y + 5, fill=config.MUTED)
            self.canvas.create_text((x0 + x1) / 2, y - 13, text="已丢弃",
                                    fill=config.MUTED, font=("Microsoft YaHei", 9))

    def draw_initial(self) -> None:
        if self._values:
            draw_row(self.canvas, self._values)
            w, _h = _csize(self.canvas)
            self.canvas.create_text(w / 2, 24, fill=config.COLOR_TEXT,
                                    font=("Microsoft YaHei", 11, "bold"),
                                    text=f"目标：{self._target}　点【开始】按比例估计位置（数组须有序）")
        else:
            super().draw_initial()


# ======================= 单独调试入口 =======================
# 运行：python -m algo_app.views.interpolation_view
if __name__ == "__main__":
    root = tk.Tk()
    root.title("插值查找 - 单页调试")
    root.geometry("1000x640")
    apply_style(root)
    InterpolationView(root).pack(fill="both", expand=True)
    root.mainloop()
