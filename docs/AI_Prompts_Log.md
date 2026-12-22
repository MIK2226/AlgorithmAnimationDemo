# AI 使用记录（每人 3 段，25 分的核心）

> 评分口径：**能识别并修正 AI 的幻觉，非盲目复制粘贴**。
> 每段必须含："我让 AI 做了什么 → AI 哪里错了 → 我怎么发现并改对的"。
> 提示词按"角色 + 需求 + 约束"三段写；附改前改后代码或对话截图（存 `docs/images/`）。
> 高频 AI 错误自查清单见 交接.md 第 8 节，抓到一条记一条。

---

## 组长

### 记录 L-01：让 AI 写全组共用的步骤播放器（真实案例，格式参照）

**我想干什么**：写一个播放器，把后端给的步骤列表按节奏播放，支持暂停/单步/回退/倍速。

**我发给 AI 的提示词**（三段式）
- 角色：你是 Python Tkinter 桌面程序工程师。
- 需求：写 StepPlayer 类，用 tkinter 的 after 定时循环逐步回调画面；支持播放/暂停/单步/回退/倍速；每步可自带 delay 覆盖默认间隔。
- 约束：只用标准库；中文注释；不碰具体页面，回调交出去；倍速最小间隔兜底防闪烁。

**AI 给我的代码**（关键片段）

```python
def set_scale(self, scale):
    self._scale = max(0.1, float(scale))   # 只改了倍数

def _tick(self):
    if self.next_step():
        self._schedule()                  # 走到最后一步后仍排下一次定时
```

**我怎么检查对不对** ★ 最关键
- 写了无窗口测试：假控件接管 after，手动"泵"定时任务，断言每次间隔毫秒数。
- 播放中把倍速从 1.0 改 2.0，断言下一次间隔应立刻从 600 变 300 —— **实测仍是 600**。
- 播完最后一步后断言无待执行定时器 —— **实测还挂着一个空定时器**。

**发现的 AI 错误**
1. 改倍速只改了变量，已排队的旧定时没撤销重排 → 新速度要等下一步才生效。
2. 最后一步显示完仍排一次空定时，自动停晚一拍。

**后来怎么改的**

```python
def set_scale(self, scale):
    self._scale = max(0.1, float(scale))
    if self._playing and self._after_id is not None:
        self._widget.after_cancel(self._after_id)   # 撤旧定时
        self._schedule()                            # 按新速度重排

def _tick(self):
    if self.next_step() and not self.at_end:        # 最后一步显示完立即停
        self._schedule()
    else:
        self._playing = False
```

**一句话教训**：AI 的"状态改了"不等于"行为改了"——定时器这类已排队副作用必须显式撤销；用可断言的测试逼它现形。

### 记录 L-02：（待填）

### 记录 L-03：（待填）

---

## 组员 A

### 记录 A-01：让 AI 写希尔排序后端 shell.py（真实案例）

**我想干什么**：照组长的冒泡样板（`algorithms/bubble.py`）写希尔排序后端 `shell.py`：`make_steps(arr)` 返回每一步（哪一组、谁和谁比、谁往右挪、计数累计），增量序列用折半 gap，并用 3 组手算数据验证计数。

**我发给 AI 的提示词**（角色 / 需求 / 约束 三段）
- 角色：你是 Python 后端工程师，只负责"算"，不碰界面。
- 需求：照 `algo_app/algorithms/bubble.py` / `insertion.py` 的结构写 shell.py：docstring 写看点（分组同色、增量收缩、不稳定）和 3 组手算基准；写 C_CODE 与 `_L_*` 行号常量；`make_steps` 返回 `list[Step]`，每步带中文解说、列表快照、`highlights`（只用 compare/swap/sorted/pivot）、累计 `metric={"比较","移动"}`、对应 C 行号 line；挪动步加 `delay=800`。
- 约束：只用标准库、禁止 import tkinter、中文注释、只改 `shell.py` 一个文件。

**AI 给我的代码**（关键片段：AI 版结论先行给了"手算基准"注释）

```python
手算基准（验收用，纸上可推）：
  5 2 9 1 7 3   → gap 3/1，比较 13 次、移动 8 次
  1 2 3 5 7 9   → 已有序，比较 8 次、移动 0 次
  9 7 5 3 2 1   → 逆序最坏，比较 12 次、移动 12 次
```

