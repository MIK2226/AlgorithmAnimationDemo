# -*- coding: utf-8 -*-
"""页面统一模板（组长维护，组员禁改本文件）。

每个演示页都长一样，五个区：
  ①参数区：输入框 + 示例下拉框 + [载入示例] [开始]
  ②画布区：Canvas —— 组员唯一要填的地方：draw_step()
  ③步骤解说区：当前这一步在干嘛（自动）
  ④统计区：比较/交换等计数（自动）
  ⑤播放条：上一步 / 播放暂停 / 下一步 / 倍速滑块（自动）

组员写自己页面时，继承 BaseView，只需覆写这几个方法（照 bubble_view 抄）：
  - default_input()  输入框里的默认数据
  - presets()        [载入示例] 下拉框里的预设数据
  - c_code()         右侧要显示的 C 语言源码（字符串，没有就不写）
  - on_start()       点[开始]后：读输入 → 调后端 make_steps → player.set_steps
  - draw_step(step)  ★核心TODO★ 把一步画到 self.canvas 上（可用下面4个画图函数）
  - draw_initial()   可选：还没开始时画布上画什么

单独调试自己这一页（不用开主程序）：
  python -m algo_app.views.文件名
"""

# 允许直接运行本文件（python 路径/xxx.py）：把仓库根加入模块搜索路径
if __package__ in (None, ""):
    import sys as _sys
    from pathlib import Path as _Path
    _sys.path.insert(0, str(_Path(__file__).resolve().parent.parent.parent))

import math
import tkinter as tk
from tkinter import messagebox, ttk

from algo_app import config
from algo_app.core.player import StepPlayer
from algo_app.core.steps import Step
from algo_app.views.anim import Anim, lerp_color
from algo_app.views.widgets import RoundedButton, apply_style, _rr_points

# 高亮角色 → 颜色。后端 Step.highlights 里只写角色名，这里统一上色。
ROLE_COLORS = {
    "compare": config.COLOR_COMPARE,   # 黄：正在比较
    "swap": config.COLOR_SWAP,         # 红：正在交换/移动
    "sorted": config.COLOR_SORTED,     # 绿：已排好/已确定
    "pivot": config.COLOR_PIVOT,       # 紫：基准等特殊标记
}


def parse_numbers(text: str) -> list[int] | None:
    """把输入框文字变成整数列表。支持空格/逗号/中文逗号分隔。
    格式不对会弹窗提示并返回 None —— 页面里拿到 None 就直接 return。"""
    raw = text.replace("，", " ").replace(",", " ").split()
    if not raw:
        messagebox.showwarning("输入为空", "请先输入一组整数，比如：5 2 9 1 7 3")
        return None
    try:
        values = [int(x) for x in raw]
    except ValueError:
        messagebox.showwarning("格式不对", "只能输入整数，用空格或逗号隔开。\n例如：5 2 9 1 7 3")
        return None
    if len(values) > 60:
        messagebox.showwarning("数据太多", "演示最多支持 60 个数，太多画面就挤成一团了。")
        return None
    return values


