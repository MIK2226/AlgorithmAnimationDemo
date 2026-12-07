# 补间动画小引擎（组长维护）：用 after 每 16ms 刷一帧，把 0→1 的进度交给回调。
# 只依赖标准库。画图函数用它做位置移动和颜色渐变。

import time


def hex_to_rgb(color: str) -> tuple[int, int, int]:
    c = color.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def rgb_to_hex(rgb) -> str:
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(round(v)))) for v in rgb)


def lerp_color(c1: str, c2: str, t: float) -> str:
    """两个颜色之间按 t(0~1) 插值，用于颜色过渡。"""
    a, b = hex_to_rgb(c1), hex_to_rgb(c2)
    return rgb_to_hex(tuple(x + (y - x) * t for x, y in zip(a, b)))


def ease_in_out(t: float) -> float:
    """缓动曲线：起步和收尾慢、中间快，动作显得自然。"""
    return 3 * t * t - 2 * t * t * t


class Anim:
    """一次补间：duration_ms 毫秒内反复调 on_frame(进度t)。
    新步骤到来时调 cancel() 撤销，防止旧动画和新动画打架。"""

    def __init__(self, widget, duration_ms: int, on_frame, on_done=None):
        self._widget = widget
        self._duration = max(1, duration_ms)
        self._on_frame = on_frame
        self._on_done = on_done
        self._after_id = None
        self._cancelled = False
        self._t0 = time.perf_counter()
        self._tick()

    def _tick(self) -> None:
        if self._cancelled:
            return
        t = (time.perf_counter() - self._t0) * 1000 / self._duration
        if t >= 1.0:
            self._after_id = None
            self._on_frame(1.0)          # 保证精确落在终态
            if self._on_done:
                self._on_done()
            return
        self._on_frame(ease_in_out(t))
        self._after_id = self._widget.after(16, self._tick)

    def cancel(self) -> None:
        self._cancelled = True
        if self._after_id is not None:
            self._widget.after_cancel(self._after_id)
            self._after_id = None