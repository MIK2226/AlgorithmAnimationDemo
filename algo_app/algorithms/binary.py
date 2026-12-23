# -*- coding: utf-8 -*-
"""二分查找【组员 A 后端】—— 照 bubble.py 样板抄结构。

约定：make_steps(arr, target) 返回 list[Step]，每一步带：
  解说 text / 数据快照 state / 高亮 highlights / 累计计数 metric / C 代码行号 line。
本文件不 import tkinter，只管算。

给前端（组员 D）的状态格式：
  state 是字典 {"数组": list(a), "low": low, "mid": mid, "high": high, "目标": target}。
  highlights 的 key 是数组下标：正在看的 mid 标 compare（黄），
  已被排除的区间浅标、命中下标标 sorted（绿）。
  前端用 draw_row + markers={low:"low", mid:"mid", high:"high"} 画三指针。

关键坑（本文件已严格遵守，答辩可讲）：
  1. 循环条件必须是 low <= high（漏等号会在只剩一个元素时漏掉命中）。
  2. 收缩必须是 low = mid + 1 / high = mid - 1（写成 mid 会原地打转、死循环）。
  3. 中点用 low + (high - low) // 2，而不是 (low + high) // 2（防大下标相加溢出）。
  4. 二分要求数组有序，输入无序时先给出提示、不硬查。

手算基准（验收用，三组不同数据，均已用本程序核对一致）：
  arr=[1,2,3,5,7,9]          查 9  → 命中下标 5，比较 3 次（mid=2、mid=4、mid=5）
  arr=[2,4,6,8,10,12,14]     查 6  → 命中下标 2，比较 3 次（mid=3、mid=1、mid=2）
  arr=[10,20,30,40,50]       查 35 → 没找到，比较 2 次（mid=2 值 30<35，mid=3 值 40>35，区间空）
"""

from algo_app.core.steps import Step

# 右侧展示的 C 语言源码。Step.line 的行号从 1 开始数，与这里一一对应。
# 改这个字符串时必须同步核对下面所有 line= 的行号！
C_CODE = """\
int binary_search(int a[], int n, int target) {
    int low = 0, high = n - 1;
    while (low <= high) {
        int mid = low + (high - low) / 2;
        if (a[mid] == target) {
            return mid;
        } else if (a[mid] < target) {
            low = mid + 1;
        } else {
            high = mid - 1;
        }
    }
    return -1;
}"""

# 行号常量：写步骤时用名字，别硬编码数字，改 C 代码时好核对
_L_FUNC, _L_INIT, _L_WHILE, _L_MID = 1, 2, 3, 4
_L_IF_EQ, _L_RET_MID = 5, 6
_L_IF_LT, _L_LOW = 7, 8
_L_HIGH, _L_RET_FAIL, _L_END = 10, 13, 14


def make_steps(arr: list[int], target: int) -> list[Step]:
    """把二分查找的每一步记录下来。返回的列表直接交给播放器。"""
    a = list(arr)                      # 拷贝，不动调用者的原列表
    n = len(a)
    steps: list[Step] = []
    comparisons = 0

    def snap(low: int, mid: int, high: int) -> dict:
        return {"数组": list(a), "low": low, "mid": mid, "high": high, "目标": target}

    def excluded(low: int, high: int) -> dict:
        """把当前查找区间之外的已排除位置标成灰色系（这里用 compare 之外不标，
        交给前端自己按 low/high 画），返回空字典占位，保持接口一致。"""
        return {}

    if n == 0:
        return [Step(
            f"数组为空，没找到 {target}（比较 0 次）。",
            state=snap(0, -1, -1), metric={"比较": 0}, line=_L_RET_FAIL)]

    if a != sorted(a):
        return [Step(
            "二分查找要求数组有序，当前输入不是有序的。"
            "请先按从小到大排好序再查找（可以先用排序页排一遍）。",
            state=snap(0, -1, n - 1), metric={"比较": 0}, line=_L_FUNC)]

    low, high = 0, n - 1
    steps.append(Step(
        f"二分查找：数组已有序，目标 {target}。初始查找区间 low=0、high={high}，"
        f"每次取中点 mid，比较后丢掉一半。",
        state=snap(low, -1, high), metric={"比较": 0}, line=_L_INIT))

    found = -1
    while low <= high:                 # 关键：必须带等号
        mid = low + (high - low) // 2   # 关键：防溢出的中点写法
        comparisons += 1
        steps.append(Step(
            f"取中点 mid = {low} + ({high} - {low}) // 2 = {mid}，"
            f"比较 a[{mid}]={a[mid]} 与目标 {target}。",
            state=snap(low, mid, high),
            highlights={mid: "compare"},
            metric={"比较": comparisons}, line=_L_MID))

        if a[mid] == target:
            found = mid
            steps.append(Step(
                f"a[{mid}]={a[mid]} 等于目标 {target}，命中！下标就是 {mid}。",
                state=snap(low, mid, high),
                highlights={mid: "sorted"},
                metric={"比较": comparisons}, line=_L_IF_EQ))
            steps.append(Step(
                f"返回下标 {found}（对应 C 代码 return mid）。共比较 {comparisons} 次。",
                state=snap(low, mid, high),
                highlights={mid: "sorted"},
                metric={"比较": comparisons}, line=_L_RET_MID))
            break
        elif a[mid] < target:
            old_low = low
            low = mid + 1              # 关键：收缩必须 +1
            steps.append(Step(
                f"a[{mid}]={a[mid]} < {target}，目标只可能在右半边，"
                f"low 从 {old_low} 移到 {mid + 1}（丢弃左半区）。",
                state=snap(low, mid, high),
                highlights={mid: "compare"},
                metric={"比较": comparisons}, line=_L_LOW))
        else:
            old_high = high
            high = mid - 1            # 关键：收缩必须 -1
            steps.append(Step(
                f"a[{mid}]={a[mid]} > {target}，目标只可能在左半边，"
                f"high 从 {old_high} 移到 {mid - 1}（丢弃右半区）。",
                state=snap(low, mid, high),
                highlights={mid: "compare"},
                metric={"比较": comparisons}, line=_L_HIGH))

    if found == -1:
        steps.append(Step(
            f"low({low}) > high({high})，查找区间为空，"
            f"没找到 {target}。共比较 {comparisons} 次。",
            state=snap(low, -1, high),
            highlights={},
            metric={"比较": comparisons}, line=_L_RET_FAIL))

    return steps