# 步骤格式：全项目统一的"一步"长什么样。
# 后端（algorithms/）只负责产出一串 Step；前端（views/）只负责把 Step 画出来。
# 本文件不许 import tkinter —— 逻辑层与界面层严格分离。

from dataclasses import dataclass, field


@dataclass
class Step:
    """一步演示 = 一句解说 + 当时的数据 + 谁要高亮 + 计数 + C 代码行号。

    字段说明（后端同学照冒泡样板填就行）：
    - text:       这一步在干嘛，一句中文，比如"因为 9 比 1 大，所以交换"。
    - state:      这一步结束后数据的样子。排序页传列表快照（务必 list(arr) 拷贝，
                  不要直接传 arr 本身，否则所有步骤会共享同一份数据全变一样）。
                  查找/数值页可以传字典，装 low/mid/high 等自己需要的内容。
    - highlights: {下标: 角色} 字典。角色只能用下面 4 个词：
                  "compare"（黄，正在比较）、"swap"（红，正在交换/移动）、
                  "sorted"（绿，已排好/已确定）、"pivot"（紫，基准等特殊标记）。
                  颜色本身不用管，前端会按角色统一上色。
    - metric:     计数字典，填"累计值"，比如 {"比较": 7, "交换": 3}。
                  每一步都带上到当前为止的总数，前端直接显示，不用自己加。
    - line:       这一步对应右侧 C 代码的第几行（从 1 开始数）。没有就填 None。
    - delay:      可选。这一步单独停留多少毫秒（覆盖全局默认速度）。
                  比如"交换"想让观众多看一眼就填 900；不填就按默认节奏走。
    """

    text: str
    state: object = None
    highlights: dict = field(default_factory=dict)
    metric: dict = field(default_factory=dict)
    line: int | None = None
    delay: int | None = None


# 角色名 → config 里的颜色常量名，前端画图时按这个对照上色。
# 后端只写角色名，永远不要自己写颜色代码。
ROLES = ("compare", "swap", "sorted", "pivot")