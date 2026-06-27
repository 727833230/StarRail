# -*- coding: utf-8 -*-
"""Main window"""
import os
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout
from qfluentwidgets import MSFluentWindow, FluentIcon as FIF, setTheme as f_setTheme, Theme as FluentTheme, setThemeColor, NavigationItemPosition
from resources import Theme

class MainWindow(MSFluentWindow):
    def __init__(self):
        super().__init__()
        from config_manager import ConfigManager
        from game_controller import ImageRecognizer
        self.config = ConfigManager("user_config.json")
        ImageRecognizer.set_img_path("D:/StarRail/StarRail/img")
        self.setWindowTitle("StarRailAssistant")
        self.resize(960, 640)
        self.setMinimumSize(800, 540)
        self.navigationInterface.setMinimumWidth(56)
        f_setTheme(FluentTheme.DARK)
        self.active_worker = None
        self.active_task_manager = None
        self.setup_pages()
        self.setup_navigation()

    def setup_pages(self):
        from ui_home_page import HomePage
        from ui_energy_page import EnergyPage
        from ui_log_page import LogPage
        from ui_currency_page import CurrencyPage
        from ui_universe_page import UniversePage
        from ui_settings_page import SettingsPage
        self.home_page = HomePage(self)
        self.energy_page = EnergyPage(self)
        self.log_page = LogPage(self)
        self.currency_page = CurrencyPage(self)
        self.universe_page = UniversePage(self)
        self.settings_page = SettingsPage(self)
        self.stackedWidget.addWidget(self.home_page)
        self.stackedWidget.addWidget(self.energy_page)
        self.stackedWidget.addWidget(self.log_page)
        self.stackedWidget.addWidget(self.currency_page)
        self.stackedWidget.addWidget(self.universe_page)
        self.stackedWidget.addWidget(self.settings_page)

    def setup_navigation(self):
        self.addSubInterface(self.home_page, FIF.HOME, "主页")
        self.addSubInterface(self.energy_page, FIF.GAME, "体力日常")
        self.addSubInterface(self.log_page, FIF.PASTE, "运行日志")
        self.navigationInterface.addItem(routeKey="launch_game", icon=FIF.PLAY, text="启动游戏", onClick=self.open_game, position=NavigationItemPosition.BOTTOM)
        self.addSubInterface(self.currency_page, FIF.ZIP_FOLDER, "货币战争", position=NavigationItemPosition.BOTTOM)
        self.addSubInterface(self.universe_page, FIF.GLOBE, "差分宇宙", position=NavigationItemPosition.BOTTOM)
        self.addSubInterface(self.settings_page, FIF.SETTING, "设置", position=NavigationItemPosition.BOTTOM)
        self.navigationInterface.setCurrentItem("home")
        self.stackedWidget.setCurrentWidget(self.home_page)

    def switch_to(self, page):
        self.stackedWidget.setCurrentWidget(page, popOut=False)
        self.navigationInterface.setCurrentItem(page.objectName())

    def open_game(self):
        import pygetwindow as gw
        windows = gw.getAllWindows()
        for window in windows:
            if window.title == "崩坏：星穹铁道":
                print("游戏已启动")
                return
        game_path = self.config.get("game_path")
        if game_path and os.path.exists(game_path):
            os.startfile(game_path)
            print(f"启动游戏: {game_path}")

    def start_runtime_services(self):
        from logger import start_log_window
        if self.config.get("enable_visible_log", True):
            start_log_window(self, self.request_stop_runtime)

    def register_runtime_worker(self, worker, task_manager):
        self.active_worker = worker
        self.active_task_manager = task_manager

    def on_runtime_finished(self, worker):
        if self.active_worker is worker:
            self.active_worker = None
            self.active_task_manager = None

    def request_stop_runtime(self, reason=""):
        if reason: print(f"收到停止请求: {reason}")
        if self.active_worker and self.active_worker.isRunning():
            try: self.active_worker.request_stop(reason or "停止运行")
            except: pass
        if self.active_task_manager:
            try: self.active_task_manager.request_stop(reason or "停止运行")
            except: pass

    def closeEvent(self, event):
        from logger import stop_log_window
        self.request_stop_runtime("主窗口关闭")
        stop_log_window()
        event.accept()

    def minimize_window(self):
        self.showMinimized()
        print("窗口已最小化")