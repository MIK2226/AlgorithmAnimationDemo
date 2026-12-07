# -*- coding: utf-8 -*-
"""冒泡排序【样板后端】—— 组长写，全组照这个抄结构。

约定：make_steps(arr) 返回 list[Step]，每一步带：
  解说 text / 数据快照 state / 高亮 highlights / 累计计数 metric / C 代码行号 line。
本文件不 import tkinter，只管算。

看点（答辩要讲的）：
  1. swapped 提前终止：某一趟一次交换都没有 → 已经有序，立刻收工。
     所以"已排序输入"只比 n-1 次，而不是 n(n-1)/2 次。
  2. 每步都标 C 代码行号，前端右侧逐行高亮。

手算基准（验收用，纸上可推）：
  5 2 9 1 7 3  → 比较 14 次（5+4+3+2，第 4 趟无交换提前停）、交换 8 次
  1 2 3 5 7 9  → 比较 5 次、交换 0 次（1 趟即停）
  9 7 5 3 2 1  → 比较 15 次、交换 15 次（最坏）
"""

from algo_app.core.steps import Step

# 右侧展示的 C 语言源码。Step.line 的行号从 1 开始数，与这里一一对应。
# 改这个字符串时必须同步核对下面所有 line= 的行号！
C_CODE = """\
void bubble_sort(int a[], int n) {
    for (int i = 0; i < n - 1; i++) {
        int swapped = 0;
        for (int j = 0; j < n - 1 - i; j++) {
            if (a[j] > a[j + 1]) {
                int t = a[j];
                a[j] = a[j + 1];
                a[j + 1] = t;
                swapped = 1;
            }
        }
        if (!swapped) break;
    }
}"""

# 行号常量：写步骤时用名字，别硬编码数字，改 C 代码时好核对
_L_FUNC, _L_OUTER, _L_FLAG, _L_INNER, _L_IF, _L_SWAP, _L_CHECK, _L_END = 1, 2, 3, 4, 5, 7, 12, 14


def make_steps(arr: list[int]) -> list[Step]:
    """把冒泡排序的每一步记录下来。返回的列表直接交给播放器。"""
    a = list(arr)                      # 拷贝，不动调用者的原列表
    n = len(a)
    steps: list[Step] = []
    comparisons = swaps = 0

    def snap() -> list[int]:
        return list(a)                 # 每步必须存快照，不能共享同一个列表

    def sorted_tail(from_idx: int) -> dict:
        """已确定就位的位置标绿"""
        return {i: "sorted" for i in range(from_idx, n)}

    if n == 0:
        return [Step("没有数据，无需排序。", state=[], metric={"比较": 0, "交换": 0})]

    steps.append(Step(
        f"初始数据共 {n} 个数。冒泡排序：从左到右比较相邻两个，大的往右换，"
        f"每趟把最大的\u201c冒\u201d到最右端。",
        state=snap(), metric={"比较": 0, "交换": 0}, line=_L_FUNC))

    for i in range(n - 1):
        swapped = False
        steps.append(Step(
            f"第 {i + 1} 趟开始：本趟比较到位置 {n - 2 - i} 为止"
            + (f"，右边 {i} 个已排好（绿色），不再参与。" if i else "。"),
            state=snap(), highlights=sorted_tail(n - i),
            metric={"比较": comparisons, "交换": swaps}, line=_L_FLAG))

        for j in range(n - 1 - i):
            comparisons += 1
            x, y = a[j], a[j + 1]
            hl = sorted_tail(n - i) | {j: "compare", j + 1: "compare"}
            if x > y:
                steps.append(Step(
                    f"比较 a[{j}]={x} 和 a[{j + 1}]={y}：{x} > {y}，需要交换。",
                    state=snap(), highlights=hl,
                    metric={"比较": comparisons, "交换": swaps}, line=_L_IF))
                a[j], a[j + 1] = y, x
                swaps += 1
                swapped = True
                steps.append(Step(
                    f"交换 {x} 和 {y}：大的 {x} 往右挪了一格。",
                    state=snap(),
                    highlights=sorted_tail(n - i) | {j: "swap", j + 1: "swap"},
                    metric={"比较": comparisons, "交换": swaps},
                    line=_L_SWAP, delay=850))
            else:
                steps.append(Step(
                    f"比较 a[{j}]={x} 和 a[{j + 1}]={y}：{x} ≤ {y}，顺序正确，不用换。",
                    state=snap(), highlights=hl,
                    metric={"比较": comparisons, "交换": swaps}, line=_L_IF))

        if not swapped:
            steps.append(Step(
                f"第 {i + 1} 趟一次交换都没有 → 整个序列已经有序，提前结束！"
                f"这就是 swapped 标志的作用：不必傻跑满 n-1 趟。",
                state=snap(), highlights={k: "sorted" for k in range(n)},
                metric={"比较": comparisons, "交换": swaps},
                line=_L_CHECK, delay=1200))
            break
        steps.append(Step(
            f"第 {i + 1} 趟结束：本趟最大值 {a[n - 1 - i]} 已冒到位置 {n - 1 - i}，就位（变绿）。",
            state=snap(), highlights=sorted_tail(n - 1 - i),
            metric={"比较": comparisons, "交换": swaps}, line=_L_CHECK))

    steps.append(Step(
        f"排序完成！共比较 {comparisons} 次、交换 {swaps} 次。",
        state=snap(), highlights={k: "sorted" for k in range(n)},
        metric={"比较": comparisons, "交换": swaps}, line=_L_END))
    return steps