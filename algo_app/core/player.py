# 播放器：全组 13 个页面共用，组员不用改也不用懂原理。
# 原理一句话：用 tkinter 的 after() 定时叫号 —— 每隔一段时间走一步，
# 走一步就回调一次 on_step(下标, 步骤)，页面负责把这一步画出来。
# 支持：播放 / 暂停 / 单步 / 回退 / 倍速 / 每步自带节奏（Step.delay）。

from algo_app import config
from algo_app.core.steps import Step


class StepPlayer:
    """把一串 Step 按节奏走完的控制器。

    用法（页面里）：
        player = StepPlayer(self, on_step=self.show_step)
        player.set_steps(steps)   # 装入后端算好的步骤，指针回到开头
        player.play()             # 播放；再按可 toggle() 暂停
        player.next_step()        # 单步前进
        player.prev_step()        # 回退一步
        player.set_scale(2.0)     # 2 倍速
    """

    def __init__(self, widget, on_step, speed_ms: int | None = None):
        # widget 是任意 tkinter 控件，只借它的 after/after_cancel 做定时
        self._widget = widget
        self._on_step = on_step
        self._speed_ms = speed_ms if speed_ms is not None else config.SPEED_MS
        self._scale = 1.0
        self._steps: list[Step] = []
        self._index = -1          # 当前停在第几步；-1 表示还没开始
        self._playing = False
        self._after_id = None

    # ---- 状态查询（页面刷新按钮、进度文字用）----
    @property
    def index(self) -> int:
        return self._index

    @property
    def total(self) -> int:
        return len(self._steps)

    @property
    def is_playing(self) -> bool:
        return self._playing

    @property
    def at_end(self) -> bool:
        return self._index >= len(self._steps) - 1

    # ---- 装步骤 ----
    def set_steps(self, steps: list[Step]) -> None:
        """换一批新步骤：先停播，指针回到开头（画面由页面自己画初始状态）。"""
        self.pause()
        self._steps = list(steps)
        self._index = -1

    # ---- 单步 / 回退 ----
    def next_step(self) -> bool:
        """前进一步并回调画面。走到头返回 False。"""
        if self._index >= len(self._steps) - 1:
            return False
        self._index += 1
        self._on_step(self._index, self._steps[self._index])
        return True

    def prev_step(self) -> bool:
        """回退一步并重画那一步。已在第一步则不动，返回 False。"""
        if self._index <= 0:
            return False
        self._index -= 1
        self._on_step(self._index, self._steps[self._index])
        return True

    # ---- 播放 / 暂停 ----
    def play(self) -> None:
        if self._playing or not self._steps:
            return
        if self.at_end:
            # 已经播完再按播放 = 从头再来
            self._index = -1
        self._playing = True
        self._schedule()

    def pause(self) -> None:
        self._playing = False
        if self._after_id is not None:
            self._widget.after_cancel(self._after_id)
            self._after_id = None

    def toggle(self) -> None:
        if self._playing:
            self.pause()
        else:
            self.play()

    # ---- 倍速 ----
    def set_scale(self, scale: float) -> None:
        """倍速：2.0 = 快一倍（间隔减半）。最小间隔兜底 20ms，防止闪瞎。"""
        self._scale = max(0.1, float(scale))
        # 播放中改速：把已排队的旧定时撤掉，按新速度重排，立刻生效
        if self._playing and self._after_id is not None:
            self._widget.after_cancel(self._after_id)
            self._schedule()

    # ---- 内部：after 定时循环 ----
    def _current_delay(self) -> int:
        step = self._steps[self._index] if 0 <= self._index < len(self._steps) else None
        base = step.delay if step is not None and step.delay else self._speed_ms
        return max(20, int(base / self._scale))

    def _schedule(self) -> None:
        self._after_id = self._widget.after(self._current_delay(), self._tick)

    def _tick(self) -> None:
        self._after_id = None
        if not self._playing:
            return
        if self.next_step() and not self.at_end:
            self._schedule()
        else:
            self._playing = False   # 最后一步显示完立刻停，不多排空定时器