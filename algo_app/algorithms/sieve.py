# -*- coding: utf-8 -*-
"""埃氏筛法求素数【组员 C 后端】—— 照 bubble.py 样板抄结构。

约定：make_steps(n) 返回 list[Step]，每一步带：
  解说 text / 数据快照 state / 高亮 highlights / 累计计数 metric / C 代码行号 line。
本文件不 import tkinter，只管算。

给前端（组员 D）的状态格式：
  state 是字典 {"n": n, "prime": [bool]}，prime[k] = True 表示 k 是素数
  （prime[0]、prime[1] 恒为 False；1 不是素数）。highlights 的 key 直接是
  数字本身 k（和 prime 的下标一致）。画网格时铺 prime[2..n] 即可，
  配合 draw_grid 使用。

看点（答辩要讲的）：
  1. 内层从 p² 开始划：比 p² 小的 p 倍数（2p、3p……）早已被更小的素数
     划掉过（如 p=3 时 6、12、18 已被 2 划掉），从 p² 开始不重不漏。
  2. 外层只筛到 √n：p > √n 时 p² > n，内层必然空转，所以不用再筛。
  3. 划掉计数只计"第一次被划"：已被更小素数划掉的格子不重复计、
     也不重复演示（12 在 p=2 时划掉后，p=3 不再演一遍）。
  4. 1 不是素数，从 2 开始。

手算基准（验收用，纸上可推）：
  n=10 → 素数 4 个（2 3 5 7），划掉 5 个（p=2 划 4,6,8,10；p=3 划 9）
  n=30 → 素数 10 个，划掉 19 个（p=2 划 14 个；p=3 新划 9,15,21,27；p=5 新划 25）
  n=2  → 素数 1 个（2），划掉 0 个（2² > 2，内层没得划）
"""

from math import isqrt

from algo_app.core.steps import Step

# 右侧展示的 C 语言源码。Step.line 的行号从 1 开始数，与这里一一对应。
# 改这个字符串时必须同步核对下面所有 line= 的行号！
C_CODE = """\
void sieve(int n, int prime[]) {
    for (int i = 2; i <= n; i++) {
        prime[i] = 1;
    }
    for (int p = 2; p * p <= n; p++) {
        if (prime[p]) {
            for (int k = p * p; k <= n; k += p) {
                prime[k] = 0;
            }
        }
    }
}"""

# 行号常量：写步骤时用名字，别硬编码数字，改 C 代码时好核对
_L_FUNC, _L_INIT = 1, 3
_L_OUTER, _L_IF = 5, 6
_L_INNER, _L_MARK = 7, 8
_L_END = 12


def make_steps(n: int) -> list[Step]:
    """把埃氏筛法的每一步记录下来。返回的列表直接交给播放器。"""
    steps: list[Step] = []

    if n < 2:
        return [Step(
            f"n = {n}：小于 2 的范围里没有素数（1 不是素数，2 才是最小的素数）。",
            state={"n": n, "prime": []}, metric={"划掉": 0, "素数": 0})]

    prime = [False, False] + [True] * (n - 1)   # prime[k]：k 是不是素数；0、1 直接标 False
    marked = 0                                  # 累计划掉的合数个数（只计第一次被划）
    primes_left = n - 1                         # 当前还没被划掉的候选数个数

    def snap() -> dict:
        return {"n": n, "prime": list(prime)}   # 快照必须拷贝，不能共享同一个列表

    steps.append(Step(
        f"埃氏筛法：筛出 2 ~ {n} 里的全部素数。先假设它们全都是素数（绿），"
        f"然后从 2 开始，每遇到一个素数就把它所有的倍数划掉。",
        state=snap(), highlights={k: "sorted" for k in range(2, n + 1)},
        metric={"划掉": 0, "素数": primes_left}, line=_L_INIT))

    for p in range(2, isqrt(n) + 1):
        if prime[p]:
            steps.append(Step(
                f"{p} 是素数，保留（绿）。划掉它的倍数：从 {p * p} 开始"
                f"（比 {p * p} 小的倍数已被更小的素数划掉，不用重划）。",
                state=snap(), highlights={p: "pivot"},
                metric={"划掉": marked, "素数": primes_left}, line=_L_IF))
            for k in range(p * p, n + 1, p):
                if not prime[k]:
                    continue                  # 已被更小的素数划掉过：不重复计、不重复演示
                prime[k] = False
                marked += 1
                primes_left -= 1
                steps.append(Step(
                    f"{k} = {p} × {k // p}，是 {p} 的倍数，划掉（红）。",
                    state=snap(), highlights={k: "swap", p: "pivot"},
                    metric={"划掉": marked, "素数": primes_left},
                    line=_L_MARK, delay=350))
        else:
            steps.append(Step(
                f"{p} 已被划掉（合数），它的倍数肯定早被划过了，直接跳过。",
                state=snap(), highlights={p: "swap"},
                metric={"划掉": marked, "素数": primes_left}, line=_L_IF))

    primes = [k for k in range(2, n + 1) if prime[k]]
    steps.append(Step(
        f"筛完！2 ~ {n} 里的素数共 {len(primes)} 个：{', '.join(map(str, primes))}。"
        f"共划掉 {marked} 个合数。",
        state=snap(), highlights={k: "sorted" for k in primes},
        metric={"划掉": marked, "素数": primes_left}, line=_L_END))
    return steps