class BaseView(ttk.Frame):
    """五区统一模板。子类只填画布，其余全部自动。"""

    title = "未命名页面"

    def __init__(self, parent):
        super().__init__(parent, padding=8)
        self._last_step: Step | None = None
        self._build_params()
        self._build_middle()
        self._build_playbar()
        self.player = StepPlayer(self, on_step=self._show_step)
        self.canvas.bind("<Configure>", lambda _e: self._redraw())
        self._refresh_controls()

    # ================= 子类可覆写的钩子（组员填空处） =================

    def default_input(self) -> str:
        """输入框默认数据。子类覆写。"""
        return "5 2 9 1 7 3"

    def presets(self) -> list[tuple[str, str]]:
        """[载入示例] 下拉框：[(名字, 数据文字), ...]。子类覆写。"""
        return [("默认示例", self.default_input())]

    def c_code(self) -> str:
        """右侧 C 语言源码。返回空字符串则不显示代码面板。子类覆写。"""
        return ""

    def on_start(self) -> None:
        """点[开始]后干什么。子类必须覆写：
        读 self.input_var.get() → parse_numbers → 调后端 make_steps →
        self.player.set_steps(steps) → self.draw_initial() 或画第一步。"""
        messagebox.showinfo("还没填 TODO", "这个页面还没有覆写 on_start()，\n请照 bubble_view.py 样板填。")

    def draw_step(self, step: Step) -> None:
        """★组员唯一的核心 TODO★ 把"这一步"画到 self.canvas 上。
        可用工具：draw_bars / draw_row / draw_tree / draw_grid（见本文件下方）。
        step.state 是数据快照，step.highlights 是 {下标: 角色}。"""
        self.canvas.delete("all")
        w, h = _canvas_size(self.canvas)
        self.canvas.create_text(w / 2, h / 2, fill=config.COLOR_TEXT,
                                text="TODO：在 draw_step() 里画这一步\n（照 bubble_view.py 抄）")

    def draw_initial(self) -> None:
        """还没点[开始]时画布上画什么。子类可覆写。"""
        self.canvas.delete("all")
        w, h = _canvas_size(self.canvas)
        self.canvas.create_text(w / 2, h / 2, fill=config.COLOR_TEXT,
                                text="输入数据后点【开始】")

    # ================= 以下全部自动，组员不用看 =================

    def _build_params(self) -> None:
        bar = ttk.LabelFrame(self, text="① 参数", padding=6)
        bar.pack(fill="x")
        ttk.Label(bar, text="数据：").pack(side="left")
        self.input_var = tk.StringVar(value=self.default_input())
        ttk.Entry(bar, textvariable=self.input_var, width=36).pack(side="left", padx=(0, 8))
        self._presets = self.presets()
        if len(self._presets) > 1:
            self.preset_var = tk.StringVar(value=self._presets[0][0])
            box = ttk.Combobox(bar, textvariable=self.preset_var, state="readonly",
                               values=[name for name, _ in self._presets], width=18)
            box.pack(side="left", padx=(0, 4))
        RoundedButton(bar, text="载入示例", command=self._load_example).pack(side="left", padx=3)
        RoundedButton(bar, text="开始", command=self._start_clicked, kind="primary").pack(side="left", padx=3)

    def _build_middle(self) -> None:
        mid = ttk.Frame(self)
        mid.pack(fill="both", expand=True, pady=6)
        # ② 画布区（左）
        self.canvas = tk.Canvas(mid, bg=config.COLOR_BG, highlightthickness=0)
        self.canvas.pack(side="left", fill="both", expand=True)
        # 右列：③解说 + C代码 + ④统计
        right = ttk.Frame(mid, width=330)
        right.pack(side="right", fill="y", padx=(8, 0))
        right.pack_propagate(False)

        box3 = ttk.LabelFrame(right, text="③ 步骤解说", padding=4)
        box3.pack(fill="x")
        self.explain_text = tk.Text(box3, height=5, wrap="word", state="disabled",
                                    font=("Microsoft YaHei", 10))
        self.explain_text.pack(fill="x")

        code = self.c_code()
        self.code_text = None
        if code:
            boxc = ttk.LabelFrame(right, text="C 代码（当前行高亮）", padding=4)
            boxc.pack(fill="both", expand=True, pady=6)
            self.code_text = tk.Text(boxc, wrap="none", state="normal",
                                     font=("Consolas", 10), height=14)
            self.code_text.insert("1.0", code)
            self.code_text.configure(state="disabled")
            self.code_text.tag_configure("hl", background=config.COLOR_CODE_HL)
            self.code_text.pack(fill="both", expand=True)

        box4 = ttk.LabelFrame(right, text="④ 统计", padding=4)
        box4.pack(fill="x", side="bottom")
        self.stats_frame = ttk.Frame(box4)
        self.stats_frame.pack(fill="x")
        self._stats_labels: dict[str, ttk.Label] = {}
        ttk.Label(self.stats_frame, text="尚未开始").pack(anchor="w")

    def _build_playbar(self) -> None:
        bar = ttk.LabelFrame(self, text="⑤ 播放", padding=6)
        bar.pack(fill="x")
        self.prev_btn = RoundedButton(bar, text="⏮ 上一步", command=self._prev)
        self.prev_btn.pack(side="left", padx=3)
        self.play_btn = RoundedButton(bar, text="▶ 播放", command=self._toggle, kind="primary")
        self.play_btn.pack(side="left", padx=3)
        self.next_btn = RoundedButton(bar, text="下一步 ⏭", command=self._next)
        self.next_btn.pack(side="left", padx=3)
        ttk.Label(bar, text="倍速：").pack(side="left", padx=(16, 0))
        self.scale_var = tk.DoubleVar(value=1.0)
        ttk.Scale(bar, from_=0.5, to=4.0, variable=self.scale_var, length=140,
                  command=self._on_scale).pack(side="left")
        self.speed_label = ttk.Label(bar, text="1.0x", width=5)
        self.speed_label.pack(side="left")
        self.progress_label = ttk.Label(bar, text="第 0 / 0 步")
        self.progress_label.pack(side="right")
        self.progress_bar = ttk.Progressbar(bar, maximum=100, length=150)
        self.progress_bar.pack(side="right", padx=(0, 8))

    # ---- 控件事件 ----
    def _load_example(self) -> None:
        if len(self._presets) > 1:
            name = self.preset_var.get()
            data = dict(self._presets).get(name, self._presets[0][1])
        else:
            data = self._presets[0][1]
        self.input_var.set(data)

    def _start_clicked(self) -> None:
        self.player.pause()
        self._last_step = None
        try:
            self.on_start()
        except Exception as exc:  # 组员页面出错时弹框而不是闪退，方便抓 AI 的错
            messagebox.showerror("页面出错了", f"{type(exc).__name__}: {exc}\n\n"
                                 "把这个弹窗截图发给 AI 或组长。")
        self._refresh_controls()

    def _toggle(self) -> None:
        self.player.toggle()
        self._refresh_controls()

    def _next(self) -> None:
        self.player.next_step()
        self._refresh_controls()

    def _prev(self) -> None:
        self.player.prev_step()
        self._refresh_controls()

    def _on_scale(self, _value: str) -> None:
        scale = round(self.scale_var.get() * 2) / 2  # 吸附到 0.5 的整数倍
        self.player.set_scale(scale)
        self.speed_label.configure(text=f"{scale:.1f}x")

    # ---- 每一步自动刷新：画布 + 解说 + 统计 + 代码高亮 + 进度 ----
    def _show_step(self, index: int, step: Step) -> None:
        self._last_step = step
        self.draw_step(step)
        self._set_text(self.explain_text, f"第 {index + 1} / {self.player.total} 步\n{step.text}")
        self._update_stats(step.metric)
        self._highlight_code(step.line)
        # 播放器播完会自动停，等它停完再刷按钮状态
        self.after_idle(self._refresh_controls)

    def _redraw(self) -> None:
        if self._last_step is not None:
            self.draw_step(self._last_step)
        else:
            self.draw_initial()

    def _refresh_controls(self) -> None:
        p = self.player
        self.play_btn.configure(text="⏸ 暂停" if p.is_playing else "▶ 播放")
        self.prev_btn.configure(state="normal" if p.index > 0 else "disabled")
        self.next_btn.configure(state="disabled" if p.at_end else "normal")
        shown = p.index + 1 if p.index >= 0 else 0
        self.progress_label.configure(text=f"第 {shown} / {p.total} 步")
        self.progress_bar.configure(value=(shown / p.total * 100) if p.total else 0)

    def _update_stats(self, metric: dict) -> None:
        for label in self._stats_labels.values():
            label.destroy()
        self._stats_labels.clear()
        if not metric:
            ttk.Label(self.stats_frame, text="（本页无计数）").pack(anchor="w")
            return
        for name, value in metric.items():
            label = ttk.Label(self.stats_frame, text=f"{name}：{value}",
                              font=("Microsoft YaHei", 10, "bold"))
            label.pack(anchor="w")
            self._stats_labels[name] = label

    def _highlight_code(self, line: int | None) -> None:
        if self.code_text is None:
            return
        self.code_text.tag_remove("hl", "1.0", "end")
        if line is None:
            return
        self.code_text.tag_add("hl", f"{line}.0", f"{line}.end")
        self.code_text.see(f"{line}.0")

    @staticmethod
    def _set_text(widget: tk.Text, content: str) -> None:
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", content)
        widget.configure(state="disabled")


