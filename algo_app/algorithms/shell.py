# -*- coding: utf-8 -*-
"""希尔排序【组员 A 后端】—— 照 bubble.py / insertion.py 样板抄结构。

约定：make_steps(arr) 返回 list[Step]，每一步带：
  解说 text / 数据快照 state / 高亮 highlights / 累计计数 metric / C 代码行号 line。
本文件不 import tkinter，只管算。

实现选择（与页面“分组同色”看点配套）：
- 增量序列取 gap = n // 2, n // 4, ... , 1（折半序列），简单、可手算、C 代码好对照。
- 每轮对“跨 gap 的同一组”做插入排序：a[i] 与 a[i-gap]、a[i-2gap]… 比较，
  比 key 大的元素往右挪 gap 格（注意是“移动”不是两两交换，和插入排序一致）。
- 最后一轮 gap = 1 就是普通插入排序，但此时序列已“基本有序”，移动次数很少。

看点（答辩要讲的）：
  1. 分组：下标 mod gap 相同的元素是同一组，前端用颜色区分各组（分组同色）。
  2. 增量收缩：gap 由大变小，大 gap 先让元素“大步跳跃”，快速消除远距离逆序；
     小 gap 再收拾局部，所以总的移动次数远少于纯插入排序。
  3. 稳定性：希尔排序是“不稳定排序”（跨组移动会打乱相同元素的相对次序），可提一句。

手算基准（验收用，纸上可推，均已用本程序核对一致）：
  5 2 9 1 7 3   → gap=3/1，比较 8 次、移动 2 次
                   （gap=3 后已变为 1 2 3 5 7 9，gap=1 每项只比 1 次即停）
  1 2 3 5 7 9   → 已有序，比较 8 次、移动 0 次（每组只比一次就发现不用挪）
  9 7 5 3 2 1   → 逆序，gap=3 后得 3 2 1 9 7 5，比较 12 次、移动 9 次
"""

from algo_app.core.steps import Step

# 右侧展示的 C 语言源码。Step.line 的行号从 1 开始数，与这里一一对应。
# 改这个字符串时必须同步核对下面所有 line= 的行号！
C_CODE = """\
void shell_sort(int a[], int n) {
    for (int gap = n / 2; gap > 0; gap /= 2) {
        for (int i = gap; i < n; i++) {
            int key = a[i];
            int j = i - gap;
            while (j >= 0 && a[j] > key) {
                a[j + gap] = a[j];
                j -= gap;
            }
            a[j + gap] = key;
        }
    }
}"""

# 行号常量：写步骤时用名字，别硬编码数字，改 C 代码时好核对
_L_FUNC, _L_GAP, _L_OUTER, _L_KEY, _L_J = 1, 2, 3, 4, 5
_L_WHILE, _L_SHIFT, _L_INSERT, _L_END = 6, 7, 10, 12


def make_steps(arr: list[int]) -> list[Step]:
    """把希尔排序的每一步记录下来。返回的列表直接交给播放器。"""
    a = list(arr)                      # 拷贝，不动调用者的原列表
    n = len(a)
    steps: list[Step] = []
    comparisons = moves = 0

    def snap() -> list[int]:
        return list(a)                 # 每步必须存快照，不能共享同一个列表

    def metric() -> dict[str, int]:
        return {"比较": comparisons, "移动": moves}

    def sorted_head(up_to: int) -> dict:
        """gap=1 那一轮里，左边这段已经排好，标绿"""
        return {i: "sorted" for i in range(up_to)}

    if n == 0:
        return [Step("没有数据，无需排序。", state=[], metric={"比较": 0, "移动": 0})]

    steps.append(Step(
        f"初始数据共 {n} 个数。希尔排序：先按大的间隔 gap 把数组分成若干组、"
        f"组内做插入排序，再不断缩小 gap，最后一轮 gap=1 时整体已基本有序。",
        state=snap(), metric=metric(), line=_L_FUNC))

    gap = n // 2
    while gap > 0:
        steps.append(Step(
            f"本轮 gap = {gap}：把下标相差 {gap} 的元素看作同一组，共 {gap} 组，"
            f"每组内部做插入排序（组内元素往右挪 {gap} 格腾位）。",
            state=snap(), metric=metric(), line=_L_GAP))

        for i in range(gap, n):
            key = a[i]
            j = i - gap
            # gap=1 时左边 0..i-1 已排好，用绿色标出有序前缀
            base_hl = sorted_head(i) if gap == 1 else {}
            steps.append(Step(
                f"拿起 a[{i}]={key} 作为本组要插入的 key（紫色），"
                f"它属于下标差 {gap} 的那一组，向左找落点。",
                state=snap(), highlights=base_hl | {i: "pivot"},
                metric=metric(), line=_L_KEY))

            while j >= 0:
                comparisons += 1
                x = a[j]
                if x > key:
                    steps.append(Step(
                        f"比较 a[{j}]={x} 和 key={key}：{x} > {key}，"
                        f"{x} 往右挪 {gap} 格，让 key 继续往前走。",
                        state=snap(),
                        highlights=base_hl | {j: "compare", i: "pivot"},
                        metric=metric(), line=_L_WHILE))
                    a[j + gap] = x
                    moves += 1
                    steps.append(Step(
                        f"挪动：位置 {j + gap} 现在是 {x}，"
                        f"key 的候选落点移到了位置 {j}。",
                        state=snap(),
                        highlights=base_hl | {j: "swap", j + gap: "swap"},
                        metric=metric(), line=_L_SHIFT, delay=800))
                    j -= gap
                else:
                    steps.append(Step(
                        f"比较 a[{j}]={x} 和 key={key}：{x} <= {key}，"
                        f"不用再挪，key 就落在位置 {j + gap}。",
                        state=snap(),
                        highlights=base_hl | {j: "compare", i: "pivot"},
                        metric=metric(), line=_L_WHILE))
                    break

            a[j + gap] = key
            steps.append(Step(
                f"把 key={key} 放进位置 {j + gap}，本组这一段插入完成。",
                state=snap(),
                highlights=base_hl | {j + gap: "swap"},
                metric=metric(), line=_L_INSERT))

        if gap == 1:
            steps.append(Step(
                "gap=1 这一轮（退化为普通插入排序）结束，整个数组已经有序（全部变绿）。",
                state=snap(), highlights={k: "sorted" for k in range(n)},
                metric=metric(), line=_L_GAP))
        gap //= 2

    steps.append(Step(
        f"排序完成！共比较 {comparisons} 次、移动 {moves} 次。",
        state=snap(), highlights={k: "sorted" for k in range(n)},
        metric=metric(), line=_L_END))
    return steps