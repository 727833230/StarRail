"""
任务执行模块
"""

import threading
import time
from collections import deque
import pyautogui
import pygetwindow as gw


class Task:
    """任务对象"""

    def __init__(self, name, func, task_manager, *args, **kwargs):
        self.name = name
        self.func = func
        self.task_manager = task_manager
        self.args = args
        self.kwargs = kwargs
        self.completed = False  # 任务是否完全完成
        self.progress = 0

    def execute(self):
        """
        执行任务（每次调用执行一步）
        返回: True=任务完成, False=未完成继续, None=任务失败
        """
        if self.completed:
            return True

        try:
            result = self.func(self.task_manager, *self.args, **self.kwargs)

            if result is True:
                self.completed = True

            return result
        except Exception as e:
            print(f"任务执行异常: {e}")
            return None

class TaskExecutor:
    def __init__(self, task_manager):
        self.task_manager = task_manager
        self.time_out = 0

    def wait_for_user_idle(self, idle_time=2):
        """等待用户停止操作"""
        print("等待用户停止操作...")
        last_pos = pyautogui.position()
        stable_count = 0

        while stable_count < (idle_time * 10):  # 每0.1秒检测一次
            current_pos = pyautogui.position()
            distance = ((current_pos[0] - last_pos[0]) ** 2 +
                        (current_pos[1] - last_pos[1]) ** 2) ** 0.5

            if distance < 10:  # 移动小于10像素认为稳定
                stable_count += 1
            else:
                stable_count = 0
                print("检测到鼠标移动，继续等待...")

            last_pos = current_pos
            time.sleep(0.1)

        # 清除中断标志
        self.task_manager.user_interrupted = False
        print("用户已停止操作，恢复任务")

    def execute_task(self, task, timeout=30):
        """
        执行单个任务
        :param task: Task 对象
        :param timeout: 超时时间
        :return: True=任务完成, False=任务失败（超时或异常）
        """
        start_time = time.time()

        while True:
            # 0. 运行态检查（游戏关闭时触发停止）
            self.task_manager._update_game_running_state()

            # 1. 外部停止（UI退出/游戏关闭）
            if self.task_manager.stop_requested:
                print(f"任务被停止: {task.name}")
                return False

            # 1. 检查用户中断（等待恢复，不退出）
            if self.task_manager.user_interrupted:
                print(f"用户中断，等待恢复: {task.name}")
                self.wait_for_user_idle()  # 等待用户停止操作
                # 重置计时器，让用户有充足时间
                start_time = time.time()
                continue  # 继续当前任务

            # 2. 检查超时
            elapsed = time.time() - start_time
            if elapsed > timeout:
                self.time_out = elapsed - timeout
                print(f"任务超时: {task.name}")
                return False  # 超时，任务失败

            # 3. 执行任务步骤
            try:
                result = task.execute()
            except Exception as e:
                print(f"任务执行异常: {e}")
                return False
            # print(f"result为{result}")
            # 4. 根据返回值决定
            if result is True:
                print(f"任务完成: {task.name}")
                return True
            elif result is None:
                print(f"任务失败: {task.name}")
                return False
            else:
                # result is False，继续重复当前任务
                time.sleep(0.1)
                continue


class TaskManager:
    """任务管理器"""

    def __init__(self):
        self.current_task = None
        self.task_queue = deque()
        self.user_interrupted = False
        self.monitoring = False
        self.interrupted_task = None
        self.is_script_operating = False
        self.last_mouse_pos = None
        self.config = None
        self.stop_requested = False
        self.game_seen = False

    def start(self):
        """启动任务管理器"""
        self.monitoring = True
        self.last_mouse_pos = pyautogui.position()
        monitor_thread = threading.Thread(target=self._monitor_user_action, daemon=True)
        monitor_thread.start()

    def prepare_tasks(self):
        """准备任务队列"""
        if self.config:
            from task_builder import TaskBuilder
            task_builder = TaskBuilder(self.config, self)
            self.task_queue = task_builder.build_tasks()
            # print(f"已准备 {len(self.task_queue)} 个任务")

    def execute_tasks(self):
        """执行所有任务
        :return: True=任务正常完成, False=失败或被停止
        """
        executor = TaskExecutor(self)

        while self.task_queue and not self.user_interrupted and not self.stop_requested:
            self._update_game_running_state()

            self.current_task = self.task_queue.popleft()
            print(f"开始执行任务: {self.current_task.name}")

            # 注意：这里不需要再传 task_manager，因为 Task 创建时已经保存了
            success = executor.execute_task(
                self.current_task,  # 直接传 Task 对象
                timeout=300
            )

            if not success:
                if self.stop_requested:
                    print(f"任务停止: {self.current_task.name}")
                else:
                    print(f"任务失败: {self.current_task.name}")
                return False

        return not self.stop_requested and not self.task_queue

    def _monitor_user_action(self):
        """监控用户操作"""
        consecutive_moves = 0

        while self.monitoring:
            if self.is_script_operating:
                self.last_mouse_pos = pyautogui.position()
                consecutive_moves = 0
                time.sleep(0.1)
                continue

            current_pos = pyautogui.position()
            distance = ((current_pos[0] - self.last_mouse_pos[0]) ** 2 +
                        (current_pos[1] - self.last_mouse_pos[1]) ** 2) ** 0.5

            if distance > 50:
                consecutive_moves += 1
            else:
                consecutive_moves = max(0, consecutive_moves - 1)

            # 连续移动超过3次才触发中断
            if consecutive_moves > 3 and distance > 100:
                if not self.user_interrupted:
                    self.user_interrupted = True  # ← 设置中断标志
                    print(f"⚠ 检测到用户连续移动，暂停任务")

            self.last_mouse_pos = current_pos
            time.sleep(0.1)

    def script_click(self, x, y):
        """脚本点击"""
        self.is_script_operating = True
        try:
            pyautogui.click(x, y)
            time.sleep(1)
        finally:
            self.is_script_operating = False

    def script_press(self, key):
        """脚本点击"""
        self.is_script_operating = True
        try:
            pyautogui.press(key)
            time.sleep(1)
        finally:
            self.is_script_operating = False

    def script_move(self, x, y):
        """脚本移动"""
        self.is_script_operating = True
        try:
            pyautogui.moveTo(x, y)
        finally:
            self.is_script_operating = False

    def click(self, x, y):
        """脚本点击"""
        self.script_click(x, y)

    def request_stop(self, reason=""):
        """请求停止任务执行（线程安全轻量标记）"""
        if not self.stop_requested:
            self.stop_requested = True
            if reason:
                print(f"请求停止任务: {reason}")

    def _is_game_running(self):
        try:
            windows = gw.getWindowsWithTitle("崩坏：星穹铁道")
            return any(w.visible for w in windows)
        except Exception:
            return False

    def _update_game_running_state(self):
        """在任务运行期间检测：若游戏曾启动后被关闭，则停止任务。"""
        running = self._is_game_running()
        if running:
            self.game_seen = True
            return

        if self.game_seen and not running:
            self.request_stop("检测到游戏窗口已关闭")
