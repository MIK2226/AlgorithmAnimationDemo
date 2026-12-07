# Git 工作流与三条纪律（全组必读）

仓库：https://github.com/MIK2226/AlgorithmAnimationDemo
分支模型：`main`（只由组长合并）+ 每人一条 `feature/<名字>`（组长统一创建）。

## 三条纪律

1. **只改自己名下的文件**（清单见 交接.md 第 3 节）。`core/`、`config.py`、`app.py`、`base_view.py`、别人的文件一律不碰；有需求找组长提。
2. **只在自己的 feature 分支干活**。不切分支、不强推（`push -f`）、不手动合并别人的东西 —— 合并是组长的事。
3. **每完成一小步就提交 + 发 PR**，不攒到最后。卡住先问 AI，再问组长，别硬扛。

## 分支与保护

- `main` 已设/将设分支保护：禁止直推、禁止强推，必须走 PR 由组长合并。
- `-f` 强推只允许出现在**自己的 feature 分支**（冲突演示时由组长操作）。
- 第 3 周起组长每次合并后打 tag（如 `v0.3-merged`），保证随时有"确定能跑"的回退点。

## Commit 写法（一行、动词开头、说清改了啥）

```
docs(requirements): 补充快速排序可视化方案的分区示意
feat(quicksort): 完成分区步骤列表与递归栈深度统计
fix(binary-search): 修正 AI 把 high = mid 写成边界收缩（应 mid-1，原代码死循环）
style(sorting-view): 柱子配色改为蓝黄双色，交换时闪红
test: 增加已排序数组触发快排最坏情况的验算记录
chore: 更新 README 运行步骤截图
```

`fix(...)` 里写"修正 AI 的某错"的记录最值钱，每人至少一条真实的。

## PR 流程（GitHub 网页点按钮，零命令行）

1. 本地提交并同步后，打开仓库网页 → 点「Compare & pull request」。
2. 标题写清这次干了什么；描述里写：改了哪个文件、怎么验证的（跑了什么输入、结果对不对）。
3. 组长 Review：通过则合并；打回则按意见改完再提交，同一 PR 自动更新。
4. **每人至少 1 次 PR，其中至少 1 次经历"打回 → 改好 → 合并"**（评分点，别怕被打回）。

## exe 与二进制规则（30 分的命门）

- `build/`、`dist/`、`*.exe`、`error.log` 永不进 git（`.gitignore` 已写死，不要删改）。
- exe 走 GitHub **Releases**：打 zip 上传，README 贴链接。源码进 Git、二进制走发行版。
- `packaging/AlgoViz.spec` 是文本配置，**要**进 git。
- 不开 Git LFS。

## 依赖规则

- 全组统一 Python 3.14（3.12+ 可运行），README 第一行已标注。
- Tkinter 自带，**一个包都不用装**。`requirements.txt` 保持为空；
  真要加任何第三方库，必须走 PR 改 `requirements.txt` 并由组长合并 —— 默认答案是不加。

## 每周作业痕迹自查（老师按这个给分）

- [ ] 本周有提交，且分散在多天（总量每人 ≥8 次）
- [ ] 本周有 PR 活动（发起 / 按意见修改 / 被合并）
- [ ] AI 对话有新记录进 `AI_Prompts_Log.md`（每人共 3 段，含抓错修正）