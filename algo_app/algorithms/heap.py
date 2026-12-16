# -*- coding: utf-8 -*-
"""堆排序【组长后端】—— 给出数字，返回每一步的 Step 列表。

约定：make_steps(arr) -> list[Step]；不修改调用者传入的列表。
本文件只负责"算"，不 import tkinter，任何界面相关的事情都在 views/ 里做。

实现约定（数组下标从 0 开始，升序排序用大顶堆）：
- 建堆起点是最后一个非叶子节点 n//2 - 1，从这个下标向根方向依次下沉；
  这是最容易写错的地方（不少错误写法从 n//2 开始，会漏掉一个子树或访问越界）。
- 堆顶与末尾交换后，堆的有效范围缩小为 [0, end-1]，再对堆顶做下沉；
  已换到末尾的元素不再参与堆调整。
- 高亮角色：
    compare(黄)：孩子之间的比较、父节点与较大孩子之间的比较；
    swap(红)：实际交换的两个位置；
    sorted(绿)：已经换到数组末尾的最终有序后缀（上一轮的末尾绿色保持不动）；
    pivot(紫)：堆排序不用。
- 计数：
    "比较" = 真正比较两个元素值的次数（判断孩子/父节点大小）；只检查下标是否存在不算一次比较；
    "交换" = 每执行一次 a[x] 与 a[y] 的交换计 1 次（建堆和提取堆顶时的交换都算）。
  这样与 C 代码里每次实际的比较、交换一一对应，方便手算核对。

验收基准（已按上述计数口径用独立参考实现核对）：
    5 2 9 1 7 3  → 比较 15、交换 10
    1 2 3 5 7 9  → 比较 16、交换 14
    9 7 5 3 2 1  → 比较 14、交换 9
    1 2 3        → 比较 3、交换 4（可纸笔逐行验算的小例子）
"""

from algo_app.core.steps import Step

# 右侧展示的 C 语言源码。Step.line 的行号从 1 开始数，必须与这里对齐。
C_CODE = """\
void sift_down(int a[], int root, int end) {
    while (2 * root + 1 <= end) {
        int child = 2 * root + 1;
        if (child + 1 <= end && a[child + 1] > a[child]) {
            child++;
        }
        if (a[root] >= a[child]) return;
        int t = a[root]; a[root] = a[child]; a[child] = t;
        root = child;
    }
}

void heap_sort(int a[], int n) {
    for (int i = n / 2 - 1; i >= 0; i--) {
        sift_down(a, i, n - 1);
    }
    for (int end = n - 1; end > 0; end--) {
        int t = a[0]; a[0] = a[end]; a[end] = t;
        sift_down(a, 0, end - 1);
    }
}"""

# C 代码行号常量：写步骤时用名字，不硬编码数字，改 C 代码时好同步核对。
_L_SIFT_WHILE = 2      # while (2 * root + 1 <= end)
_L_CHILD_CMP = 4       # if (child + 1 <= end && a[child + 1] > a[child])
_L_PARENT_CMP = 7      # if (a[root] >= a[child]) return;
_L_SIFT_SWAP = 8       # int t = a[root]; a[root] = a[child]; ...
_L_HEAP_FUNC = 13      # void heap_sort(int a[], int n)
_L_BUILD_LOOP = 14     # for (int i = n / 2 - 1; i >= 0; i--)
_L_BUILD_CALL = 15     # sift_down(a, i, n - 1);
_L_BUILD_END = 16      # 建堆循环的右花括号
_L_EXTRACT_LOOP = 17   # for (int end = n - 1; end > 0; end--)
_L_EXTRACT_SWAP = 18   # int t = a[0]; a[0] = a[end]; a[end] = t;
_L_EXTRACT_CALL = 19   # sift_down(a, 0, end - 1);
_L_END = 21            # heap_sort() 的右花括号


