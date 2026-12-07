# 入口：python -m algo_app
# 顶层兜底：启动失败时把 traceback 写进 error.log 并弹窗（打包成无控制台 exe 后靠它保命）

import traceback


def _run() -> None:
    from algo_app.app import main
    main()


if __name__ == "__main__":
    try:
        _run()
    except Exception:
        detail = traceback.format_exc()
        try:
            from algo_app.core import paths
            with open(paths.error_log_path(), "a", encoding="utf-8") as f:
                f.write("[启动失败]\n" + detail + "\n")
        except Exception:
            pass
        try:
            import tkinter as tk
            from tkinter import messagebox
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("启动失败", detail[-1500:])
            root.destroy()
        except Exception:
            print(detail)