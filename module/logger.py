# module/logger.py

import time
import threading
import pygetwindow as gw
import win32gui
import win32con
from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout, QTextEdit
from PySide6.QtCore import Qt, Signal, QObject
from PySide6.QtGui import QFont

# 全局变量
_log_window = None
_log_bridge = None
_monitor_thread = None
_stop_monitor = False
_app = None
_on_stop_callback = None
_log_hwnd = None


class LogBridge(QObject):
    """日志跨线程桥接"""
    append_signal = Signal(str)


class LogWindow(QWidget):
    """日志窗口（完全透明，无边框，置顶）"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("运行日志")
        self.setFixedSize(500, 400)

        screen = QApplication.primaryScreen().geometry()
        self.move(0, screen.height() - self.height())

        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.setStyleSheet("""
            QWidget {
                background-color: rgba(0, 0, 0, 160);
            }
            QTextEdit {
                background-color: transparent;
                color: #00ffff;
                font-family: "Microsoft YaHei UI", "宋体";
                font-size: 13px;
                border: none;
            }
        """)

        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(0)

        self.text_edit = QTextEdit()
        self.text_edit.setReadOnly(True)
        self.text_edit.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.text_edit.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.text_edit.setTextInteractionFlags(Qt.NoTextInteraction)
        self.text_edit.setCursor(Qt.ArrowCursor)

        layout.addWidget(self.text_edit)
        self.text_edit.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.text_edit.setFocusPolicy(Qt.NoFocus)
        self.text_edit.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        # 禁用文本选择


    def append_log(self, message):
        self.text_edit.append(message)
        scrollbar = self.text_edit.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def closeEvent(self, event):
        global _log_window, _log_bridge, _stop_monitor
        _stop_monitor = True
        _log_window = None
        _log_bridge = None
        event.accept()


def get_log_window():
    global _log_window, _log_bridge
    if _log_window is None:
        _log_window = LogWindow()
        _log_bridge = LogBridge()
        _log_bridge.append_signal.connect(_log_window.append_log)
    return _log_window


def append_log(message):
    global _log_bridge
    if _log_bridge is None:
        get_log_window()
    if _log_bridge:
        formatted_msg = f"[{time.strftime('%H:%M:%S')}] {message}"
        _log_bridge.append_signal.emit(formatted_msg)


def show_log_window():
    window = get_log_window()
    window.show()
    window.raise_()


def _calc_anchor_position(game_hwnd, log_width=500, log_height=400):
    """计算日志窗口在游戏客户区左下角的锚定位置"""
    try:
        if not win32gui.IsWindow(game_hwnd):
            return None
        client_left, client_top = win32gui.ClientToScreen(game_hwnd, (0, 0))
        _, _, client_right, client_bottom = win32gui.GetClientRect(game_hwnd)
        if client_right <= 0 or client_bottom <= 0:
            return None
        margin = 5
        x = client_left + margin
        y = client_top + client_bottom - log_height - margin
        return (x, y)
    except Exception:
        return None


def monitor_game_and_app():
    """监控线程：游戏窗口关闭时关闭日志，游戏在前台时将日志锚定到游戏左下角"""
    global _stop_monitor, _log_window, _app, _on_stop_callback

    # 等待游戏启动
    game_started = False
    game_hwnd = None
    while not _stop_monitor:
        game_windows = gw.getWindowsWithTitle("崩坏：星穹铁道")
        for window in game_windows:
            if window.visible:
                game_started = True
                print("检测到游戏窗口已启动")
                try:
                    game_hwnd = win32gui.FindWindow(None, "崩坏：星穹铁道")
                except Exception:
                    pass
                break
        if game_started:
            break
        time.sleep(1)

    # 初始同步：游戏在前台时提升日志 Z-order 并锚定位置
    if game_hwnd and win32gui.IsWindow(game_hwnd) and _log_hwnd is not None:
        try:
            if win32gui.GetForegroundWindow() == game_hwnd:
                anchor = _calc_anchor_position(game_hwnd)
                if anchor:
                    x, y = anchor
                    # topmost 置顶 + 锚定到游戏窗口左下角
                    win32gui.SetWindowPos(
                        _log_hwnd, 0, x, y, 0, 0,
                        win32con.SWP_NOSIZE | win32con.SWP_NOACTIVATE | win32con.SWP_NOZORDER
                    )
        except Exception:
            pass

    # 监控游戏运行、主窗口状态，动态管理日志 Z-order
    last_game_running = True

    while not _stop_monitor:
        try:
            # 检查游戏窗口
            game_windows = gw.getWindowsWithTitle("崩坏：星穹铁道")
            game_running = any(w.visible for w in game_windows)

            # 检查主窗口是否还存在
            app_running = _app is not None and hasattr(_app, 'isVisible') and _app.isVisible()

            # 游戏在前台时提升日志 Z-order 并锚定位置
            if game_hwnd and win32gui.IsWindow(game_hwnd) and _log_hwnd is not None:
                try:
                    if win32gui.GetForegroundWindow() == game_hwnd:
                        anchor = _calc_anchor_position(game_hwnd)
                        if anchor:
                            x, y = anchor
                            # topmost 置顶 + 锚定到游戏窗口左下角
                            win32gui.SetWindowPos(
                                _log_hwnd, 0, x, y, 0, 0,
                                win32con.SWP_NOSIZE | win32con.SWP_NOACTIVATE | win32con.SWP_NOZORDER
                            )
                except Exception:
                    pass
            else:
                # 句柄失效时重新获取
                try:
                    game_hwnd = win32gui.FindWindow(None, "崩坏：星穹铁道")
                except Exception:
                    pass

            # 如果游戏窗口从运行变为关闭
            if last_game_running and not game_running:
                print("检测到游戏窗口已关闭，正在关闭日志窗口...")
                _stop_monitor = True
                if _log_window:
                    _log_window.close()
                if _on_stop_callback:
                    try:
                        _on_stop_callback("检测到游戏窗口已关闭")
                    except Exception as cb_err:
                        print(f"停止回调执行失败: {cb_err}")
                break

            # 如果主窗口关闭
            if not app_running and _app is not None:
                print("检测到主窗口已关闭，正在关闭日志窗口...")
                _stop_monitor = True
                if _log_window:
                    _log_window.close()
                if _on_stop_callback:
                    try:
                        _on_stop_callback("检测到主窗口已关闭")
                    except Exception as cb_err:
                        print(f"停止回调执行失败: {cb_err}")
                break

            last_game_running = game_running

        except Exception as e:
            print(f"监控窗口时出错: {e}")

        time.sleep(2)


def start_log_window(app=None, on_stop_callback=None):
    """启动日志窗口"""
    global _monitor_thread, _stop_monitor, _app, _on_stop_callback, _log_hwnd

    _app = app
    _on_stop_callback = on_stop_callback
    _stop_monitor = False

    show_log_window()
    _log_hwnd = int(get_log_window().winId())

    # 启动监控线程
    _monitor_thread = threading.Thread(target=monitor_game_and_app, daemon=True)
    _monitor_thread.start()

    print("日志窗口已启动")


def stop_log_window():
    """停止日志窗口"""
    global _stop_monitor, _log_window, _on_stop_callback
    _stop_monitor = True
    _on_stop_callback = None
    if _log_window:
        _log_window.close()