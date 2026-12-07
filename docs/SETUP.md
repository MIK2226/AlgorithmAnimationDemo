# 上手 6 步（组员必读，照做即可）

> 目标：自己电脑上跑出程序窗口，截图发群打卡。全程不需要装任何第三方 Python 包。
> **当前状态：仓库合作者邀请还在申请中。** 第 1~3 步现在就能做；第 4 步等组长通知"邀请已发"后再做。

## 第 1 步：装 Python

1. 打开 https://www.python.org/downloads/ 下载 Python 3.14（3.12 以上都行）。
2. 安装第一屏**务必勾选 `Add python.exe to PATH`**（90% 的人卡在这一步），然后 Install Now。
3. 验证：按 `Win + R` 输入 `cmd` 回车，在黑窗口里输入：

```bash
python --version
```

显示 `Python 3.14.x` 即成功。若提示"不是内部或外部命令"，重装并勾上 PATH。

## 第 2 步：装 Git 和 VS Code

- Git：https://git-scm.com/download/win 下载，安装一路"下一步"即可。
- VS Code：https://code.visualstudio.com/ 下载安装，打开后装两个扩展（左侧方块图标搜索）：
  `Chinese (Simplified)` 中文包、`Python`。

## 第 3 步：Git 图形界面

不用学命令行。VS Code 左侧的"源代码管理"图标 + GitHub 网页按钮，够完成全部提交操作。

## 第 4 步：拿到仓库（等组长通知邀请已发）

1. 注册 GitHub 账号，把用户名发给组长；组长在仓库 Settings → Collaborators 发邀请。
2. 邮箱或 GitHub 通知里接受邀请。
3. VS Code 按 `Ctrl + Shift + P` → 输入 `Git: Clone` → 粘贴：
   `https://github.com/MIK2226/AlgorithmAnimationDemo.git`
4. 选一个**没有中文、没有空格**的文件夹存放（例如 `E:\projects\`）。路径带中文会让后续运行和打包一起翻车。

## 第 5 步：跑出窗口，截图打卡

VS Code 打开克隆下来的文件夹，按 `` Ctrl + ` `` 打开终端，输入：

```bash
python -m algo_app
```

看到主窗口（左侧 13 页菜单，点"冒泡排序"能播放动画）就成功了。
**截图发群里打卡** —— 这是第 0 步的完成标志。

## 第 6 步：改一行字，再看一眼窗口

目的只是不怕改代码。例如打开 `algo_app/views/bubble_view.py`，把 `title = "冒泡排序"` 改成 `"冒泡排序（某某改过）"`，保存后重新运行第 5 步命令，窗口标题变了即成功。**改完撤销这个改动，不要提交它。**

---

## 附：提交三步卡片（VS Code 图形界面，不用记命令）

前提：组长已建好并告知各自的 `feature/<名字>` 分支，且本地已切到该分支（组长会协助确认，之后永远不要切走）。

```
① 左侧"源代码管理"图标 → 点文件旁的 ＋ 号（暂存更改）
② 上方输入框写一句话（如 feat(binary): 完成二分查找步骤生成）→ 点 ✓ 提交
③ 点「同步 / Sync」→ 打开 GitHub 网页确认文件上去了 → 点「Compare & pull request」发起 PR
```

## 常见坑速查

| 现象 | 原因与解法 |
| --- | --- |
| `python` 不是内部或外部命令 | 安装时没勾 PATH，重装勾上；或改用 `py -m algo_app` |
| 窗口一闪就没了 | 在终端里运行命令看报错，截图发群或发 AI |
| clone 很慢 / 失败 | 网络问题，换个时间重试；不要开加速器全局模式 |
| 想改 core/ 或别人的文件 | 停手，找组长（纪律见 交接.md 第 6 节） |
| 不知道文件放哪 | 只改自己名下的文件，清单见 交接.md 第 3 节 |