# ======================= 四个画图工具函数 =======================
# 组员在 draw_step() 里直接调用，不用自己算坐标。
# highlights 一律传 {下标: 角色}，角色见 ROLE_COLORS（黄compare/红swap/绿sorted/紫pivot）。

def _canvas_size(canvas: tk.Canvas) -> tuple[int, int]:
    w, h = canvas.winfo_width(), canvas.winfo_height()
    return (w if w > 1 else 600, h if h > 1 else 400)


def draw_bars(canvas: tk.Canvas, values: list, highlights: dict | None = None) -> None:
    """柱状图：排序 7 页共用。每根柱子顶上标数值、脚下标下标。
    自动动效：与上一次绘制相比，若是同一组数换了位置（排序步骤），
    柱子沿弧线移动到新位置、颜色渐变过渡；组员调用方式不变。"""
    highlights = highlights or {}
    prev = getattr(canvas, "_bars_prev", None)
    old_anim = getattr(canvas, "_bars_anim", None)
    if old_anim is not None:
        old_anim.cancel()
        canvas._bars_anim = None
    canvas.delete("all")
    if not values:
        canvas._bars_prev = None
        return
    w, h = _canvas_size(canvas)
    n = len(values)
    pad, bottom, top = 20, 30, 30
    slot = (w - 2 * pad) / n
    bar_w = slot * 0.7
    lo = min(0, min(values))
    hi = max(values)
    span = max(hi - lo, 1)
    usable = h - bottom - top
    radius = min(6, bar_w / 2)

    def geom(i: int, v) -> tuple:
        x0 = pad + i * slot + (slot - bar_w) / 2
        x1 = x0 + bar_w
        y1 = h - bottom
        y0 = min(y1 - (v - lo) / span * usable, y1 - 2)   # 至少 2px，0 值也看得见
        return x0, y0, x1, y1

    # 脚下下标静止不动
    for i in range(n):
        canvas.create_text(pad + i * slot + slot / 2, h - bottom + 12,
                           text=str(i), fill="#888888")

    # 只有"同一组数换位置"才做移动动画（排序步骤）；换数据/首帧直接画
    animate = (prev is not None and len(prev[0]) == n
               and sorted(prev[0]) == sorted(values))
    plan = []          # (起点几何, 终点几何, 起色, 终色)
    if animate:
        old_vals, old_hl = prev
        used = set()
        for i, v in enumerate(values):
            cands = [j for j in range(n) if j not in used and old_vals[j] == v]
            src = min(cands, key=lambda j: abs(j - i))   # 同值柱子就近配对
            used.add(src)
            c0 = ROLE_COLORS.get(old_hl.get(src), config.COLOR_DEFAULT)
            c1 = ROLE_COLORS.get(highlights.get(i), config.COLOR_DEFAULT)
            plan.append((geom(src, v), geom(i, v), c0, c1))
        if all(abs(g0[0] - g1[0]) < 0.5 and c0 == c1 for g0, g1, c0, c1 in plan):
            animate = False   # 没动也没变色，白跑动画没意义

    polys, texts = [], []
    for i, v in enumerate(values):
        g0, g1, c0, c1 = plan[i] if animate else (geom(i, v), geom(i, v),
                                                 ROLE_COLORS.get(highlights.get(i), config.COLOR_DEFAULT),
                                                 ROLE_COLORS.get(highlights.get(i), config.COLOR_DEFAULT))
        x0, y0, x1, y1 = g0
        polys.append(canvas.create_polygon(_rr_points(x0, y0, x1, y1, radius),
                                           smooth=True, fill=c0, outline=""))
        texts.append(canvas.create_text((x0 + x1) / 2, y0 - 10, text=str(v),
                                        fill=config.COLOR_TEXT))

    if animate:
        def frame(t: float) -> None:
            for i, (g0, g1, c0, c1) in enumerate(plan):
                x0 = g0[0] + (g1[0] - g0[0]) * t
                x1 = g0[2] + (g1[2] - g0[2]) * t
                y0 = g0[1] + (g1[1] - g0[1]) * t
                y1 = g0[3] + (g1[3] - g0[3]) * t
                dx = abs(g1[0] - g0[0])
                lift = math.sin(math.pi * t) * min(46, dx * 0.45) if dx > 0.5 else 0
                canvas.coords(polys[i], *_rr_points(x0, y0 - lift, x1, y1 - lift, radius))
                canvas.coords(texts[i], (x0 + x1) / 2, y0 - lift - 10)
                if c0 != c1:
                    canvas.itemconfigure(polys[i], fill=lerp_color(c0, c1, t))

        def done() -> None:
            canvas._bars_anim = None

        canvas._bars_anim = Anim(canvas, 240, frame, done)
    canvas._bars_prev = (list(values), dict(highlights))


