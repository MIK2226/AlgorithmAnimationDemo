# 主窗口：左侧 13 页菜单 + 右侧页面容器。组长维护，组员禁改。
# 页面注册表 PAGES 是唯一登记处：组员的页面文件放进 views/ 后，
# 菜单点击时自动懒加载；文件还没交上来就显示占位页（后端已完成的三页显示"后端已就绪"）。

import importlib
import tkinter as tk
import traceback
from tkinter import messagebox, ttk

from algo_app import config
from algo_app.core import paths
from algo_app.views.widgets import apply_style

# 13 页注册表。module/cls 命名全组统一：views/xxx_view.py 里的 XxxView 类。
PAGES = [
    # ---- 排序 7 ----
    {"key": "bubble",        "name": "冒泡排序（样板）", "group": "排序", "module": "algo_app.views.bubble_view",        "cls": "BubbleView",        "backend": "组长",  "view": "组长"},
    {"key": "selection",     "name": "选择排序",         "group": "排序", "module": "algo_app.views.selection_view",     "cls": "SelectionView",     "backend": "组员C", "view": "组员B"},
    {"key": "insertion",     "name": "插入排序",         "group": "排序", "module": "algo_app.views.insertion_view",     "cls": "InsertionView",     "backend": "组员C", "view": "组员B"},
    {"key": "shell",         "name": "希尔排序",         "group": "排序", "module": "algo_app.views.shell_view",         "cls": "ShellView",         "backend": "组员A", "view": "组员B"},
    {"key": "merge",         "name": "归并排序",         "group": "排序", "module": "algo_app.views.merge_view",         "cls": "MergeView",         "backend": "组长",  "view": "组员B"},
    {"key": "quick",         "name": "快速排序",         "group": "排序", "module": "algo_app.views.quick_view",         "cls": "QuickView",         "backend": "组长",  "view": "组员B"},
    {"key": "heap",          "name": "堆排序",           "group": "排序", "module": "algo_app.views.heap_view",          "cls": "HeapView",          "backend": "组长",  "view": "组员B"},
    # ---- 查找 4 ----
    {"key": "sequential",    "name": "顺序查找",         "group": "查找", "module": "algo_app.views.sequential_view",    "cls": "SequentialView",    "backend": "组员A", "view": "组员D"},
    {"key": "binary",        "name": "二分查找",         "group": "查找", "module": "algo_app.views.binary_view",        "cls": "BinaryView",        "backend": "组员A", "view": "组员D"},
    {"key": "interpolation", "name": "插值查找",         "group": "查找", "module": "algo_app.views.interpolation_view", "cls": "InterpolationView", "backend": "组员A", "view": "组员D"},
    {"key": "block",         "name": "分块查找",         "group": "查找", "module": "algo_app.views.block_view",         "cls": "BlockView",         "backend": "组员A", "view": "组员D"},
    # ---- 数值递归 2 ----
    {"key": "gcd",           "name": "辗转相除求公约数", "group": "数值", "module": "algo_app.views.gcd_view",           "cls": "GcdView",           "backend": "组员C", "view": "组员D"},
    {"key": "sieve",         "name": "埃氏筛法求素数",   "group": "数值", "module": "algo_app.views.sieve_view",         "cls": "SieveView",         "backend": "组员C", "view": "组员D"},
]

# 后端步骤生成器已完成、仍在等前端页面文件的页面。
# 菜单项早就登记在 PAGES 里；这里只决定占位页显示"建设中"还是"后端已就绪"。
BACKEND_READY = {"bubble", "merge", "quick", "heap"}


class AlgoVizApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(config.APP_NAME)
        self.geometry("1120x700")
        self.minsize(900, 560)
        apply_style(self)
        # 页面回调里抛异常时：写日志 + 弹窗，而不是无控制台秒退（打包后的保命符）
        self.report_callback_exception = self._on_callback_error

        left = ttk.Frame(self, padding=(8, 8, 4, 8))
        left.pack(side="left", fill="y")
        ttk.Label(left, text="演示页面", font=("Microsoft YaHei", 11, "bold")).pack(anchor="w", pady=(0, 6))
        self.tree = ttk.Treeview(left, show="tree", selectmode="browse", height=20)
        self.tree.pack(fill="y", expand=True)
        self.tree.tag_configure("group", font=("Microsoft YaHei", 10, "bold"))
        self.tree.tag_configure("page", font=("Microsoft YaHei", 10))

        groups: dict[str, str] = {}
        for page in PAGES:
            g = page["group"]
            if g not in groups:
                groups[g] = self.tree.insert("", "end", iid=f"grp_{g}", text=g, open=True, tags=("group",))
            self.tree.insert(groups[g], "end", iid=page["key"], text=page["name"], tags=("page",))
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        self.container = ttk.Frame(self)
        self.container.pack(side="right", fill="both", expand=True)
        self._current: ttk.Frame | None = None
        self._current_key: str | None = None

        self.tree.selection_set("bubble")
        self.tree.focus("bubble")

    # ---- 菜单切换 ----
    def _on_select(self, _event) -> None:
        sel = self.tree.selection()
        if not sel:
            return
        key = sel[0]
        if key.startswith("grp_") or key == self._current_key:
            return
        page = next(p for p in PAGES if p["key"] == key)
        if self._current is not None:
            self._current.destroy()
            self._current = None
        self._current_key = key
        self._current = self._make_page(page)
        self._current.pack(fill="both", expand=True)

    def _make_page(self, page: dict) -> ttk.Frame:
        try:
            module = importlib.import_module(page["module"])
            view_cls = getattr(module, page["cls"])
            return view_cls(self.container)
        except ModuleNotFoundError as exc:
            if exc.name == page["module"]:
                return self._placeholder(page)
            return self._error_page(page, exc)   # 页面文件存在但它 import 的东西缺失
        except Exception as exc:
            return self._error_page(page, exc)

    def _placeholder(self, page: dict) -> ttk.Frame:
        backend_ready = page["key"] in BACKEND_READY
        frame = ttk.Frame(self.container, padding=40)
        ttk.Label(frame, text="后端已就绪" if backend_ready else "建设中",
                  font=("Microsoft YaHei", 22, "bold")).pack(pady=(60, 12))
        ttk.Label(frame, text=f"「{page['name']}」还没接进来", font=("Microsoft YaHei", 12)).pack()
        ttk.Label(frame, text=f"算：{page['backend']}    画：{page['view']}",
                  font=("Microsoft YaHei", 11)).pack(pady=8)
        if backend_ready:
            ttk.Label(frame, text=f"后端步骤生成器已入库；等待{page['view']}补前端页面，文件到位后菜单会自动亮起",
                      foreground=config.COLOR_SORTED).pack(pady=4)
        ttk.Label(frame, text=f"等待文件：{page['module'].replace('.', '/')}.py（类 {page['cls']}）",
                  foreground="#888888").pack()
        ttk.Label(frame, text="照 views/bubble_view.py 样板完成后，这里会自动亮起",
                  foreground="#888888").pack(pady=4)
        return frame

    def _error_page(self, page: dict, exc: Exception) -> ttk.Frame:
        detail = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))
        _append_error_log(f"[页面加载失败] {page['key']}\n{detail}")
        frame = ttk.Frame(self.container, padding=20)
        ttk.Label(frame, text=f"「{page['name']}」加载出错", font=("Microsoft YaHei", 14, "bold"),
                  foreground=config.COLOR_SWAP).pack(anchor="w")
        ttk.Label(frame, text="把下面的报错截图发给 AI 或组长（已同步写入 error.log）").pack(anchor="w", pady=4)
        text = tk.Text(frame, wrap="none", font=("Consolas", 10))
        text.insert("1.0", detail)
        text.configure(state="disabled")
        text.pack(fill="both", expand=True)
        return frame

    def _on_callback_error(self, exc_type, exc, tb) -> None:
        detail = "".join(traceback.format_exception(exc_type, exc, tb))
        _append_error_log(f"[运行出错]\n{detail}")
        messagebox.showerror("程序出错", f"{exc_type.__name__}: {exc}\n\n详情已写入 error.log，\n截图发给 AI 或组长。")


def _append_error_log(content: str) -> None:
    try:
        with open(paths.error_log_path(), "a", encoding="utf-8") as f:
            f.write(content + "\n")
    except OSError:
        pass   # 日志写不进去也不能再把程序砸了


def main() -> None:
    AlgoVizApp().mainloop()