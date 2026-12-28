# -*- coding: utf-8 -*-
"""分块查找【组员 D 前端】—— 照 bubble_view.py 样板抄结构。

本页只负责"画"，计算全部来自后端 algorithms/block.py（组员 A）。
输入格式：数组 + "找" + 目标值，例如：22 10 15 33 8 41 27 找 27。
输入会被自动排序再分块（分块查找要求块间有序）。

看点（答辩可讲）：
  1. 两级查找：先在"索引表"（每块最大值）里定块，再在块内顺序查找。
  2. 块大小取 √n 时平均性能最好（约 √n + √n 次比较），介于顺序查找和二分之间。
  3. 紫色虚线 = 块边界，紫框 = 当前正在查的块。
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
from algo_app.algorithms import block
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
        messagebox.showwarning("缺目标", "输入格式：数组 + “找” + 目标值。\n例如：22 10 15 33 8 41 27 找 27")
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


class BlockView(BaseView):
    """分块查找页：横排格子 + 索引表 + 块边界虚线 + 当前块紫框。"""

    title = "分块查找"

    def __init__(self, parent):
        self._values: list[int] = []
        self._target: int | None = None
        super().__init__(parent)

    # ---- 示例数据 ----
    def default_input(self) -> str:
        return "22 10 15 33 8 41 27 找 27"

    def presets(self) -> list[tuple[str, str]]:
        return [
            ("默认示例（查 27）", "22 10 15 33 8 41 27 找 27"),
            ("查最大数（定到最后一块）", "3 1 4 1 5 9 2 6 5 找 9"),
            ("目标比所有数都大（找不到）", "7 7 7 7 7 找 9"),
            ("目标不在任何块里（找不到）", "1 3 5 7 9 11 找 6"),
        ]

    # ---- C 源码：直接引用后端文件里的 C_CODE ----
    def c_code(self) -> str:
        return block.C_CODE

    # ---- 点[开始]：读输入 → 调后端 → 装步骤 ----
    def on_start(self) -> None:
        parsed = _parse_search(self.input_var.get())
        if parsed is None:
            return
        self._values, self._target = parsed
        steps = block.make_steps(self._values, self._target)
        self.player.set_steps(steps)
        self.draw_initial()

    # ---- 核心：画一步。块结构（索引表/边界/当前块）在 _decorate 里画 ----
    def draw_step(self, step) -> None:
        state = step.state
        arr = state["数组"]
        if not arr:
            self.canvas.delete("all")
            w, h = _csize(self.canvas)
            self.canvas.create_text(w / 2, h / 2, fill=config.COLOR_TEXT,
                                    text="数组为空：没有可查找的元素")
            return
        draw_row(self.canvas, arr, step.highlights)
        self._decorate(arr, step)

    def _decorate(self, arr, step) -> None:
        """分块查找独有看点：索引表（各块最大值）+ 块边界虚线 + 当前块紫框。"""
        state = step.state
        low, mid, high = state["low"], state["mid"], state["high"]
        target = state["目标"]
        w, h = _csize(self.canvas)
        n = len(arr)
        bs = max(1, math.isqrt(n))
        nb = (n + bs - 1) // bs
        cell = min(64, (w - 40) / n)
        x_start = (w - n * cell) / 2
        y_top = (h - 44) / 2 - 20

        self.canvas.create_text(w / 2, 22, fill=config.COLOR_TEXT,
                                font=("Microsoft YaHei", 11, "bold"),
                                text=f"目标：{target}　块大小 bs = √{n} ≈ {bs}，共 {nb} 块")
        # 索引表：每块一个格子，标出该块的最大值
        index_y = y_top - 52
        cur_block = low // bs if mid >= 0 else -1
        for b in range(nb):
            last = min((b + 1) * bs - 1, n - 1)
            x0 = x_start + (b * bs) * cell
            x1 = x_start + (last + 1) * cell
            color = config.COLOR_COMPARE if b == cur_block else config.COLOR_BG
            self.canvas.create_rectangle(x0, index_y, x1, index_y + 22,
                                         fill=color, outline=config.BORDER)
            self.canvas.create_text((x0 + x1) / 2, index_y + 11, text=str(arr[last]),
                                    fill=config.COLOR_TEXT, font=("Microsoft YaHei", 9))
        self.canvas.create_text(x_start - 8, index_y + 11, anchor="e", text="索引表\n(块最大值)",
                                fill=config.MUTED, font=("Microsoft YaHei", 9))
        # 块边界虚线
        for b in range(1, nb):
            x = x_start + (b * bs) * cell
            self.canvas.create_line(x, y_top - 6, x, y_top + 50, fill=config.COLOR_PIVOT,
                                    width=2, dash=(4, 3))
        # 当前块紫框
        if 0 <= low <= mid <= high:
            x0 = x_start + low * cell
            x1 = x_start + (high + 1) * cell
            self.canvas.create_rectangle(x0, y_top - 4, x1, y_top + 48,
                                         outline=config.COLOR_PIVOT, width=3)
        self.canvas.create_text(w / 2, h - 14, fill=config.MUTED,
                                font=("Microsoft YaHei", 9),
                                text="紫色虚线 = 块边界；紫框 = 当前在查的块；黄 = 正在比较")

    def draw_initial(self) -> None:
        if self._values:
            draw_row(self.canvas, sorted(self._values))
            w, _h = _csize(self.canvas)
            self.canvas.create_text(w / 2, 24, fill=config.COLOR_TEXT,
                                    font=("Microsoft YaHei", 11, "bold"),
                                    text="输入会先排序、再按 √n 切成块（块间有序是分块查找的前提）")
        else:
            super().draw_initial()


# ======================= 单独调试入口 =======================
# 运行：python -m algo_app.views.block_view
if __name__ == "__main__":
    root = tk.Tk()
    root.title("分块查找 - 单页调试")
    root.geometry("1000x640")
    apply_style(root)
    BlockView(root).pack(fill="both", expand=True)
    root.mainloop()