def make_steps(arr: list[int]) -> list[Step]:
    """把堆排序的每一步记录下来，返回可直接交给播放器的 Step 列表。"""
    a = list(arr)                    # 先拷贝，绝不能改动调用者的原列表
    n = len(a)
    comparisons = 0                  # 累计比较次数
    swaps = 0                        # 累计交换次数
    done: set[int] = set()           # 已经换到末尾的最终位置（高亮成绿色）
    steps: list[Step] = []

    def snap() -> list[int]:
        """每一步都必须存独立的列表快照，不能共享同一个 a。"""
        return list(a)

    def metric() -> dict[str, int]:
        return {"比较": comparisons, "交换": swaps}

    def hl(extra: dict | None = None) -> dict:
        """绿色=已经归位的末尾后缀；extra 用来叠加本步的比较/交换标记。"""
        highlights = {i: "sorted" for i in done}
        if extra:
            highlights.update(extra)
        return highlights

    if n == 0:
        return [Step("没有数据，无需排序。", state=[],
                     metric={"比较": 0, "交换": 0})]

    steps.append(Step(
        f"初始数据共 {n} 个数。堆排序：先把数组建成大顶堆，"
        f"再反复把堆顶最大值换到末尾。",
        state=snap(), highlights=hl(), metric=metric(), line=_L_HEAP_FUNC))

    def sift_down(start: int, end: int) -> None:
        """在 [0, end] 范围内，把 start 处的节点向下调整，保持大顶堆。"""
        nonlocal comparisons, swaps
        root = start
        while True:
            left = 2 * root + 1
            if left > end:
                break                           # 没有孩子，已经是叶子

            if left + 1 <= end:
                # 两个孩子都存在：先比较谁更大，再和父节点比较。
                comparisons += 1
                left_val, right_val = a[left], a[left + 1]
                if right_val > left_val:
                    larger = left + 1
                    text = (f"比较左右孩子 a[{left}]={left_val} 与 "
                            f"a[{left + 1}]={right_val}：右孩子更大，"
                            f"取 a[{larger}]={right_val}。")
                else:
                    larger = left
                    text = (f"比较左右孩子 a[{left}]={left_val} 与 "
                            f"a[{left + 1}]={right_val}：左孩子不小于右孩子，"
                            f"取 a[{larger}]={left_val}。")
                steps.append(Step(
                    text, state=snap(),
                    highlights=hl({left: "compare", left + 1: "compare"}),
                    metric=metric(), line=_L_CHILD_CMP))
            else:
                larger = left                   # 只有左孩子，不用比较左右孩子

            comparisons += 1
            if a[root] >= a[larger]:
                steps.append(Step(
                    f"比较父节点 a[{root}]={a[root]} 与较大孩子 "
                    f"a[{larger}]={a[larger]}：父节点不小于孩子，"
                    f"满足大顶堆性质，停止下沉。",
                    state=snap(),
                    highlights=hl({root: "compare", larger: "compare"}),
                    metric=metric(), line=_L_PARENT_CMP))
                break

            steps.append(Step(
                f"比较父节点 a[{root}]={a[root]} 与较大孩子 "
                f"a[{larger}]={a[larger]}：父节点更小，需要交换。",
                state=snap(),
                highlights=hl({root: "compare", larger: "compare"}),
                metric=metric(), line=_L_PARENT_CMP))

            parent_val, child_val = a[root], a[larger]
            a[root], a[larger] = child_val, parent_val
            swaps += 1
            steps.append(Step(
                f"交换 {parent_val} 与 {child_val}："
                f"较大的孩子上浮，较小的父节点下沉。",
                state=snap(),
                highlights=hl({root: "swap", larger: "swap"}),
                metric=metric(), line=_L_SIFT_SWAP))
            root = larger

    if n > 1:
        # ---- 第一阶段：建大顶堆（从最后一个非叶子节点向前下沉）----
        start = n // 2 - 1
        steps.append(Step(
            f"建堆开始：最后一个非叶子节点下标是 n//2-1 = {start}，"
            f"从它开始向前依次下沉调整。",
            state=snap(), highlights=hl(), metric=metric(), line=_L_BUILD_LOOP))
        for i in range(start, -1, -1):
            steps.append(Step(
                f"建堆：调整以位置 {i} 为根的子树（堆范围 [0, {n - 1}]）。",
                state=snap(), highlights=hl(), metric=metric(),
                line=_L_BUILD_CALL))
            sift_down(i, n - 1)
        steps.append(Step(
            f"大顶堆建立完成：堆顶 a[0]={a[0]} 是当前最大值。",
            state=snap(), highlights=hl(), metric=metric(),
            line=_L_BUILD_END))

        # ---- 第二阶段：反复把堆顶换到末尾，再恢复堆性质 ----
        steps.append(Step(
            f"开始提取堆顶：end 从 {n - 1} 递减到 1，"
            f"每轮把堆顶最大值换到未排序部分的末尾。",
            state=snap(), highlights=hl(), metric=metric(),
            line=_L_EXTRACT_LOOP))
        for end in range(n - 1, 0, -1):
            root_val, end_val = a[0], a[end]
            a[0], a[end] = end_val, root_val
            swaps += 1
            steps.append(Step(
                f"把堆顶最大值 {root_val} 与 a[{end}]={end_val} 交换："
                f"{root_val} 到达最终位置 {end}。",
                state=snap(),
                highlights=hl({0: "swap", end: "swap"}),
                metric=metric(), line=_L_EXTRACT_SWAP))
            done.add(end)

            if end - 1 > 0:
                context = (f"位置 {end} 已就位（绿色）；对剩余堆 [0, {end - 1}] "
                           f"从堆顶 a[0]={a[0]} 开始下沉调整。")
            else:
                context = f"位置 {end} 已就位（绿色）；剩余堆只剩一个元素，无需下沉。"
            steps.append(Step(
                context, state=snap(), highlights=hl(), metric=metric(),
                line=_L_EXTRACT_CALL))
            if end - 1 > 0:
                sift_down(0, end - 1)

    steps.append(Step(
        f"排序完成！共比较 {comparisons} 次、交换 {swaps} 次。",
        state=snap(), highlights={i: "sorted" for i in range(n)},
        metric=metric(), line=_L_END))
    return steps
