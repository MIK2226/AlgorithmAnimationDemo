# -*- coding: utf-8 -*-
"""分块查找【组员 A 后端】—— 照 bubble.py 样板抄结构。

约定：make_steps(arr, target) 返回 list[Step]，每一步带：
  解说 text / 数据快照 state / 高亮 highlights / 累计计数 metric / C 代码行号 line。
本文件不 import tkinter，只管算。

给前端（组员 D）的状态格式：
  state 是字典 {
      "数组": list(a),      # 原始数据
      "low": low, "mid": mid, "high": high,   # 当前块的下标范围
      "目标": target,
  }
  highlights 的 key 是数组下标：正在比较的元素标 compare（黄），
  命中下标标 sorted（绿）。前端用 draw_row + markers 画当前块边界即可。

分块查找（索引顺序查找）的两级结构（看点，答辩可讲）：
  1. 数据分成若干块，块内可以无序，但块与块之间必须有序
     （第 i 块的最大值 <= 第 i+1 块的任何元素）。
  2. 第一级：先在“索引表”（每块的最大值）里定块——顺序比较各块最大值，
     找到目标可能所在的那一块。
  3. 第二级：再在那一块内部做顺序查找。
  4. 块大小取 √n 时平均性能最好（约为 √n + √n 次比较），介于顺序查找的 O(n)
     和二分查找之间。
  5. 本文件“自动分块”：把输入排好序后，按 √n 大小均匀切块并建立索引表，
     这样块间天然有序，便于演示。真实场景中分块结构是事先建好的。

手算基准（验收用，三组不同数据，均已用本程序核对一致）：
  [22,10,15,33,8,41,27]  查 27 → 命中，比较 4 次（排序后分块：定块 + 块内）
  [3,1,4,1,5,9,2,6,5]    查 9  → 命中，比较 6 次
  [7,7,7,7,7]            查 9  → 没找到，比较 3 次（该值大于所有块最大值）
"""

import math

from algo_app.core.steps import Step

# 右侧展示的 C 语言源码。Step.line 的行号从 1 开始数，与这里一一对应。
# 改这个字符串时必须同步核对下面所有 line= 的行号！
C_CODE = """\
int block_search(int a[], int n, int target) {
    int bs = (int)sqrt(n);          /* 块大小 */
    int nb = (n + bs - 1) / bs;     /* 块数 */
    int b = 0;
    while (b < nb && target > a[(b + 1) * bs - 1 < n ? (b + 1) * bs - 1 : n - 1]) b++;
    if (b >= nb) return -1;
    int start = b * bs;
    int end = start + bs - 1 < n - 1 ? start + bs - 1 : n - 1;
    for (int i = start; i <= end; i++) {
        if (a[i] == target) return i;
    }
    return -1;
}"""

# 行号常量：写步骤时用名字，别硬编码数字，改 C 代码时好核对
_L_FUNC, _L_BS, _L_NB, _L_B0 = 1, 2, 3, 4
_L_WHILE_IDX, _L_B_STEP, _L_RET_BFAIL = 5, 6, 7
_L_START, _L_END, _L_SCAN, _L_IF_EQ, _L_RET_I, _L_RET_FAIL = 8, 9, 10, 11, 12, 14


def _block_size(n: int) -> int:
    """块大小取 √n（向下取整，至少 1），平均查找性能最好。"""
    return max(1, math.isqrt(n))


