# -*- coding: utf-8 -*-
"""快速排序【组长后端】—— 给出数字，返回每一步的 Step 列表。

约定：make_steps(arr) -> list[Step]；不修改调用者传入的列表。
本文件只负责"算"，不 import tkinter，任何界面相关的事情都在 views/ 里做。

实现选择（刻意保留的"反例"）：
- 每个区间固定取最右端元素 a[high] 作基准，采用 Lomuto 分区。
- 因此对已经有序的数组，基准每次都是最大值，一侧为空、另一侧只减少 1 个元素，
  比较次数退化为 n(n-1)/2，正好给页面上的"已排序退化 O(n^2)"反例使用。
- 换用随机基准或三数取中会破坏这个反例，所以这里不采用。

看点与约定（前端同学照着画）：
- 每个需要分区的区间都有一步说明区间 [low, high] 和递归深度；递归调用也有单独步骤，
  步骤文字里带区间，便于页面显示"递归区间"。
- 高亮角色：
    pivot(紫)：当前基准（开始时在区间末尾，归位后在下标 target）；
    compare(黄)：当前 j 与基准比较的元素；
    swap(红)：实际发生交换的位置；
    sorted(绿)：已经归位的下标（基准归位或单元素区间），不会再被后续递归碰到）。
- 计数：
    "比较" = 循环中 a[j] 与基准的比较次数；
    "交换" = 真正交换两个不同位置元素的次数（与自身交换不计数）。

验收基准：
    5 2 9 1 7 3  → 比较 9、交换 4
    1 2 3 5 7 9  → 比较 15、交换 0（已排序，退化为最坏情况）
    9 7 5 3 2 1  → 比较 15、交换 3
"""

from algo_app.core.steps import Step

# 右侧展示的 C 语言源码。Step.line 的行号从 1 开始数，必须与这里对齐。
C_CODE = """\
void quick_sort(int a[], int low, int high) {
    if (low >= high) return;
    int pivot = a[high];
    int i = low - 1;
    for (int j = low; j < high; j++) {
        if (a[j] < pivot) {
            i++;
            int t = a[i]; a[i] = a[j]; a[j] = t;
        }
    }
    int t = a[i + 1]; a[i + 1] = a[high]; a[high] = t;
    int p = i + 1;
    quick_sort(a, low, p - 1);
    quick_sort(a, p + 1, high);
}"""

# C 代码行号常量：写步骤时用名字，不硬编码数字，改 C 代码时好同步核对。
_L_FUNC = 1           # void quick_sort(...)
_L_BASE = 2           # if (low >= high) return;
_L_PIVOT = 3          # int pivot = a[high];
_L_CMP = 6            # if (a[j] < pivot)
_L_SWAP = 8           # int t = a[i]; a[i] = a[j]; a[j] = t;
_L_PLACE = 11         # int t = a[i + 1]; a[i + 1] = a[high]; ...
_L_REC_LEFT = 13      # quick_sort(a, low, p - 1);
_L_REC_RIGHT = 14     # quick_sort(a, p + 1, high);
_L_END = 15           # quick_sort() 的右花括号


