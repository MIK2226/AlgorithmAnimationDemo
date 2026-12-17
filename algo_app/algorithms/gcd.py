# -*- coding: utf-8 -*-
"""辗转相除求最大公约数【组员 C 后端】—— 照 bubble.py 样板抄结构。

约定：make_steps(a, b) 返回 list[Step]，每一步带：
  解说 text / 数据快照 state / 高亮 highlights / 累计计数 metric / C 代码行号 line。
本文件不 import tkinter，只管算。

给前端（组员 D）的状态格式：
  state 是字典 {"a": 当前被除数, "b": 当前除数, "q": 上一轮的商, "r": 上一轮的余数}
  highlights 的 key 用 "a"、"b" 这两个键名（不是下标），角色照常用 4 个词。
  画面上画两个盒子（a 盒、b 盒）或一条带余数除法的算式即可。

看点（答辩要讲的）：
  1. 每轮只做一次除法，余数急剧变小（1071、462 三轮就缩到 21），
     比"从 1 逐个试公因数"快得多。
  2. 余数为 0 时，除数就是答案（最后一轮除尽的那个 b）。
  3. a < b 时第一轮商会是 0（如 18 ÷ 48 = 0 余 18），算法自动把两个数
     "交换"过来，不用事先判断大小。
  4. 1 和任何数互质时一步就结束（如 100 ÷ 1 = 100 余 0）。

手算基准（验收用，纸上可推）：
  (1071, 462) → 21，3 次除法（1071=2×462+147；462=3×147+21；147=7×21+0）
  (48, 18)    → 6，3 次除法（48=2×18+12；18=1×12+6；12=2×6+0）
  (100, 1)    → 1，1 次除法（100=100×1+0，余数直接为 0）
"""

from algo_app.core.steps import Step

# 右侧展示的 C 语言源码。Step.line 的行号从 1 开始数，与这里一一对应。
# 改这个字符串时必须同步核对下面所有 line= 的行号！
C_CODE = """\
int gcd(int a, int b) {
    while (b != 0) {
        int r = a % b;
        a = b;
        b = r;
    }
    return a;
}"""

# 行号常量：写步骤时用名字，别硬编码数字，改 C 代码时好核对
_L_FUNC, _L_WHILE, _L_REM = 1, 2, 3
_L_SWAPA, _L_SWAPB = 4, 5
_L_RET, _L_END = 7, 8


def make_steps(a: int, b: int) -> list[Step]:
    """把辗转相除的每一步记录下来。返回的列表直接交给播放器。"""
    steps: list[Step] = []
    divisions = 0
    a0, b0 = a, b                     # 原始输入，最后解说用
    q = r = None

    def snap() -> dict:
        """本页 state 是字典：a/b/q/r。dict 每次重建，天然是快照。"""
        return {"a": a, "b": b, "q": q, "r": r}

    if a <= 0 or b <= 0:
        return [Step(
            f"输入 ({a}, {b})：辗转相除只对两个正整数有意义，请重新输入。",
            state=snap(), metric={"除法": 0})]

    steps.append(Step(
        f"求 gcd({a0}, {b0})。辗转相除（欧几里得算法）：用 b 除 a 取余；"
        f"余数不为 0，就把除数当被除数、余数当除数继续除；"
        f"余数为 0 时，除数就是最大公约数。"
        + (f"注意：{a0} < {b0}，第一轮商会是 0，算法会自动把两个数换过来。"
           if a < b else ""),
        state=snap(), metric={"除法": 0}, line=_L_FUNC))

    while b != 0:
        divisions += 1
        q, r = divmod(a, b)
        if r == 0:
            steps.append(Step(
                f"第 {divisions} 次除法：{a} ÷ {b} = {q} 余 0。"
                f"余数为 0，这是最后一轮！",
                state=snap(), highlights={"a": "compare", "b": "compare"},
                metric={"除法": divisions}, line=_L_REM))
            a, b = b, r
            steps.append(Step(
                f"按循环体更新：a = {a}，b = {b}。"
                f"b 已为 0，循环条件 b ≠ 0 不成立，退出循环。",
                state=snap(), highlights={"a": "sorted"},
                metric={"除法": divisions}, line=_L_SWAPB, delay=1000))
            break
        steps.append(Step(
            f"第 {divisions} 次除法：{a} ÷ {b} = {q} 余 {r}。"
            f"余数 {r} ≠ 0，还没除尽，继续。",
            state=snap(), highlights={"a": "compare", "b": "compare"},
            metric={"除法": divisions}, line=_L_REM))
        a, b = b, r
        steps.append(Step(
            f"更新：被除数换成 {a}，除数换成 {r}。问题变成 gcd({a}, {r})。",
            state=snap(), highlights={"a": "swap", "b": "swap"},
            metric={"除法": divisions}, line=_L_SWAPB))

    steps.append(Step(
        f"答案：gcd({a0}, {b0}) = {a}。共做了 {divisions} 次除法——"
        f"两个数急剧变小，比从 1 逐个试公因数快得多。",
        state=snap(), highlights={"a": "sorted"},
        metric={"除法": divisions}, line=_L_RET))
    return steps
