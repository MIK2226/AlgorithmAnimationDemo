# -*- coding: utf-8 -*-
"""选择排序【组员 C 后端】—— 照 bubble.py 样板抄结构。

约定：make_steps(arr) 返回 list[Step]，每一步带：
  解说 text / 数据快照 state / 高亮 highlights / 累计计数 metric / C 代码行号 line。
本文件不 import tkinter，只管算。

看点（答辩要讲的）：
  1. 每轮只交换一次：先全场找"最小记录"（紫色 pivot），找完才换到最前（红色 swap）。
     交换次数最多 n-1，比冒泡省得多。
  2. 比较次数恒为 n(n-1)/2，与输入无关：即使输入已排好序也不会少比一次
     （对比冒泡的 swapped 提前终止——选择排序没有"提前收工"这一说）。
  3. 最小记录用紫色标记，观众能看见"当前最小"怎么一步步变小。

手算基准（验收用，纸上可推）：
  5 2 9 1 7 3  → 比较 15 次（5+4+3+2+1）、交换 2 次
  1 2 3 5 7 9  → 比较 15 次、交换 0 次（每轮最小都在原位，不用换）
  9 7 5 3 2 1  → 比较 15 次、交换 3 次（3 对两两互换）
"""

from algo_app.core.steps import Step

# 右侧展示的 C 语言源码。Step.line 的行号从 1 开始数，与这里一一对应。
# 改这个字符串时必须同步核对下面所有 line= 的行号！
C_CODE = """\
void selection_sort(int a[], int n) {
    for (int i = 0; i < n - 1; i++) {
        int min = i;
        for (int j = i + 1; j < n; j++) {
            if (a[j] < a[min]) {
                min = j;
            }
        }
        if (min != i) {
            int t = a[i];
            a[i] = a[min];
            a[min] = t;
        }
    }
}"""

# 行号常量：写步骤时用名字，别硬编码数字，改 C 代码时好核对
_L_FUNC, _L_OUTER, _L_MIN_INIT = 1, 2, 3
_L_INNER, _L_IF, _L_MIN_UP = 4, 5, 6
_L_SWAP_IF, _L_SWAP, _L_END = 9, 12, 15


def make_steps(arr: list[int]) -> list[Step]:
    """把选择排序的每一步记录下来。返回的列表直接交给播放器。"""
    a = list(arr)                      # 拷贝，不动调用者的原列表
    n = len(a)
    steps: list[Step] = []
    comparisons = swaps = 0

    def snap() -> list[int]:
        return list(a)                 # 每步必须存快照，不能共享同一个列表

    def sorted_head(up_to: int) -> dict:
        """位置 0 ~ up_to 已就位，标绿"""
        return {k: "sorted" for k in range(up_to + 1)}

    if n == 0:
        return [Step("没有数据，无需排序。", state=[], metric={"比较": 0, "交换": 0})]

    steps.append(Step(
        f"初始数据共 {n} 个数。选择排序：每一轮从还没排好的部分里挑出最小的，"
        f"换到最前面——一整轮最多只交换一次。",
        state=snap(), metric={"比较": 0, "交换": 0}, line=_L_FUNC))

    for i in range(n - 1):
        min_idx = i
        steps.append(Step(
            f"第 {i + 1} 轮：在位置 {i} ~ {n - 1} 里找最小。"
            f"先假设 a[{i}]={a[i]} 是当前最小（紫色）"
            + (f"；左边位置 0 ~ {i - 1} 已排好（绿色），不再参与。" if i else "。"),
            state=snap(),
            highlights=sorted_head(i - 1) | {i: "pivot"},
            metric={"比较": comparisons, "交换": swaps}, line=_L_MIN_INIT))

        for j in range(i + 1, n):
            comparisons += 1
            hl = sorted_head(i - 1) | {min_idx: "pivot", j: "compare"}
            if a[j] < a[min_idx]:
                steps.append(Step(
                    f"比较 a[{j}]={a[j]} 和当前最小 a[{min_idx}]={a[min_idx]}："
                    f"{a[j]} < {a[min_idx]}，最小记录要更新！",
                    state=snap(), highlights=hl,
                    metric={"比较": comparisons, "交换": swaps}, line=_L_IF))
                min_idx = j
                steps.append(Step(
                    f"最小记录更新：当前最小变成 a[{min_idx}]={a[min_idx]}"
                    f"（紫色标记从刚才的位置移到了 {min_idx}）。",
                    state=snap(),
                    highlights=sorted_head(i - 1) | {min_idx: "pivot"},
                    metric={"比较": comparisons, "交换": swaps}, line=_L_MIN_UP))
            else:
                steps.append(Step(
                    f"比较 a[{j}]={a[j]} 和当前最小 a[{min_idx}]={a[min_idx]}："
                    f"{a[j]} ≥ {a[min_idx]}，最小记录不变。",
                    state=snap(), highlights=hl,
                    metric={"比较": comparisons, "交换": swaps}, line=_L_IF))

        if min_idx != i:
            steps.append(Step(
                f"本轮找完：a[{min_idx}]={a[min_idx]} 是最小的。"
                f"把它和位置 {i} 的 {a[i]} 交换——一整轮只换这一次。",
                state=snap(),
                highlights=sorted_head(i - 1) | {i: "swap", min_idx: "swap"},
                metric={"比较": comparisons, "交换": swaps}, line=_L_SWAP_IF))
            a[i], a[min_idx] = a[min_idx], a[i]
            swaps += 1
            steps.append(Step(
                f"交换完成：{a[i]} 到了位置 {i}，该位置就位（绿）。",
                state=snap(), highlights=sorted_head(i),
                metric={"比较": comparisons, "交换": swaps},
                line=_L_SWAP, delay=850))
        else:
            steps.append(Step(
                f"本轮找完：a[{i}]={a[i]} 本来就在最小位置，"
                f"不用交换，位置 {i} 就位（绿）。",
                state=snap(), highlights=sorted_head(i),
                metric={"比较": comparisons, "交换": swaps}, line=_L_SWAP_IF))

    steps.append(Step(
        f"排序完成！共比较 {comparisons} 次、交换 {swaps} 次。"
        f"比较次数恒为 n(n-1)/2 = {n * (n - 1) // 2} 次，与输入无关；"
        f"交换最多只有 {n - 1} 次。",
        state=snap(), highlights={k: "sorted" for k in range(n)},
        metric={"比较": comparisons, "交换": swaps}, line=_L_END))
    return steps
