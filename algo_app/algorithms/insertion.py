# -*- coding: utf-8 -*-
"""插入排序【组员 C 后端】—— 照 bubble.py 样板抄结构。

约定：make_steps(arr) 返回 list[Step]，每一步带：
  解说 text / 数据快照 state / 高亮 highlights / 累计计数 metric / C 代码行号 line。
本文件不 import tkinter，只管算。

看点（答辩要讲的）：
  1. 像抓牌理牌：每轮拿起一张 key（紫色），比它大的逐个右移（红色），
     挪出空位后把 key 插进去。
  2. 基本有序时几乎 O(n)：已排好序的输入只比 n-1 次、移动 0 次
     （不用像冒泡那样"发现"有序才提前停，它天生就少比）。
  3. 最坏（逆序）比较/移动各 n(n-1)/2 次。
  4. metric 里叫"移动"不叫"交换"：插入排序是逐个右移腾位，不是两两互换。

手算基准（验收用，纸上可推）：
  5 2 9 1 7 3  → 比较 11 次、移动 8 次
  1 2 3 5 7 9  → 比较 5 次、移动 0 次（每轮只和左边一个数比一次）
  9 7 5 3 2 1  → 比较 15 次、移动 15 次（最坏：1+2+3+4+5）
"""

from algo_app.core.steps import Step

# 右侧展示的 C 语言源码。Step.line 的行号从 1 开始数，与这里一一对应。
# 改这个字符串时必须同步核对下面所有 line= 的行号！
C_CODE = """\
void insertion_sort(int a[], int n) {
    for (int i = 1; i < n; i++) {
        int key = a[i];
        int j = i - 1;
        while (j >= 0 && a[j] > key) {
            a[j + 1] = a[j];
            j--;
        }
        a[j + 1] = key;
    }
}"""

# 行号常量：写步骤时用名字，别硬编码数字，改 C 代码时好核对
_L_FUNC, _L_OUTER, _L_KEY, _L_J = 1, 2, 3, 4
_L_WHILE, _L_SHIFT = 5, 6
_L_INSERT, _L_END = 9, 11


def make_steps(arr: list[int]) -> list[Step]:
    """把插入排序的每一步记录下来。返回的列表直接交给播放器。"""
    a = list(arr)                      # 拷贝，不动调用者的原列表
    n = len(a)
    steps: list[Step] = []
    comparisons = moves = 0

    def snap() -> list[int]:
        return list(a)                 # 每步必须存快照，不能共享同一个列表

    def sorted_head(up_to: int) -> dict:
        """位置 0 ~ up_to-1 已排好，标绿"""
        return {k: "sorted" for k in range(up_to)}

    if n == 0:
        return [Step("没有数据，无需排序。", state=[], metric={"比较": 0, "移动": 0})]

    steps.append(Step(
        f"初始数据共 {n} 个数。插入排序：像抓牌理牌——每轮拿起一张，"
        f"插进左边已经排好的牌里。",
        state=snap(), metric={"比较": 0, "移动": 0}, line=_L_FUNC))

    for i in range(1, n):
        key = a[i]
        j = i - 1
        steps.append(Step(
            f"第 {i} 轮：拿起 a[{i}]={key} 作为 key（紫色）。"
            f"位置 0 ~ {i - 1} 已排好（绿色），要找它的落点。",
            state=snap(), highlights=sorted_head(i) | {i: "pivot"},
            metric={"比较": comparisons, "移动": moves}, line=_L_KEY))

        while j >= 0:
            comparisons += 1
            hl = sorted_head(i) | {j: "compare", i: "pivot"}
            if a[j] > key:
                steps.append(Step(
                    f"比较 a[{j}]={a[j]} 和 key={key}：{a[j]} > {key}，"
                    f"把 {a[j]} 往右挪一格，继续向左比。",
                    state=snap(), highlights=hl,
                    metric={"比较": comparisons, "移动": moves}, line=_L_WHILE))
                a[j + 1] = a[j]
                moves += 1
                steps.append(Step(
                    f"挪完：位置 {j + 1} 现在是 {a[j + 1]}，"
                    f"空位（key 的候选落点）移到了位置 {j}。",
                    state=snap(),
                    highlights=sorted_head(i) | {j: "swap", j + 1: "swap"},
                    metric={"比较": comparisons, "移动": moves},
                    line=_L_SHIFT, delay=800))
                j -= 1
            else:
                steps.append(Step(
                    f"比较 a[{j}]={a[j]} 和 key={key}：{a[j]} ≤ {key}，"
                    f"不用再挪，key 就该落在位置 {j + 1}。",
                    state=snap(), highlights=hl,
                    metric={"比较": comparisons, "移动": moves}, line=_L_WHILE))
                break

        a[j + 1] = key
        steps.append(Step(
            f"把 key={key} 放到位置 {j + 1}（插入）。",
            state=snap(),
            highlights=sorted_head(i) | {j + 1: "swap"},
            metric={"比较": comparisons, "移动": moves}, line=_L_INSERT))
        steps.append(Step(
            f"插入完成：位置 0 ~ {i} 已排好（绿）。",
            state=snap(), highlights=sorted_head(i + 1),
            metric={"比较": comparisons, "移动": moves}, line=_L_OUTER))

    steps.append(Step(
        f"排序完成！共比较 {comparisons} 次、移动 {moves} 次。"
        f"基本有序时它几乎 O(n)：已排好序的输入只比 {n - 1} 次、移动 0 次。",
        state=snap(), highlights={k: "sorted" for k in range(n)},
        metric={"比较": comparisons, "移动": moves}, line=_L_END))
    return steps