**我怎么检查对不对** ★ 最关键
- 没有直接相信注释里的数字，先 `python -c` 跑 `make_steps([5,2,9,1,7,3])` 打印最后一步的 `metric`，**实测是 `比较 8、移动 2`，与注释里的 `13 / 8` 对不上**；逆序组实测 `12 / 9`，注释写的是 `12 / 12`。
- 纸上重推 `5 2 9 1 7 3`：gap=3 轮结束后数组已是 `1 2 3 5 7 9`，gap=1 那轮每个元素只跟左边比 1 次就停 → 比较 = gap3 的 3 次 + gap1 的 5 次 = 8，移动 = 1+0+1 = 2；逆序组 gap3 后得 `3 2 1 9 7 5`，gap1 再移动 1+2+0+1+2=6，合计 3+6=9。**说明代码是对的、注释里的预期值才是错的。**
- 又用 0~12 长度、含负数的随机数组共 1000+ 组做模糊测试，断言：最终有序、每步快照长度不变且互相独立（不是共享同一个列表）、高亮角色合法、`line` 落在 C 代码行号范围内。

**发现的 AI 错误**
1. 文档里凭直觉写死"手算基准"，与实际计数不符（`13/8` vs 真实 `8/2`，`12/12` vs 真实 `12/9`）——AI 会把估的数当成本该对的数写进注释，害得验收时去改正确的代码。
2. 顺带发现我第一版校验脚本自身写错（`set(id(s.state))` 对 int 报 `TypeError`），以及把"移动过程中的快照必须等于原数组的一个排列"写成断言——希尔排序挪动阶段会短暂出现重复值（和归并回写阶段同理），这个断言本身是错的。

**后来怎么改的**

```python
# 改前（AI 凭估写死的基准）
  5 2 9 1 7 3   → gap 3/1，比较 13 次、移动 8 次
  9 7 5 3 2 1   → 逆序最坏，比较 12 次、移动 12 次

# 改后（先跑程序、再纸上推导，把结论当基准）
  5 2 9 1 7 3   → gap=3/1，比较 8 次、移动 2 次
                   （gap=3 后已变为 1 2 3 5 7 9，gap=1 每项只比 1 次即停）
  9 7 5 3 2 1   → 逆序，gap=3 后得 3 2 1 9 7 5，比较 12 次、移动 9 次
```

校验脚本也改成"最终有序 + 每步长度恒定 + 快照对象 id 互不相同 + 角色合法 + 行号在范围内"，重跑随机模糊测试全部通过。

**一句话教训**：AI 最会"把数字写得像真的"——注释里的手算基准不能照抄，要**先跑程序打印计数、再纸上独立推一遍**，两边对上才敢写；对不上时先怀疑注释、别急着改已经跑对的代码。

### 记录 A-02：让 AI 写顺序查找后端 sequential.py（真实案例）

**我想干什么**：照样板写顺序查找后端 `sequential.py`：`make_steps(arr, target)` 从左到右逐个比对，找到（或到头）即停，输出每一步的比对与累计计数。

**我发给 AI 的提示词**（角色 / 需求 / 约束 三段）
- 角色：你是 Python 后端工程师，只负责"算"，不碰界面。
- 需求：照 `algo_app/algorithms/bubble.py` 结构写 sequential.py；签名 `make_steps(arr, target)`；每步用 `state={"数组": list(a), "当前": i, "目标": target}` 这类 dict 快照（查找页不是排序，交接里允许用 dict），`highlights` 标当前正在比的下标为 compare、命中为 sorted；`metric={"比较": 已比次数}`；C_CODE 与行号常量对齐；docstring 附 3 组手算基准。
- 约束：只用标准库、禁止 import tkinter、中文注释、只改 `sequential.py` 一个文件。

**AI 给我的代码**（关键片段）

```python
def make_steps(arr, target):
    a = list(arr)
    steps = []
    comparisons = 0
    for i in range(len(a)):          # 遍历整个数组，不提前停
        comparisons += 1
        steps.append(Step(..., line=_L_FOR))
    if i == len(a) - 1 and a[i] != target:   # 靠"最后一个且不等"判断没找到
        steps.append(Step("没找到", ...))
    return steps
```

**我怎么检查对不对** ★ 最关键
- 手算基准：`arr=[5,2,9,1,7,3]` 查 `9` 应比 3 次就停（下标 2 命中）；查 `4`（不存在）应比满 6 次。
- 跑程序打印 `metric` 与步数：查 `9` 的步数里出现了下标 3~5 的比对 → **命中后没停，多比了 3 次**；查 `4` 时"没找到"的结论只在"最后一个元素不等"时才给出，`[ ]` 空数组或目标恰好在末尾时会走错分支。
- 逐句读解说，发现命中那一步的文案还写"继续往后看"——**画面和文字不同步**。

**发现的 AI 错误**
1. 找到目标后不 `break`，继续比完整数组——计数从 3 变 6，直接违反顺序查找"命中即停"的语义（也和"比较次数"验收口径冲突）。
2. 用"`i` 是否为最后一个且不等"来判断"未找到"，没有统一的 `found` 标志 → 空数组、末尾命中这种边界会误报。
3. 命中那步解说写成"还没找到，继续往后看"，与高亮成绿色的结果矛盾。