def draw_row(canvas: tk.Canvas, values: list, highlights: dict | None = None,
             markers: dict | None = None) -> None:
    """横排格子：查找 4 页共用。markers 传 {下标: "low/mid/high"} 标在格子下方。
    数据不变、只有高亮变化时，颜色自动渐变过渡。"""
    _cancel_fade(canvas, "_row_anim")
    canvas.delete("all")
    if not values:
        canvas._row_prev = None
        return
    highlights = highlights or {}
    markers = markers or {}
    w, h = _canvas_size(canvas)
    n = len(values)
    cell = min(64, (w - 40) / n)
    box_h = 44
    x_start = (w - n * cell) / 2
    y0 = (h - box_h) / 2 - 20
    prev = getattr(canvas, "_row_prev", None)
    fade = prev is not None and prev[0] == list(values) and prev[1] != highlights
    rects, pairs = [], []
    for i, v in enumerate(values):
        c1 = ROLE_COLORS.get(highlights.get(i), config.COLOR_BG)
        c0 = ROLE_COLORS.get(prev[1].get(i), config.COLOR_BG) if fade else c1
        x0 = x_start + i * cell
        rects.append(canvas.create_rectangle(x0, y0, x0 + cell, y0 + box_h,
                                             fill=c0, outline="#999999"))
        pairs.append((c0, c1))
        canvas.create_text(x0 + cell / 2, y0 + box_h / 2, text=str(v),
                           fill=config.COLOR_TEXT, font=("Microsoft YaHei", 11))
        canvas.create_text(x0 + cell / 2, y0 - 12, text=str(i), fill="#888888")
        if i in markers:
            canvas.create_text(x0 + cell / 2, y0 + box_h + 16, text=markers[i],
                               fill=config.COLOR_SWAP, font=("Microsoft YaHei", 10, "bold"))
    if fade:
        _fade_items(canvas, rects, pairs, "_row_anim")
    canvas._row_prev = (list(values), dict(highlights))