def make_steps(arr: list[int], target: int) -> list[Step]:
    """把分块查找的每一步记录下来。返回的列表直接交给播放器。

    说明：为了让“块间有序”这一前提天然成立，先把输入排好序再切块（数组下标
    因此是排序后的下标）。演示关注的是“定块 + 块内顺序查”的两级过程。
    """
    a = sorted(arr)                    # 自动分块：先排好序，块间才能有序
    n = len(a)
    steps: list[Step] = []
    comparisons = 0

    def snap(low: int, mid: int, high: int) -> dict:
        return {"数组": list(a), "low": low, "mid": mid, "high": high, "目标": target}

    if n == 0:
        return [Step(
            f"数组为空，没找到 {target}（比较 0 次）。",
            state={"数组": [], "low": 0, "mid": -1, "high": -1, "目标": target},
            metric={"比较": 0}, line=_L_RET_FAIL)]

    bs = _block_size(n)
    nb = (n + bs - 1) // bs
    # 各块的最大值（最后一块可能不满，最大值取实际末尾）
    block_max = [a[min((b + 1) * bs - 1, n - 1)] for b in range(nb)]

    steps.append(Step(
        f"分块查找：先把数据分成 {nb} 块，每块最多 {bs} 个元素。"
        f"块内可无序、块间必须有序。先用索引表（各块最大值 "
        f"{', '.join(map(str, block_max))}）确定目标 {target} 在哪一块，"
        f"再进块内顺序查找。",
        state=snap(0, -1, n - 1), metric={"比较": 0}, line=_L_BS))

    # ---- 第一级：在索引表里定块 ----
    b = 0
    while b < nb and target > a[min((b + 1) * bs - 1, n - 1)]:
        block_last = min((b + 1) * bs - 1, n - 1)
        comparisons += 1
        steps.append(Step(
            f"定块：比较目标的 {target} 与第 {b} 块的最大值 "
            f"a[{block_last}]={a[block_last]}：{target} > {a[block_last]}，"
            f"目标不可能在本块，看下一块。",
            state=snap(b * bs, block_last, min(b * bs + bs - 1, n - 1)),
            highlights={block_last: "compare"},
            metric={"比较": comparisons}, line=_L_WHILE_IDX))
        b += 1

    if b >= nb:
        steps.append(Step(
            f"所有块的比较都做完了，没有一块的最大值 >= {target}，"
            f"说明目标比全部数据都大，没找到 {target}。共比较 {comparisons} 次。",
            state=snap(0, -1, n - 1),
            highlights={}, metric={"比较": comparisons}, line=_L_RET_BFAIL))
        return steps

    # 目标落在第 b 块内，做一次比较确认落在本块
    block_last = min((b + 1) * bs - 1, n - 1)
    comparisons += 1
    steps.append(Step(
        f"定块：比较目标的 {target} 与第 {b} 块的最大值 "
        f"a[{block_last}]={a[block_last]}：{target} <= {a[block_last]}，"
        f"目标可能在第 {b} 块里，锁定这一块。",
        state=snap(b * bs, block_last, block_last),
        highlights={block_last: "compare"},
        metric={"比较": comparisons}, line=_L_WHILE_IDX))

    # ---- 第二级：在第 b 块内部顺序查找 ----
    start = b * bs
    end = min(start + bs - 1, n - 1)
    steps.append(Step(
        f"进入第 {b} 块（下标 {start} ~ {end}），在块内从左到右顺序查找 {target}。",
        state=snap(start, start, end),
        highlights={i: "compare" for i in range(start, end + 1)},
        metric={"比较": comparisons}, line=_L_SCAN))

    found = -1
    for i in range(start, end + 1):
        comparisons += 1
        if a[i] == target:
            found = i
            steps.append(Step(
                f"块内比较 a[{i}]={a[i]} 与目标 {target}：相等，命中！"
                f"下标就是 {i}。",
                state=snap(start, i, end),
                highlights={i: "sorted"},
                metric={"比较": comparisons}, line=_L_IF_EQ))
            steps.append(Step(
                f"返回下标 {found}（对应 C 代码 return i）。"
                f"共比较 {comparisons} 次（定块 + 块内）。",
                state=snap(start, i, end),
                highlights={i: "sorted"},
                metric={"比较": comparisons}, line=_L_RET_I))
            break
        steps.append(Step(
            f"块内比较 a[{i}]={a[i]} 与目标 {target}：不相等，继续本块下一个。",
            state=snap(start, i, end),
            highlights={i: "compare"},
            metric={"比较": comparisons}, line=_L_SCAN))

    if found == -1:
        steps.append(Step(
            f"在本块里比完也没找到 {target}，而其它块已被排除，"
            f"所以整个数组都不存在 {target}。共比较 {comparisons} 次。",
            state=snap(start, -1, end),
            highlights={i: "compare" for i in range(start, end + 1)},
            metric={"比较": comparisons}, line=_L_RET_FAIL))

    return steps


# ======================= 单独调试入口 =======================
# 运行：python -m algo_app.algorithms.block
# 打印三组不同数据的手算基准（程序实测值），验收时纸上推一遍对照。
if __name__ == "__main__":
    cases = [
        ([22, 10, 15, 33, 8, 41, 27], 27),
        ([3, 1, 4, 1, 5, 9, 2, 6, 5], 9),
        ([7, 7, 7, 7, 7], 9),
    ]
    for arr, tgt in cases:
        result = make_steps(arr, tgt)
        print(f"arr={arr} 查 {tgt} → 最终 {result[-1].metric}，共 {len(result)} 步")