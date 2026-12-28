# -*- coding: utf-8 -*-
"""归并排序【组长后端】—— 给出数字，返回每一步的 Step 列表。

约定：make_steps(arr) -> list[Step]；不修改调用者传入的列表。
本文件只负责"算"，不 import tkinter，任何界面相关的事情都在 views/ 里做。

看点与约定（前端同学照着画）：
- 拆分：每个长度大于 1 的区间都会记录一步拆分，说明中点 mid 和左右两段。
- 合并：先比较左右两段当前元素，小的先进临时数组；一侧用完后另一侧直接复制，
  最后把合并好的临时数组整段写回原数组（整段写回只占一步，画面会整体弧线移动）。
- 高亮角色：
    compare(黄)：正在比较的左段元素和右段元素；
    swap(红)：整段写回时被写回的区间（柱子沿弧线移动到合并后的位置）；
    sorted(绿)：已经合并完成的有序段；
    pivot(紫)：归并排序不用。
- 计数：
    "比较" = 左右两段当前元素的比较次数；
    "回写" = 从临时数组写回原数组的赋值次数（每个元素算一次，整段一起回写）。
  这样计数恰好对应画面上每一次黄色比较和每一次整段红色回写。

验收基准（纸笔可从拆分树逐层推出）：
    5 2 9 1 7 3  → 比较 11、回写 16
    1 2 3 5 7 9  → 比较 9、回写 16
    9 7 5 3 2 1  → 比较 7、回写 16
"""

from algo_app.core.steps import Step

# 右侧展示的 C 语言源码。Step.line 的行号从 1 开始数，必须与这里对齐。
C_CODE = """\
void merge(int a[], int tmp[], int low, int mid, int high) {
    int i = low, j = mid + 1, k = low;
    while (i <= mid && j <= high) {
        if (a[i] <= a[j]) tmp[k++] = a[i++];
        else              tmp[k++] = a[j++];
    }
    while (i <= mid) tmp[k++] = a[i++];
    while (j <= high) tmp[k++] = a[j++];
    for (k = low; k <= high; k++) a[k] = tmp[k];
}

void merge_sort(int a[], int tmp[], int low, int high) {
    if (low >= high) return;
    int mid = (low + high) / 2;
    merge_sort(a, tmp, low, mid);
    merge_sort(a, tmp, mid + 1, high);
    merge(a, tmp, low, mid, high);
}"""

# C 代码行号常量：写步骤时用名字，不硬编码数字，改 C 代码时好同步核对。
_L_MERGE_CMP = 4      # if (a[i] <= a[j])
_L_LEFT_COPY = 7      # while (i <= mid) ...
_L_RIGHT_COPY = 8     # while (j <= high) ...
_L_WRITEBACK = 9      # for (k = low; ...) a[k] = tmp[k]
_L_MERGE_DONE = 10    # merge() 的右花括号
_L_FUNC = 12          # void merge_sort(...)
_L_SPLIT = 14         # int mid = (low + high) / 2
_L_MERGE_CALL = 17    # merge(a, tmp, low, mid, high)
_L_END = 18           # merge_sort() 的右花括号


