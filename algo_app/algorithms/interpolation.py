# -*- coding: utf-8 -*-
"""插值查找【组员 A 后端】—— 照 bubble.py 样板抄结构。

约定：make_steps(arr, target) 返回 list[Step]，每一步带：
  解说 text / 数据快照 state / 高亮 highlights / 累计计数 metric / C 代码行号 line。
本文件不 import tkinter，只管算。

给前端（组员 D）的状态格式：
  state 是字典 {"数组": list(a), "low": low, "mid": mid, "high": high, "目标": target}。
  highlights 的 key 是数组下标：估计出的探测位置 mid 标 compare（黄），
  命中下标标 sorted（绿）。前端用 draw_row + markers 画三指针/估计点。

与二分的区别（看点，答辩可讲）：
  1. 二分永远取正中间；插值查找按“数值比例”估计位置：
        pos = low + (target - a[low]) * (high - low) // (a[high] - a[low])
     元素分布均匀时，往往一两步就命中，比二分更快。
  2. 分母 a[high] - a[low] 可能为 0（区间内数值全都相同）——必须单独处理，
     否则除零崩溃。此时目标要么等于该值（命中），要么不在区间（未找到）。
  3. 估计出的 pos 可能越界（target 比 a[high] 还大 / 比 a[low] 还小），
     所以夹紧到 [low, high] 并先判断 target 是否落在 [a[low], a[high]] 外。
  4. 插值查找同样要求数组有序；分布极不均匀时会退化，最坏比二分还慢。

手算基准（验收用，三组不同数据，均已用本程序核对一致）：
  arr=[1,2,3,5,7,9]               查 7  → 命中下标 4，比较 2 次（比例估计后校正一次）
  arr=[10,20,30,40,50,60,70]      查 30 → 命中下标 2，比较 1 次（均匀分布一步命中）
  arr=[0,10,20,30,40,50]          查 45 → 没找到，比较 1 次（比例估到末尾附近仍不等，随即排除）
"""

from algo_app.core.steps import Step

# 右侧展示的 C 语言源码。Step.line 的行号从 1 开始数，与这里一一对应。
# 改这个字符串时必须同步核对下面所有 line= 的行号！
C_CODE = """\
int interpolation_search(int a[], int n, int target) {
    int low = 0, high = n - 1;
    while (low <= high && target >= a[low] && target <= a[high]) {
        if (a[high] == a[low]) {
            if (a[low] == target) return low;
            return -1;
        }
        int pos = low + (target - a[low]) * (high - low) / (a[high] - a[low]);
        if (a[pos] == target) {
            return pos;
        } else if (a[pos] < target) {
            low = pos + 1;
        } else {
            high = pos - 1;
        }
    }
    return -1;
}"""

# 行号常量：写步骤时用名字，别硬编码数字，改 C 代码时好核对
_L_FUNC, _L_INIT, _L_WHILE = 1, 2, 3
_L_DENOM0, _L_DENOM_EQ, _L_RET_DENOM = 4, 5, 6
_L_POS, _L_IF_EQ, _L_RET_POS = 8, 9, 10
_L_IF_LT, _L_LOW = 11, 12
_L_HIGH, _L_RET_FAIL, _L_END = 14, 17, 18


