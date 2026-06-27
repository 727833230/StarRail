# module/worker_thread.py

from PySide6.QtCore import QThread, Signal
import sys


class TaskWorker(QThread):
    log_signal = Signal(str)
    finished_signal = Signal(bool)

    def __init__(self, task_manager):
        super().__init__()
        self.task_manager = task_manager

    def run(self):
        """执行任务（在子线程中运行）"""
        old_stdout = sys.stdout
        old_stderr = sys.stderr

        try:
            # 自定义输出捕获
            class OutputCapture:
                def __init__(self, worker, signal):
                    self.worker = worker
                    self.signal = signal

                def write(self, text):
                    if text and text.strip():
                        # 发送信号到 UI 日志框
                        self.signal.emit(text.strip())
                        # 同时写入日志窗口
                        try:
                            from module.logger import append_log
                            append_log(text.strip())
                        except:
                            pass

                def flush(self):
                    pass

            capture = OutputCapture(self, self.log_signal)
            sys.stdout = capture
            sys.stderr = capture

            success = self.task_manager.execute_tasks()
            self.finished_signal.emit(bool(success))
        except Exception as e:
            self.log_signal.emit(f"任务执行出错: {e}")
            self.finished_signal.emit(False)
        finally:
            sys.stdout = old_stdout
            sys.stderr = old_stderr

    def request_stop(self, reason="用户请求停止"):
        """请求停止当前任务执行"""
        try:
            self.task_manager.request_stop(reason)
        except Exception:
            pass