def draw_tree(canvas: tk.Canvas, values: list, highlights: dict | None = None) -> None:
    """二叉树（按数组层序）：堆排序页用。下标 i 的孩子是 2i+1 / 2i+2。
    自动动效：节点颜色渐变；节点交换时两个数字沿节点位置互换。"""
    old_anim = getattr(canvas, "_tree_anim", None)
    if old_anim is not None:
        old_anim.cancel()
        canvas._tree_anim = None
    canvas.delete("all")
    if not values:
        canvas._tree_prev = None
        return
    highlights = highlights or {}
    w, _h = _canvas_size(canvas)
    n = len(values)
    level_h = 72
    r = 18

    def pos(i: int) -> tuple[float, float]:
        depth = math.floor(math.log2(i + 1))
        k = i - (2 ** depth - 1)
        x = (k + 0.5) * w / (2 ** depth)
        y = 36 + depth * level_h
        return x, y

    prev = getattr(canvas, "_tree_prev", None)
    prev_ok = prev is not None and len(prev[0]) == n
    old_vals = list(prev[0]) if prev_ok else []
    old_hl = prev[1] if prev_ok else {}
    changed = [i for i in range(n) if prev_ok and old_vals[i] != values[i]]
    swap_pair = None
    if prev_ok and len(changed) == 2:
        a, b = changed
        if old_vals[a] == values[b] and old_vals[b] == values[a]:
            swap_pair = (a, b)
    animate = prev_ok and (bool(changed) or old_hl != highlights)
    if swap_pair is not None:
        animate = True

    # 先画线，再把圆和数字盖在上面
    for i in range(n):
        x, y = pos(i)
        for child in (2 * i + 1, 2 * i + 2):
            if child < n:
                cx, cy = pos(child)
                canvas.create_line(x, y, cx, cy, fill="#bbbbbb")

    circles = []
    for i, v in enumerate(values):
        x, y = pos(i)
        c1 = ROLE_COLORS.get(highlights.get(i), config.COLOR_DEFAULT)
        c0 = ROLE_COLORS.get(old_hl.get(i), config.COLOR_DEFAULT) if animate else c1
        circle = canvas.create_oval(x - r, y - r, x + r, y + r, fill=c0, outline="")
        circles.append((circle, c0, c1))
        canvas.create_text(x + r + 8, y - r, text=str(i), fill="#888888")
        if swap_pair is None or i not in swap_pair:
            canvas.create_text(x, y, text=str(v), fill="white",
                               font=("Microsoft YaHei", 10, "bold"))

    # 交换的两个节点先不写最终数字，改用临时数字从对方节点滑过来
    temp_labels = []
    if swap_pair is not None:
        a, b = swap_pair
        for dest, src in ((a, b), (b, a)):
            sx, sy = pos(src)
            tx, ty = pos(dest)
            item = canvas.create_text(sx, sy, text=str(values[dest]), fill="white",
                                      font=("Microsoft YaHei", 10, "bold"))
            temp_labels.append((item, sx, sy, tx, ty))

    if animate:
        duration = 280 if swap_pair is not None else 200

        def frame(t: float) -> None:
            for circle, c0, c1 in circles:
                if c0 != c1:
                    canvas.itemconfigure(circle, fill=lerp_color(c0, c1, t))
            for item, sx, sy, tx, ty in temp_labels:
                canvas.coords(item, sx + (tx - sx) * t, sy + (ty - sy) * t)

        def done() -> None:
            canvas._tree_anim = None
            for item, *_rest in temp_labels:
                canvas.delete(item)
            if swap_pair is not None:
                for i in swap_pair:
                    x, y = pos(i)
                    canvas.create_text(x, y, text=str(values[i]), fill="white",
                                       font=("Microsoft YaHei", 10, "bold"))

        canvas._tree_anim = Anim(canvas, duration, frame, done)
    canvas._tree_prev = (list(values), dict(highlights))