def make_steps(arr: list[int], target: int) -> list[Step]:
    """把插值查找的每一步记录下来。返回的列表直接交给播放器。"""
    a = list(arr)                      # 拷贝，不动调用者的原列表
    n = len(a)
    steps: list[Step] = []
    comparisons = 0

    def snap(low: int, pos: int, high: int) -> dict:
        return {"数组": list(a), "low": low, "mid": pos, "high": high, "目标": target}

    if n == 0:
        return [Step(
            f"数组为空，没找到 {target}（比较 0 次）。",
            state=snap(0, -1, -1), metric={"比较": 0}, line=_L_RET_FAIL)]

    if a != sorted(a):
        return [Step(
            "插值查找要求数组有序，当前输入不是有序的。"
            "请先按从小到大排好序再查找。",
            state=snap(0, -1, n - 1), metric={"比较": 0}, line=_L_FUNC)]

    low, high = 0, n - 1
    steps.append(Step(
        f"插值查找：数组已有序，目标 {target}。初始区间 low=0、high={high}。"
        f"和二分总取正中不同，这里按“目标值在 [a[low], a[high]] 中的比例”"
        f"估计位置，分布均匀时命中很快。",
        state=snap(low, -1, high), metric={"比较": 0}, line=_L_INIT))

    found = -1
    # 关键：循环条件除 low<=high，还要求 target 落在当前区间数值范围内
    while low <= high and target >= a[low] and target <= a[high]:
        if a[high] == a[low]:
            # 关键：分母为 0 的单独处理，否则下面除零崩溃
            comparisons += 1
            steps.append(Step(
                f"区间 [{low}, {high}] 里所有元素都等于 {a[low]}，"
                f"分母 a[high]-a[low]=0，无法按比例估计——单独判断："
                + (f"它正好等于目标 {target}，命中下标 {low}。"
                   if a[low] == target else
                   f"它不等于目标 {target}，说明目标不在本区间，没找到。"),
                state=snap(low, low, high),
                highlights={low: "sorted" if a[low] == target else "compare"},
                metric={"比较": comparisons},
                line=_L_DENOM_EQ if a[low] == target else _L_DENOM0))
            if a[low] == target:
                found = low
            break

        # 按比例估计探测位置，并夹紧到 [low, high] 防止越界
        pos = low + (target - a[low]) * (high - low) // (a[high] - a[low])
        pos = max(low, min(high, pos))
        comparisons += 1
        steps.append(Step(
            f"按比例估计：pos = {low} + ({target} - {a[low]}) × "
            f"({high} - {low}) // ({a[high]} - {a[low]}) = {pos}，"
            f"比较 a[{pos}]={a[pos]} 与目标 {target}。",
            state=snap(low, pos, high),
            highlights={pos: "compare"},
            metric={"比较": comparisons}, line=_L_POS))

        if a[pos] == target:
            found = pos
            steps.append(Step(
                f"a[{pos}]={a[pos]} 等于目标 {target}，命中！下标就是 {pos}。",
                state=snap(low, pos, high),
                highlights={pos: "sorted"},
                metric={"比较": comparisons}, line=_L_IF_EQ))
            steps.append(Step(
                f"返回下标 {found}（对应 C 代码 return pos）。共比较 {comparisons} 次。",
                state=snap(low, pos, high),
                highlights={pos: "sorted"},
                metric={"比较": comparisons}, line=_L_RET_POS))
            break
        elif a[pos] < target:
            old_low = low
            low = pos + 1              # 收缩必须 +1
            steps.append(Step(
                f"a[{pos}]={a[pos]} < {target}，目标在右侧，"
                f"low 从 {old_low} 移到 {pos + 1}。",
                state=snap(low, pos, high),
                highlights={pos: "compare"},
                metric={"比较": comparisons}, line=_L_LOW))
        else:
            old_high = high
            high = pos - 1            # 收缩必须 -1
            steps.append(Step(
                f"a[{pos}]={a[pos]} > {target}，目标在左侧，"
                f"high 从 {old_high} 移到 {pos - 1}。",
                state=snap(low, pos, high),
                highlights={pos: "compare"},
                metric={"比较": comparisons}, line=_L_HIGH))

    if found == -1:
        if low <= high:
            reason = (f"目标 {target} 不在当前区间的数值范围 "
                      f"[{a[low]}, {a[high]}] 内，")
        else:
            reason = f"low({low}) > high({high})，区间为空，"
        steps.append(Step(
            reason + f"没找到 {target}。共比较 {comparisons} 次。",
            state=snap(low, -1, high),
            highlights={}, metric={"比较": comparisons}, line=_L_RET_FAIL))

    return steps