**后来怎么改的**

```python
# 改前：没有命中即停，靠末位猜测是否找到
for i in range(len(a)):
    comparisons += 1
    ...
if i == len(a) - 1 and a[i] != target:
    steps.append(Step("没找到", ...))

# 改后：显式 found 标志 + 命中立即 break，结尾统一给出结论
found = -1
for i in range(len(a)):
    comparisons += 1
    if a[i] == target:
        found = i
        steps.append(Step(f"a[{i}]={a[i]} 等于目标 {target}，找到了！下标为 {i}。",
                          highlights={i: "sorted"}, ...))
        break
    steps.append(Step(f"比较 a[{i}]={a[i]} 与 {target}：不相等，继续往后。",
                      highlights={i: "compare"}, ...))
if found == -1:
    steps.append(Step(f"比完整个数组都没找到 {target}，共比较 {comparisons} 次。", ...))
```

重跑：查 `9` → 比较 3 次、步数正确；查 `4` → 比较 6 次、给出"没找到"；空数组不报错。

**一句话教训**：AI 会写出"看起来在查找、实际在遍历"的代码——**提前终止条件一定要用显式标志位表达**，别用"末位+不等"这类隐式推断；解说文案要和"找到/没找到"的真实结果逐句对齐。

### 记录 A-03：让 AI 写二分查找后端 binary.py（真实案例）

**我想干什么**：照样板写二分查找后端 `binary.py`：`make_steps(arr, target)` 用 low/mid/high 折半，输出每次 mid 的判定与区间收缩，供查找页标三指针。

**我发给 AI 的提示词**（角色 / 需求 / 约束 三段）
- 角色：你是 Python 后端工程师，只负责"算"，不碰界面。
- 需求：照 `bubble.py` 结构写 binary.py；签名 `make_steps(arr, target)`；`state` 用 `{"数组":..., "low":..., "mid":..., "high":...}` 这类 dict，`highlights` 用 compare 标 mid、sorted 标已排除区间、pivot 可标目标区；`metric={"比较": 次数}`；C_CODE 用 `while (low <= high)` 与 `mid = low + (high - low) / 2`，行号常量对齐；docstring 附 3 组手算基准。
- 约束：只用标准库、禁止 import tkinter、中文注释、只改 `binary.py` 一个文件；注意交接第 8 节的高频坑。

**AI 给我的代码**（关键片段）

```python
while low < high:                    # 循环条件少了等号
    mid = (low + high) // 2
    if a[mid] == target:
        ...
    elif a[mid] < target:
        low = mid                    # 收缩写成 mid，未 +1
    else:
        high = mid                   # 收缩写成 mid，未 -1
```

**我怎么检查对不对** ★ 最关键
- 先按交接第 8 节的坑逐条对：**循环 `low < high`（漏了 =）**、**收缩写成 `mid` 而不是 `mid±1`** —— 这两条都在清单上。
- 手动推 `arr=[1,2,3,5,7,9]` 查一个不存在的 `4`：`mid=2`（值 3<4）→ `low=mid=2` → 下一轮 `low=2 < high=5`，`mid=2`（还是 3<4）→ `low=2` **原地打转，死循环**。
- 索性写成无窗口测试跑超时保护：给 1000 步上限，果然在 `[1,2,3,5,7,9]` 查 `4` 时**耗尽步数**，复现了死循环。
- 还提醒自己：**二分要求数组有序**——输入没排序时不能假装能查，要在开头检查/提示。

**发现的 AI 错误**
1. 循环条件 `low < high` 漏等号 → 区间只剩一个元素时直接跳过，可能漏掉正确命中。
2. 收缩写 `low = mid` / `high = mid` 而不是 `mid±1` → 经典死循环（交接第 8 节明确点名的坑）。
3. 用 `(low + high) // 2`，大下标理论上溢出（C 里 `int` 会）、也没体现"中点计算"的防御写法 `low + (high - low) // 2`。
4. 不检查输入是否有序，对无序数组给出错误结论。

**后来怎么改的**

