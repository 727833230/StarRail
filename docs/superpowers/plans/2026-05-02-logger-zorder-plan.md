# Logger Z-Order Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Fix logger.py so the transparent log overlay appears only above the game window (崩坏：星穹铁道) without covering other applications.

**Architecture:** Replace global `Qt.WindowStaysOnTopHint` with dynamic Win32 `SetWindowPos` calls in the monitor thread. When the game is the foreground window, the log is raised to the top of the non-topmost Z-order and anchored to the game's bottom-left client area. When other windows are activated, they naturally cover the log.

**Tech Stack:** Python 3.8+, PySide6, win32gui, win32con, ctypes

---

### Task 1: Remove topmost flag and simplify signals

**Files:** Modify `module/logger.py`

- [ ] **Step 1: Add `import win32con` and `_log_hwnd` global variable**

Add `import win32con` to the import section (line 6, after `import win32gui`).

Add `_log_hwnd = None` to the global variables section (after `_on_stop_callback = None`).

- [ ] **Step 2: Remove `topmost_signal` from LogBridge**

Change LogBridge class from:
```python
class LogBridge(QObject):
    """日志跨线程桥接"""
    append_signal = Signal(str)
    topmost_signal = Signal(bool)
```
to:
```python
class LogBridge(QObject):
    """日志跨线程桥接"""
    append_signal = Signal(str)
```

- [ ] **Step 3: Remove `Qt.WindowStaysOnTopHint` from LogWindow flags**

In `LogWindow.__init__` (line 50), change:
```python
self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint | Qt.Tool)
```
to:
```python
self.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool)
```

- [ ] **Step 4: Remove `set_topmost` method from LogWindow**

Delete the entire `set_topmost` method (lines 75-80):
```python
    def set_topmost(self, enabled):
        """在主线程中切换置顶状态（通过信号调用，不会重建窗口）"""
        self.setWindowFlag(Qt.WindowStaysOnTopHint, enabled)
        if enabled:
            self.show()
            self.raise_()
```

- [ ] **Step 5: Remove `topmost_signal` connection from `get_log_window()`**

In `get_log_window()` (line 96), remove:
```python
_log_bridge.topmost_signal.connect(_log_window.set_topmost)
```

- [ ] **Step 6: Remove unused `topmost_signal` reference in `start_log_window()`**

In `start_log_window()`, add `_log_hwnd` to the global declaration and store HWND after window is shown:
```python
def start_log_window(app=None, on_stop_callback=None):
    """启动日志窗口"""
    global _monitor_thread, _stop_monitor, _app, _on_stop_callback, _log_hwnd

    _app = app
    _on_stop_callback = on_stop_callback
    _stop_monitor = False

    show_log_window()
    _log_hwnd = int(get_log_window().winId())  # NEW: store native HWND after show

    # 启动监控线程
    _monitor_thread = threading.Thread(target=monitor_game_and_app, daemon=True)
    _monitor_thread.start()

    print("日志窗口已启动")
```

---

### Task 2: Add anchor position calculation

**Files:** Modify `module/logger.py`

- [ ] **Step 1: Add `_calc_anchor_position` function before `monitor_game_and_app`**

Insert this function right before the `monitor_game_and_app` function definition:
```python
def _calc_anchor_position(game_hwnd, log_width=500, log_height=400):
    """计算日志窗口在游戏客户区左下角的锚定位置"""
    try:
        if not win32gui.IsWindow(game_hwnd):
            return None
        # 获取客户区左上角屏幕坐标
        client_left, client_top = win32gui.ClientToScreen(game_hwnd, (0, 0))
        # 获取客户区尺寸（GetClientRect 返回 (0, 0, width, height)）
        _, _, client_right, client_bottom = win32gui.GetClientRect(game_hwnd)
        if client_right <= 0 or client_bottom <= 0:
            return None
        margin = 5
        x = client_left + margin
        y = client_top + client_bottom - log_height - margin
        return (x, y)
    except Exception:
        return None
```

---

### Task 3: Rewrite monitor thread Z-order logic

**Files:** Modify `module/logger.py` — `monitor_game_and_app` function

- [ ] **Step 1: Replace initial sync topmost toggles with SetWindowPos**

In the initial sync section (right after the `if game_hwnd` block following game detection), replace:
```python
    if game_hwnd and win32gui.IsWindow(game_hwnd):
        try:
            is_game_foreground = (win32gui.GetForegroundWindow() == game_hwnd)
            if _log_bridge:
                _log_bridge.topmost_signal.emit(is_game_foreground)
            last_is_game_foreground = is_game_foreground
        except Exception:
            pass
```
with:
```python
    if game_hwnd and win32gui.IsWindow(game_hwnd) and _log_hwnd is not None:
        try:
            is_game_foreground = (win32gui.GetForegroundWindow() == game_hwnd)
            if is_game_foreground:
                anchor = _calc_anchor_position(game_hwnd)
                if anchor:
                    x, y = anchor
                    win32gui.SetWindowPos(
                        _log_hwnd, 0, x, y, 0, 0,
                        win32con.SWP_NOSIZE | win32con.SWP_NOACTIVATE
                    )
        except Exception:
            pass
```

Also remove the `last_is_game_foreground = is_game_foreground` initialization after this block.

- [ ] **Step 2: Replace dynamic toggle in main loop with SetWindowPos**

In the main loop, replace the foreground change detection block (currently around lines 161-170):
```python
            if game_hwnd and win32gui.IsWindow(game_hwnd):
                try:
                    current_foreground = win32gui.GetForegroundWindow()
                    is_game_foreground = (current_foreground == game_hwnd)
                    if is_game_foreground != last_is_game_foreground:
                        if _log_bridge:
                            _log_bridge.topmost_signal.emit(is_game_foreground)
                        last_is_game_foreground = is_game_foreground
                except Exception:
                    pass
```
with:
```python
            if game_hwnd and win32gui.IsWindow(game_hwnd) and _log_hwnd is not None:
                try:
                    is_game_foreground = (win32gui.GetForegroundWindow() == game_hwnd)
                    if is_game_foreground:
                        anchor = _calc_anchor_position(game_hwnd)
                        if anchor:
                            x, y = anchor
                            win32gui.SetWindowPos(
                                _log_hwnd, 0, x, y, 0, 0,
                                win32con.SWP_NOSIZE | win32con.SWP_NOACTIVATE
                            )
                except Exception:
                    pass
```

- [ ] **Step 3: Remove `last_is_game_foreground` variable**

Delete the line:
```python
last_is_game_foreground = None
```
that appears in the initial setup section (before the main while loop).

---

### Task 4: Verify changes

**Files:** Run `module/logger.py` (via the main app)

- [ ] **Step 1: Start the app and observe behavior**

Run: `python module/logger.py` or launch the main app.

Expected: The log window appears at the bottom-left of the game window (not the screen bottom-left if game is positioned elsewhere).

- [ ] **Step 2: Test game in foreground**

Click on the game window. The log should appear above the game content but should not be a system-wide topmost window.

- [ ] **Step 3: Test switching to another app**

Alt+Tab or click on a browser/other window. That window should fully cover the log overlay.

- [ ] **Step 4: Test switching back to game**

Click back on the game. Within 2 seconds, the log should reappear above the game content, anchored to the bottom-left of the game window.

- [ ] **Step 5: Test game closure**

Close the game window. The log window should auto-close (existing behavior, verify it still works).

- [ ] **Step 6: Commit**

```bash
git add module/logger.py
git commit -m "fix: replace global topmost with dynamic Z-order management for log overlay"
```
