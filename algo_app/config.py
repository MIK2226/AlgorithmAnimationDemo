# 公共常量：全组共用，组员禁改（要改先找组长提 PR）
# 说明：SPEED_MS 只是"默认节奏"。每个步骤可以自带 delay 字段覆盖它，
#       播放条上还有倍速滑块 —— 所以不同算法不需要抢着改这一个数。

APP_NAME = "计算机基础算法可视化演示台"

# 动画默认每步间隔（毫秒）。数值越大越慢。
SPEED_MS = 600

# 播放条倍速滑块的可选档位（1.0 = 原速）
SPEED_SCALES = (0.5, 1.0, 2.0, 4.0)

# ---- 统一配色（全组页面必须用这套颜色，含义全项目一致）----
COLOR_DEFAULT = "#4a90d9"   # 普通状态：蓝
COLOR_COMPARE = "#f5c542"   # 正在比较：黄
COLOR_SWAP = "#e5484d"      # 正在交换/移动：红
COLOR_SORTED = "#46a758"    # 已排好/已确定：绿
COLOR_PIVOT = "#8e4ec6"     # 基准/特殊标记：紫（快排等页面用）
COLOR_TEXT = "#222222"      # 画布上的文字
COLOR_BG = "#ffffff"        # 画布背景
COLOR_CODE_HL = "#fff3bf"   # C 代码当前行的高亮底色

# ---- UI 主题（浅色底 + 蓝色主色，圆角按钮用）----
PAGE_BG = "#f3f5f9"         # 窗口/面板底色
PANEL_BG = "#ffffff"        # 卡片白
ACCENT = "#3b82f6"          # 主色：蓝
ACCENT_HOVER = "#5c9dff"    # 主色按钮悬停
ACCENT_PRESS = "#2f6fe0"    # 主色按钮按下
TEXT_MAIN = "#1f2937"       # 正文深色
MUTED = "#6b7280"           # 次要文字
BORDER = "#dfe4ec"          # 边框/分隔
BTN_BG = "#ffffff"          # 普通按钮底
BTN_HOVER = "#eef2f7"       # 普通按钮悬停
BTN_PRESS = "#e2e8f0"       # 普通按钮按下
BTN_DISABLED_BG = "#e9edf2" # 禁用底
BTN_DISABLED_FG = "#a0a8b4" # 禁用字
CORNER_R = 10               # 按钮圆角半径