```python
# 改前
while low < high:
    mid = (low + high) // 2
    ...
    elif a[mid] < target:
        low = mid
    else:
        high = mid

# 改后
if a != sorted(a):
    return [Step("二分查找要求数组有序，请先把输入排好序再查找。", ...)]
while low <= high:                       # 补上等号
    mid = low + (high - low) // 2        # 中点防御写法
    comparisons += 1
    if a[mid] == target:
        steps.append(Step(f"命中 a[{mid}]={target}，下标 {mid}。", highlights={mid: "sorted"}, ...))
        break
    elif a[mid] < target:
        steps.append(Step(f"a[{mid}]={a[mid]} < {target}，目标在右半区，low 移到 {mid + 1}。",
                          highlights={mid: "compare"}, ...))
        low = mid + 1                    # 收缩必须 ±1
    else:
        steps.append(Step(f"a[{mid}]={a[mid]} > {target}，目标在左半区，high 移到 {mid - 1}。",
                          highlights={mid: "compare"}, ...))
        high = mid - 1
else:                                     # while 正常结束（没 break）= 未找到
    steps.append(Step(f"low({low}) > high({high})，区间为空，没找到 {target}，共比较 {comparisons} 次。", ...))
```

重跑：`[1,2,3,5,7,9]` 查 `9`（比较 3 次、命中）、查 `4`（比较 3 次、正常结束"没找到"，**不再死循环**）、无序输入给出提示不报错。

**一句话教训**：二分是 AI 最爱翻车的地方——`low <= high` 和 `mid±1` 这两处一个字都不能少；**写一个带步数上限的测试，死循环才会现形**（光看代码很难发现"原地打转"）。

---

## 组员 B

### 记录 B-01：（待填，模板同组员 A）

### 记录 B-02：（待填）

### 记录 B-03：（待填）

---

## 组员 C

### 记录 C-01：让 AI 写选择排序后端 selection.py（真实案例）

**我想干什么**：照组长的冒泡样板（`algorithms/bubble.py`）写选择排序后端 `selection.py`：`make_steps(arr)` 返回每一步（谁和谁比、谁和谁换、计数累计），并用 3 组手算数据验证计数。

**我发给 AI 的提示词**（角色 / 需求 / 约束 三段）
- 角色：你是 Python 后端工程师，只写"算"的部分，不碰界面。
- 需求：照 `algo_app/algorithms/bubble.py` 的结构写 selection.py：docstring 含看点和 3 组手算基准；C_CODE + 行号常量；make_steps 返回 list[Step]，每步带中文解说 text、列表快照 state、highlights（只用 compare/swap/sorted/pivot 四个角色）、累计 metric、对应 C 代码行号 line。
- 约束：只用标准库、禁止 import tkinter、中文注释、只改 selection.py 一个文件。

**AI 给我的代码**（关键片段）

```python
steps.append(Step(
    f"第 {i + 1} 轮：在位置 {i} ~ {n - 1} 里找最小。"
    f"先假设 a[{i}]={a[i]} 是当前最小（紫色）。"
    + (f"左边位置 0 ~ {i - 1} 已排好（绿色），不再参与。" if i else "。"),
    ...
```

**我怎么检查对不对** ★ 最关键
- 手算 3 组基准（`5 2 9 1 7 3`→比较15/交换2；已排序→15/0；逆序→15/3），跑程序核对计数——**全部对上**。
- 但老师的要求是"每一步都对"，不只计数：我把每一步的解说文本逐句打印出来读，**读到第 1 轮开头时发现"（紫色）。。"——句号出现两次**，读起来是病句，上课演示会当场露馅。

**发现的 AI 错误**
1. 拼解说文本的 f-string 里，公共段已带句号"。"，条件段 else 分支又拼了一个"。"，第 1 轮（i=0）就变成"。。"双句号。
2. （同一个会话）AI 写验证脚本时把 `gcd.make_steps` 当成 1 个参数调用，一运行就 `TypeError: make_steps() missing 1 required positional argument: 'b'`——传参没按函数签名来。

**后来怎么改的**

```python
# 改前：句号同时写在公共段和条件段里
f"先假设 a[{i}]={a[i]} 是当前最小（紫色）。"
+ (f"左边位置 0 ~ {i - 1} 已排好（绿色），不再参与。" if i else "。")

# 改后：句号只留一处，条件段只管追加后半句
f"先假设 a[{i}]={a[i]} 是当前最小（紫色）"
+ (f"；左边位置 0 ~ {i - 1} 已排好（绿色），不再参与。" if i else "。")
```

验证脚本按真实签名 `gcd.make_steps(1071, 462)` 传入两个参数，重跑通过。

**一句话教训**：f-string 拼中文句子时，标点符号不要同时放在公共段和条件分支里，宁可整句写完再拼；验证不能只看"计数对不对"，解说文本要**逐句读出声**——AI 最擅长把数字算对，也最容易在没人读的地方留下病句。

### 记录 C-02：（待填）

### 记录 C-03：（待填）

---

## 组员 D

### 记录 D-01：（待填，模板同组员 A）

### 记录 D-02：（待填）

### 记录 D-03：（待填）