def make_steps(arr: list[int]) -> list[Step]:
    """把归并排序的每一步记录下来，返回可直接交给播放器的 Step 列表。"""
    a = list(arr)                    # 先拷贝，绝不能改动调用者的原列表
    n = len(a)
    comparisons = 0                  # 累计比较次数
    writebacks = 0                   # 累计回写次数
    ready: set[int] = set()          # 已经有序的段（高亮成绿色）的下标集合
    steps: list[Step] = []

    def snap() -> list[int]:
        """每一步都必须存独立的列表快照，不能共享同一个 a。"""
        return list(a)

    def metric() -> dict[str, int]:
        return {"比较": comparisons, "回写": writebacks}

    def hl(extra: dict | None = None) -> dict:
        """绿色=当前已经有序的段；extra 用来叠加本步的比较/交换标记。"""
        highlights = {i: "sorted" for i in ready}
        if extra:
            highlights.update(extra)
        return highlights

    if n == 0:
        return [Step("没有数据，无需排序。", state=[],
                     metric={"比较": 0, "回写": 0})]

    steps.append(Step(
        f"初始数据共 {n} 个数。归并排序：先拆成左右两半分别排好，"
        f"再把两个有序段合并成一个有序段。",
        state=snap(), highlights=hl(), metric=metric(), line=_L_FUNC))

    def merge(lo: int, mid: int, hi: int) -> None:
        """合并 a[lo..mid] 与 a[mid+1..hi] 两个已经有序的段。"""
        nonlocal comparisons, writebacks
        # 进入合并时，左右两段必然已经有序：单元素天然有序，更大的段由递归合并得到。
        ready.update(range(lo, hi + 1))
        steps.append(Step(
            f"开始合并有序段 [{lo}, {mid}] 和 [{mid + 1}, {hi}]："
            f"绿色表示已经有序的段。",
            state=snap(), highlights=hl(), metric=metric(),
            line=_L_MERGE_CALL))

        i, j = lo, mid + 1
        merged: list[int] = []

        while i <= mid and j <= hi:
            left_index, right_index = i, j          # 先记下本步正在比较的两个位置
            comparisons += 1
            if a[left_index] <= a[right_index]:
                take = a[left_index]
                text = (f"比较左段 a[{left_index}]={a[left_index]} 与右段 "
                        f"a[{right_index}]={a[right_index]}："
                        f"{a[left_index]} ≤ {a[right_index]}，先取左段元素（保持稳定）。")
                i += 1
            else:
                take = a[right_index]
                text = (f"比较左段 a[{left_index}]={a[left_index]} 与右段 "
                        f"a[{right_index}]={a[right_index]}："
                        f"{a[left_index]} > {a[right_index]}，先取右段元素。")
                j += 1
            merged.append(take)
            steps.append(Step(
                text, state=snap(),
                highlights=hl({left_index: "compare", right_index: "compare"}),
                metric=metric(), line=_L_MERGE_CMP))

        # 一侧用完以后，另一侧剩下的元素不再需要比较，直接按原顺序复制。
        if i <= mid:
            rest = a[i:mid + 1]
            steps.append(Step(
                f"右段已取完，左段剩余 {'、'.join(str(x) for x in rest)} "
                f"直接复制到临时数组，不再比较。",
                state=snap(), highlights=hl(), metric=metric(),
                line=_L_LEFT_COPY))
            merged.extend(rest)
        elif j <= hi:
            rest = a[j:hi + 1]
            steps.append(Step(
                f"左段已取完，右段剩余 {'、'.join(str(x) for x in rest)} "
                f"直接复制到临时数组，不再比较。",
                state=snap(), highlights=hl(), metric=metric(),
                line=_L_RIGHT_COPY))
            merged.extend(rest)

        # 回写：把合并好的临时数组一次性写回原数组整段。
        # 前一步 state 是两段原始数据（一个排列），这一步是合并结果（也是排列），
        # 前端 draw_bars 就能用弧线把整段柱子整体移动到正确位置。
        writebacks += len(merged)
        for offset, value in enumerate(merged):
            a[lo + offset] = value
        steps.append(Step(
            f"回写：把临时数组 {'、'.join(str(x) for x in merged)} "
            f"整段写回区间 [{lo}, {hi}]，共 {len(merged)} 个元素。",
            state=snap(),
            highlights=hl({k: "swap" for k in range(lo, hi + 1)}),
            metric=metric(), line=_L_WRITEBACK))

        steps.append(Step(
            f"区间 [{lo}, {hi}] 合并完成，这一段已经有序（绿色）。",
            state=snap(), highlights=hl(), metric=metric(),
            line=_L_MERGE_DONE))

    def sort(lo: int, hi: int) -> None:
        """递归拆分并排序区间 [lo, hi]。"""
        if lo >= hi:
            return                             # 单元素或空区间天然有序
        mid = (lo + hi) // 2
        steps.append(Step(
            f"拆分区间 [{lo}, {hi}]：mid=(lo+hi)//2={mid}，"
            f"分成左段 [{lo}, {mid}] 和右段 [{mid + 1}, {hi}]。",
            state=snap(), highlights=hl(), metric=metric(), line=_L_SPLIT))
        sort(lo, mid)
        sort(mid + 1, hi)
        merge(lo, mid, hi)

    sort(0, n - 1)

    steps.append(Step(
        f"排序完成！共比较 {comparisons} 次、回写 {writebacks} 次。",
        state=snap(), highlights={i: "sorted" for i in range(n)},
        metric=metric(), line=_L_END))
    return steps