def draw_grid(canvas: tk.Canvas, rows: int, cols: int, values: list | None = None,
              highlights: dict | None = None) -> None:
    """网格涂色：埃氏筛法页用。values 按行优先填格子，highlights 按 行*cols+列 下标。
    数据不变、只有高亮变化时，颜色自动渐变过渡。"""
    _cancel_fade(canvas, "_grid_anim")
    canvas.delete("all")
    highlights = highlights or {}
    w, h = _canvas_size(canvas)
    cell = min((w - 20) / cols, (h - 20) / rows)
    x_start, y_start = (w - cols * cell) / 2, (h - rows * cell) / 2
    vals = list(values) if values is not None else None
    prev = getattr(canvas, "_grid_prev", None)
    fade = (prev is not None and prev[0] == (rows, cols, vals) and prev[1] != highlights)
    rects, pairs = [], []
    for idx in range(rows * cols):
        row, col = divmod(idx, cols)
        x0, y0 = x_start + col * cell, y_start + row * cell
        c1 = ROLE_COLORS.get(highlights.get(idx), config.COLOR_BG)
        c0 = ROLE_COLORS.get(prev[1].get(idx), config.COLOR_BG) if fade else c1
        rects.append(canvas.create_rectangle(x0, y0, x0 + cell, y0 + cell,
                                             fill=c0, outline="#cccccc"))
        pairs.append((c0, c1))
        if vals is not None and idx < len(vals):
            canvas.create_text(x0 + cell / 2, y0 + cell / 2, text=str(vals[idx]),
                               fill=config.COLOR_TEXT)
    if fade:
        _fade_items(canvas, rects, pairs, "_grid_anim")
    canvas._grid_prev = ((rows, cols, vals), dict(highlights))


def _cancel_fade(canvas: tk.Canvas, attr: str) -> None:
    anim = getattr(canvas, attr, None)
    if anim is not None:
        anim.cancel()
        setattr(canvas, attr, None)


def _fade_items(canvas: tk.Canvas, items: list, pairs: list, attr: str) -> None:
    """把一批图元的填充色从 c0 渐变到 c1（200ms）。"""
    changing = [(item, c0, c1) for item, (c0, c1) in zip(items, pairs) if c0 != c1]
    if not changing:
        return

    def frame(t: float) -> None:
        for item, c0, c1 in changing:
            canvas.itemconfigure(item, fill=lerp_color(c0, c1, t))

    setattr(canvas, attr, Anim(canvas, 200, frame, lambda: setattr(canvas, attr, None)))


# ======================= 单独调试入口 =======================
# 运行：python -m algo_app.views.base_view
# 打开的是空模板（画布区显示 TODO 提示），用来确认五区布局长什么样。
if __name__ == "__main__":
    root = tk.Tk()
    root.title("页面模板调试 - BaseView")
    root.geometry("1000x640")
    apply_style(root)
    BaseView(root).pack(fill="both", expand=True)
    root.mainloop()