def make_steps(arr: list[int]) -> list[Step]:
    """把快速排序的每一步记录下来，返回可直接交给播放器的 Step 列表。"""
    a = list(arr)                    # 先拷贝，绝不能改动调用者的原列表
    n = len(a)
    comparisons = 0                  # 累计比较次数
    swaps = 0                        # 累计实际交换次数
    done: set[int] = set()           # 已经归位的下标（高亮成绿色）
    steps: list[Step] = []

    def snap() -> list[int]:
        """每一步都必须存独立的列表快照，不能共享同一个 a。"""
        return list(a)

    def metric() -> dict[str, int]:
        return {"比较": comparisons, "交换": swaps}

    def hl(extra: dict | None = None) -> dict:
        """绿色=已经归位；extra 用来叠加本步的比较/交换/基准标记。"""
        highlights = {i: "sorted" for i in done}
        if extra:
            highlights.update(extra)
        return highlights

    if n == 0:
        return [Step("没有数据，无需排序。", state=[],
                     metric={"比较": 0, "交换": 0})]

    steps.append(Step(
        f"初始数据共 {n} 个数。快速排序：选一个基准，把比它小的放到左边、"
        f"比它大的放到右边，再递归处理左右两段。",
        state=snap(), highlights=hl(), metric=metric(), line=_L_FUNC))

    def rec(lo: int, hi: int, depth: int) -> None:
        """递归处理区间 [lo, hi]；基准固定取 a[hi]。"""
        nonlocal comparisons, swaps
        if lo > hi:
            return                             # 空区间，不用处理
        if lo == hi:
            done.add(lo)
            steps.append(Step(
                f"区间 [{lo}, {lo}] 只有一个元素（递归深度 {depth}），天然有序。",
                state=snap(), highlights=hl(), metric=metric(), line=_L_BASE))
            return

        pivot = a[hi]
        steps.append(Step(
            f"处理区间 [{lo}, {hi}]（递归深度 {depth}）："
            f"取末尾元素 a[{hi}]={pivot} 作为基准。",
            state=snap(), highlights=hl({hi: "pivot"}),
            metric=metric(), line=_L_PIVOT))

        i = lo - 1                              # i 指向"小于基准区"的最后一个位置
        for j in range(lo, hi):
            comparisons += 1
            if a[j] < pivot:
                new_i = i + 1
                if new_i != j:
                    text = (f"比较 a[{j}]={a[j]} 与基准 {pivot}：{a[j]} < {pivot}，"
                            f"i 前进到 {new_i}，需要交换 a[{new_i}] 与 a[{j}]。")
                else:
                    text = (f"比较 a[{j}]={a[j]} 与基准 {pivot}：{a[j]} < {pivot}，"
                            f"i 前进到 {new_i}=j，已经在左区正确位置，无需交换。")
                steps.append(Step(
                    text, state=snap(),
                    highlights=hl({j: "compare", hi: "pivot"}),
                    metric=metric(), line=_L_CMP))
                i = new_i
                if i != j:
                    old_i, old_j = a[i], a[j]
                    a[i], a[j] = old_j, old_i
                    swaps += 1
                    steps.append(Step(
                        f"交换 a[{i}]={old_i} 与 a[{j}]={old_j}："
                        f"把比基准小的元素移到左区。",
                        state=snap(),
                        highlights=hl({i: "swap", j: "swap", hi: "pivot"}),
                        metric=metric(), line=_L_SWAP))
            else:
                steps.append(Step(
                    f"比较 a[{j}]={a[j]} 与基准 {pivot}："
                    f"{a[j]} ≥ {pivot}，不交换，留在右区。",
                    state=snap(),
                    highlights=hl({j: "compare", hi: "pivot"}),
                    metric=metric(), line=_L_CMP))

        target = i + 1                          # 基准最终要放到的位置
        if target != hi:
            displaced = a[target]
            a[target], a[hi] = a[hi], a[target]
            swaps += 1
            steps.append(Step(
                f"扫描结束，把基准 {pivot} 与 a[{hi}]={displaced} 交换："
                f"基准到达位置 {target}，左边都小于它，右边都不小于它。",
                state=snap(),
                highlights=hl({target: "pivot", hi: "swap"}),
                metric=metric(), line=_L_PLACE))
        else:
            steps.append(Step(
                f"扫描结束，基准 {pivot} 已经在位置 {hi}，无需交换："
                f"左边都小于它，右边没有元素。",
                state=snap(),
                highlights=hl({target: "pivot"}),
                metric=metric(), line=_L_PLACE))

        # 基准已经处在最终位置，后续递归不再碰它，因此可以标绿。
        done.add(target)

        # 递归区间必须避开已经归位的基准：左 [lo, target-1]、右 [target+1, hi]。
        if lo <= target - 1:
            steps.append(Step(
                f"基准归位到位置 {target}（已变绿），接下来递归处理左区间 "
                f"[{lo}, {target - 1}]（递归深度 {depth + 1}）。",
                state=snap(), highlights=hl(), metric=metric(),
                line=_L_REC_LEFT))
            rec(lo, target - 1, depth + 1)
        if target + 1 <= hi:
            steps.append(Step(
                f"递归处理右区间 [{target + 1}, {hi}]（递归深度 {depth + 1}）。",
                state=snap(), highlights=hl(), metric=metric(),
                line=_L_REC_RIGHT))
            rec(target + 1, hi, depth + 1)

    rec(0, n - 1, 1)

    steps.append(Step(
        f"排序完成！共比较 {comparisons} 次、交换 {swaps} 次。",
        state=snap(), highlights={i: "sorted" for i in range(n)},
        metric=metric(), line=_L_END))
    return steps
