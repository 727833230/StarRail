# Logger Z-Order 改进设计

## 背景

`module/logger.py` 创建一个半透明、无边框的日志覆盖窗口，用于显示自动化运行日志。
当前实现使用 `Qt.WindowStaysOnTopHint` 全局置顶标志，导致日志窗口不仅覆盖游戏窗口，也覆盖所有其他窗口（如浏览器），与用户期望的"只浮在游戏上"不符。

## 目标

日志窗口只浮动在游戏窗口（崩坏：星穹铁道）客户区内，不遮盖其他独立应用窗口。

## 方案：动态 Z-order 管理（Win32 SetWindowPos）

### 核心思路

去掉全局 `WindowStaysOnTopHint`，改用 Win32 `SetWindowPos` 在监控线程中动态管理 Z-order 和位置，使日志窗口遵循普通窗口层级规则。

### 详细改动

#### 1. 窗口标志调整

**文件**: `module/logger.py` — `LogWindow.__init__`

- 删除 `Qt.WindowStaysOnTopHint` 标志
- 保留其他标志：`FramelessWindowHint`、`Tool`、`WA_TranslucentBackground`、`WA_TransparentForMouseEvents`

#### 2. 信号机制简化

- 删除 `LogBridge.topmost_signal`
- 删除 `LogWindow.set_topmost` 方法
- 保留 `LogBridge.append_signal` 和 `LogWindow.append_log`（Qt 文本更新仍需主线程）
- 新增全局变量 `_log_hwnd` 存储日志窗口原生 HWND，在 `get_log_window()` 中通过 `int(_log_window.winId())` 获取

#### 3. 监控线程逻辑重写

**文件**: `module/logger.py` — `monitor_game_and_app`

当游戏在前台时（`GetForegroundWindow() == game_hwnd`）：

```python
# 1. 获取日志窗口应在的锚定位置（游戏客户区左下角）
anchor_x, anchor_y = _calc_anchor_position(game_hwnd, LOG_WIDTH, LOG_HEIGHT)

# 2. 提升日志到普通 Z-order 顶端 + 移动到锚定位置
ctypes.windll.user32.SetWindowPos(
    _log_hwnd,
    0,              # HWND_TOP — 非 topmost 顶端
    anchor_x,
    anchor_y,
    0, 0,
    0x0002 | 0x0004 # SWP_NOSIZE | SWP_NOACTIVATE
)
```

当游戏不在前台时：不主动管理 Z-order，日志窗口自然沉底。

#### 4. 锚定位置计算

```python
def _calc_anchor_position(game_hwnd, log_w, log_h):
    """计算日志窗口在游戏客户区左下角的锚定位置"""
    # 获取客户区在屏幕上的坐标
    client_left, client_top = win32gui.ClientToScreen(game_hwnd, (0, 0))
    # 获取客户区尺寸
    _, _, client_right, client_bottom = win32gui.GetClientRect(game_hwnd)
    client_w = client_right - client_left
    client_h = client_bottom - client_top

    if client_w <= 0 or client_h <= 0:
        return None  # 窗口无效

    margin = 5
    x = client_left + margin
    y = client_top + client_h - log_h - margin
    return (x, y)
```

### 工作流程

```
游戏前台 → 监控线程将日志提升到普通 Z-order 顶端，锚定到游戏左下角
切换其他窗口（如 Chrome）→ 新窗口被激活，自然升到日志之上
切回游戏 → 游戏被激活升顶 → 下一轮 poll 将日志再次提升到游戏之上
```

### 边界情况处理

- **游戏窗口最小化或关闭**：`GetClientRect` 返回 0 尺寸，不做位置更新；窗口关闭时正常清理
- **多显示器**：锚定基于游戏窗口客户区屏幕坐标，自动跟随任意显示器
- **日志窗口尺寸变化**：锚定计算固定使用 500x400（当前硬编码尺寸，后续可改为动态获取）
- **轮询延迟**：监控循环 2 秒间隔，游戏切回前台后最多 2 秒日志恢复浮顶

### 不变的部分

- 日志窗口的半透明样式、字体、鼠标穿透行为保持不变
- `append_log` 日志内容追加逻辑不变
- `start_log_window` / `stop_log_window` 接口不变
- `closeEvent` 清理逻辑不变
