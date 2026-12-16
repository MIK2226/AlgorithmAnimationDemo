# 计算机基础算法可视化演示台（AlgorithmAnimationDemo）

> **全组统一 Python 版本：3.14**（3.12 及以上均可运行；Tkinter 为 Python 自带，**无需安装任何第三方包**）

一个 Windows 桌面小程序：双击打开，内含 **13 个 C 语言经典算法**的逐步可视化演示页面
（排序 7 + 查找 4 + 数值递归 2）。每一步都有画面变化 + 一句中文解说 + 指标计数，
右侧同步高亮该算法的 C 语言源码行。

> **当前进度（2026-12-16）**：程序框架、冒泡排序样板页与 UI 升级已合入 `main`（PR #1）；归并、快速、堆排序三个后端已完成，三页前端待组员 B 接入；其余页面开发中。

<!-- TODO(组长/B)：项目主界面截图，放 docs/images/main_window.png -->
![主界面截图（待补）](docs/images/main_window.png)

## 运行方式

### 方式一：源码运行（组员日常开发用）

```bash
git clone https://github.com/MIK2226/AlgorithmAnimationDemo.git
cd AlgorithmAnimationDemo
python -m algo_app
```

也可以直接双击仓库根目录的 `run.bat`。

### 方式二：发行版 exe（课堂演示用，待发布）

<!-- TODO(组长)：W3 打包后补 Releases 下载链接 -->
从仓库 Releases 页面下载 `AlgoViz-x.y.z-win64.zip`，解压后双击 exe。
首次启动约需 2~5 秒；若 Windows 提示"已保护你的电脑"，点"仍要运行"即可（未签名程序属正常现象）。

## 算法覆盖（13 页）

| # | 页面 | 分类 | 后端（算） | 前端（画） | 状态 |
| --- | --- | --- | --- | --- | --- |
| 1 | 冒泡排序（样板页） | 排序 | 组长 | 组长 | 已完成（可运行） |
| 2 | 选择排序 | 排序 | 组员 C | 组员 B | 未开始 |
| 3 | 插入排序 | 排序 | 组员 C | 组员 B | 未开始 |
| 4 | 希尔排序 | 排序 | 组员 A | 组员 B | 未开始 |
| 5 | 归并排序 | 排序 | 组长 | 组员 B | 后端已完成，待前端 |
| 6 | 快速排序 | 排序 | 组长 | 组员 B | 后端已完成，待前端 |
| 7 | 堆排序 | 排序 | 组长 | 组员 B | 后端已完成，待前端 |
| 8 | 顺序查找 | 查找 | 组员 A | 组员 D | 未开始 |
| 9 | 二分查找 | 查找 | 组员 A | 组员 D | 未开始 |
| 10 | 插值查找 | 查找 | 组员 A | 组员 D | 未开始 |
| 11 | 分块查找 | 查找 | 组员 A | 组员 D | 未开始 |
| 12 | 辗转相除求最大公约数 | 数值 | 组员 C | 组员 D | 未开始 |
| 13 | 埃氏筛法求素数 | 数值 | 组员 C | 组员 D | 未开始 |

<!-- TODO(组员B)：每页完成后补一张高清截图（单图 <500 KB），存 docs/images/ -->

## 目录结构

```
algo_app/
├── algorithms/   # 代码端：给数字，返回一串"步骤"（不碰界面）
├── views/        # 界面端：把"步骤"一格一格画出来（不做计算）
├── core/         # 组长维护：步骤格式、播放控制、资源路径（组员禁改）
├── app.py        # 主窗口 + 左侧页面菜单
└── config.py     # 公共常量：默认速度、配色（组员禁改）
docs/             # 全部文档（上手、Git 流程、测试、AI 记录、需求设计）
packaging/        # PyInstaller 打包配置（只有组长使用）
```

## 文档导航

- [交接说明（组员与 AI 共读）](交接.md)
- [分工方案（分工与验收权威口径）](分工方案.md)
- [上手 6 步（组员必读）](docs/SETUP.md)
- [Git 工作流与三条纪律](docs/GIT_WORKFLOW.md)
- [需求与设计文档](docs/Project_Requirements_and_Design.md)
- [AI 使用记录](docs/AI_Prompts_Log.md)
- [测试记录](docs/TESTING.md)
- [冲突解决记录](docs/CONFLICT_RESOLUTION.md)
- [打包说明（组长专用）](docs/PACKAGING.md)

## 贡献者

<!-- TODO(组长)：确认是否公开姓名/学号后填全 -->

| 成员 | 姓名/学号 | 角色 | 负责文件 |
| --- | --- | --- | --- |
| 组长 | MIK2226（待补） | 框架 + 冒泡/归并/快排/堆后端 + 打包 | core/、app.py、views/base_view.py 等框架文件、algorithms/{bubble,merge,quick,heap}.py、打包配置 |
| 组员 A | 待补 | 后端 | 希尔 + 4 个查找算法文件 |
| 组员 B | 待补 | 前端 | 6 个排序页面 + README 截图 |
| 组员 C | 待补 | 后端 | 选择/插入/辗转相除/筛法算法文件 |
| 组员 D | 待补 | 前端 + 测试 | 4 查找页 + 2 数值页 + TESTING.md |

## 开源协议

本项目采用 [MIT 协议](LICENSE)。

> 惯例说明：**源码进 Git、二进制走 Releases**，exe 与 build/、dist/ 永不入库（见 `.gitignore`）。