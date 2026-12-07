# 打包说明（组长专用，组员无需阅读）

> 状态：**配置已就绪，尚未执行**。按分工方案，真实打包放在第 3 周；
> 但下面的"空壳验证"建议第 1 周就做一次 —— Python 3.14 太新，PyInstaller 适配成败决定后两周节奏。
> 红线：`build/`、`dist/`、`*.exe` 永不进 git（.gitignore 已排除）；本 spec 文件必须进 git。

## 1. 空壳验证（第 1 周，10 分钟，成败定节奏）

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip pyinstaller
echo print("ok") > hello.py
pyinstaller --noconsole --onefile hello.py
dist\hello.exe
```

能运行即通关，删掉 hello.py 与本次 build/dist 即可。失败则按 §4 降级。

## 2. 正式打包（第 3 周，13 页齐了之后）

```bash
.venv\Scripts\activate
pyinstaller packaging/AlgoViz.spec
dist\AlgoViz.exe
```

spec 要点（已写好，一般不用动）：
- 入口 `algo_app/__main__.py`，`pathex` 指向仓库根，保证 `algo_app` 包被找到。
- `hiddenimports=collect_submodules("algo_app")`：主窗口用 importlib 懒加载页面，
  静态分析扫不到，必须显式收集；组员新页面合并后自动包含。
- `datas` 带 `docs/images`；新增资源目录时在 spec 的 datas 里加一行。
- `console=False` + `upx=False`：无控制台（报错走 error.log + 弹窗），不压缩（降低杀软误报）。

### 打包后自测清单（打完立刻做）

- [ ] 双击 exe 能开窗（首启 2~5 秒属正常）
- [ ] 13 页菜单能切换，已接入页面能播放/单步/回退/倍速
- [ ] 冒泡页计数正确（5 2 9 1 7 3 → 比较 14 / 交换 8）
- [ ] 故意造一个错（如临时改坏某页面）确认 error.log 生成在 exe 旁边
- [ ] **拷到别人电脑（无 Python 环境）双击能跑** —— 不满足不算打包完成

## 3. 运行期坑与应对

| 坑 | 应对 |
| --- | --- |
| 资源路径 FileNotFoundError | 全项目已统一走 `core/paths.py`（`sys._MEIPASS` 兼容）；新代码禁止裸相对路径 |
| SmartScreen"已保护你的电脑" | 无法签名。演示提前 30 分钟实机跑一次点"仍要运行"；README 注明属正常 |
| 首启慢 2~5 秒 | README 注明；U 盘另备 onedir 版（启动快）兜底 |
| 无控制台报错看不见 | 顶层与页面回调均有兜底：traceback 写 exe 旁的 error.log 并弹窗 |
| 杀软隔离 exe | U 盘三件套：onefile + onedir + 源码（绿色版见 §4） |

## 4. 失败降级预案（按顺序）

1. **Python 3.12 打包机**：另装一个 3.12 专用于打包（开发照常 3.14）。
   代码只用标准库且语法保守，3.12 可直接运行与打包。
2. **终极兜底（100% 稳，零打包工具）**：下载 Python 官方 `embeddable-amd64.zip`，
   解压后放入仓库源码 + 一个 `run.bat`，整体打 zip 交"绿色版文件夹"。
   同样满足"可运行的桌面程序"，只是不是单 exe。
3. onedir 版：`pyinstaller --onedir --noconsole --name AlgoViz algo_app/__main__.py`，
   出文件夹不出单文件，排查依赖缺失最直观。

## 5. 发布（Releases，不是 git）

1. 打包自测通过后：`git tag v1.0.0 && git push origin v1.0.0`
2. 把 `dist/AlgoViz.exe` 打成 `AlgoViz-1.0.0-win64.zip`（**打 zip，不直传裸 exe**）
3. GitHub 仓库 → Releases → Draft a new release → 选 tag → 上传 zip → 发布
4. README 补下载链接；U 盘另存一份
5. 汇报口径："源码进 Git、二进制走发行版，避免仓库膨胀与二进制不可合并问题。"

不开 Git LFS（对本作业只有复杂度没有收益）。