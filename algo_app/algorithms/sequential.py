# -*- coding: utf-8 -*-
"""顺序查找【组员 A 后端】—— 照 bubble.py 样板抄结构。

约定：make_steps(arr, target) 返回 list[Step]，每一步带：
  解说 text / 数据快照 state / 高亮 highlights / 累计计数 metric / C 代码行号 line。
本文件不 import tkinter，只管算。

给前端（组员 D）的状态格式：
  state 是字典 {"数组": list(a), "当前": 正在比较的下标, "目标": target}。
  highlights 的 key 是数组下标：正在比的下标标 compare（黄），
  命中下标标 sorted（绿）。前端用 draw_row 画横排格子即可。

看点（答辩要讲的）：
  1. 从左到右逐个比对，命中立即停（break），不会比完整数组。
  2. 比完整个数组都没命中，才判定"没找到"，共比较 n 次。
  3. 顺序查找不要求数组有序，任何数组都能查（这是它相对二分的优点）。
  4. 平均比较次数约为 (n+1)/2，最坏 n 次——数据量大时很慢，所以才有二分/哈希。

手算基准（验收用，三组不同数据，均已用本程序核对一致）：
  arr=[5,2,9,1,7,3]         查 9  → 命中下标 2，比较 3 次
  arr=[4,8,15,16,23,42]     查 8  → 命中下标 1，比较 2 次
  arr=[10,20,30,40]         查 25 → 没找到，比较 4 次（比完整组仍无命中）
"""

from algo_app.core.steps import Step

# 右侧展示的 C 语言源码。Step.line 的行号从 1 开始数，与这里一一对应。
# 改这个字符串时必须同步核对下面所有 line= 的行号！
C_CODE = """\
int sequential_search(int a[], int n, int target) {
    for (int i = 0; i < n; i++) {
        if (a[i] == target) {
            return i;
        }
    }
    return -1;
}"""

# 行号常量：写步骤时用名字，别硬编码数字，改 C 代码时好核对
_L_FUNC, _L_FOR, _L_IF, _L_RET_I = 1, 2, 3, 4
_L_RET_FAIL, _L_END = 7, 8


def make_steps(arr: list[int], target: int) -> list[Step]:
    """把顺序查找的每一步记录下来。返回的列表直接交给播放器。"""
    a = list(arr)                      # 拷贝，不动调用者的原列表
    n = len(a)
    steps: list[Step] = []
    comparisons = 0

    def snap(cur: int) -> dict:
        """本页 state 是字典：数组快照 + 当前比较下标 + 目标值。"""
        return {"数组": list(a), "当前": cur, "目标": target}

    if n == 0:
        return [Step(
            f"数组为空，没有可比较的元素，直接得出结论：没找到 {target}（比较 0 次）。",
            state={"数组": [], "当前": -1, "目标": target},
            metric={"比较": 0}, line=_L_RET_FAIL)]

    steps.append(Step(
        f"顺序查找：从下标 0 开始，一个挨一个地跟目标 {target} 比较，"
        f"相等就返回下标，比完都没相等就说明没找到。共 {n} 个元素待查。",
        state=snap(-1), metric={"比较": 0}, line=_L_FUNC))

    found = -1
    for i in range(n):
        comparisons += 1
        if a[i] == target:
            found = i
            steps.append(Step(
                f"比较 a[{i}]={a[i]} 与目标 {target}：相等，命中！下标就是 {i}，立即停手。",
                state=snap(i),
                highlights={i: "sorted"},
                metric={"比较": comparisons}, line=_L_IF))
            steps.append(Step(
                f"返回下标 {found}（对应 C 代码 return i）。共比较 {comparisons} 次。",
                state=snap(i),
                highlights={i: "sorted"},
                metric={"比较": comparisons}, line=_L_RET_I))
            break
        steps.append(Step(
            f"比较 a[{i}]={a[i]} 与目标 {target}：不相等，"
            f"继续往下一个位置找。",
            state=snap(i),
            highlights={i: "compare"},
            metric={"比较": comparisons}, line=_L_FOR))

    if found == -1:
        steps.append(Step(
            f"比完整个数组都没找到 {target}，共比较 {comparisons} 次。"
            f"返回 -1 表示不存在（对应 C 代码 return -1）。",
            state=snap(-1),
            highlights={k: "compare" for k in range(n)},
            metric={"比较": comparisons}, line=_L_RET_FAIL))

    return steps