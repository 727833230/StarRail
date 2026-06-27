# -*- coding: utf-8 -*-
"""Energy daily page"""
import time
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QScrollArea, QStackedWidget
from PySide6.QtCore import Qt
from qfluentwidgets import PrimaryPushButton, PushButton, CheckBox, Pivot
from resources import get_title_font, get_label_font, Theme
from ui_copy_dialog import CopySelectDialog
from ui_support_dialog import SupportSelectDialog
from task_manager import TaskManager
from worker_thread import TaskWorker


class EnergyPage(QWidget):
    def __init__(self, app, parent=None):
        super().__init__(parent)
        self.app = app
        self.worker = None
        self.run_btn = None
        self.task_manager = None
        self.enable_support_role_checkbox = None
        self.support_display_label = None
        self.setObjectName("energy")
        self.setStyleSheet(Theme.PAGE_STYLE)
        self.setup_ui()

    def _make_card(self):
        """Create a styled section card without header."""
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background: {Theme.BG_CARD};
                border: 1px solid {Theme.BORDER};
                border-radius: 14px;
                padding: 22px 24px;
            }}
            QFrame:hover {{
                border: 1px solid {Theme.BORDER_LIGHT};
            }}
        """)
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(12)
        return card, card_layout

    def setup_ui(self):
        # Outer scroll area so content doesn't get cut off on smaller screens
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea{border:none;background:transparent;}")
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        container = QWidget()
        container.setStyleSheet("background:transparent;")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(18)

        # Title
        title = QLabel("体力日常")
        title.setFont(get_title_font())
        title.setStyleSheet(f"color:{Theme.TEXT_PRIMARY};background:transparent;")
        layout.addWidget(title)

        # ---- Tab Bar ----
        self.section_keys = ["daily", "consumables", "copy", "support", "weekly"]
        section_names = ["每日奖励", "消耗品", "副本选择", "支援角色", "历战余响"]

        self.pivot = Pivot()
        self.pivot.setItemFontSize(14)
        for key, name in zip(self.section_keys, section_names):
            self.pivot.addItem(routeKey=key, text=name)

        self.pivot.currentItemChanged.connect(self._on_pivot_changed)
        layout.addWidget(self.pivot)

        # ---- Content Stack ----
        self.section_stack = QStackedWidget()
        self.section_stack.setStyleSheet("background:transparent;")

        self.section_stack.addWidget(self._build_daily_rewards())
        self.section_stack.addWidget(self._build_consumables())
        self.section_stack.addWidget(self._build_copy_selection())
        self.section_stack.addWidget(self._build_support())
        self.section_stack.addWidget(self._build_weekly_boss())

        layout.addWidget(self.section_stack, 1)

        # ---- Action Buttons ----
        btn_card = QFrame()
        btn_card.setStyleSheet(f"""
            QFrame {{
                background: {Theme.BG_CARD};
                border: 1px solid {Theme.BORDER};
                border-radius: 14px;
                padding: 24px 24px;
            }}
        """)
        bl = QHBoxLayout(btn_card)
        bl.setSpacing(16)

        self.run_btn = PrimaryPushButton("▶ 完整运行")
        self.run_btn.setFixedHeight(46)
        self.run_btn.clicked.connect(self.run_task)
        self.run_btn.setStyleSheet(Theme.primary_button_style(46).replace("padding: 0 28px", "padding: 0 36px"))
        bl.addWidget(self.run_btn)

        self.stop_btn = PushButton("■ 结束任务")
        self.stop_btn.setFixedHeight(46)
        self.stop_btn.clicked.connect(self.stop_task)
        self.stop_btn.setStyleSheet(Theme.danger_button_style(46).replace("padding: 0 28px", "padding: 0 36px"))
        bl.addWidget(self.stop_btn)

        bl.addStretch()
        layout.addWidget(btn_card)

        layout.addStretch()

        scroll.setWidget(container)
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)

        # Default to first section
        self.pivot.setCurrentItem(self.section_keys[0])

    # ---- Section Builders ----

    def _build_daily_rewards(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        card, card_layout = self._make_card()

        self.claim_dispatch_checkbox = CheckBox("领取派遣奖励")
        self.claim_dispatch_checkbox.setChecked(self.app.config.get("claim_dispatch_reward", True))
        self.claim_dispatch_checkbox.toggled.connect(lambda c: self.app.config.set("claim_dispatch_reward", c))
        self.claim_dispatch_checkbox.setStyleSheet(Theme.CHECKBOX_STYLE)
        card_layout.addWidget(self.claim_dispatch_checkbox)

        self.collect_support_checkbox = CheckBox("领取支援奖励")
        self.collect_support_checkbox.setChecked(self.app.config.get("collect_Support_rewards", False))
        self.collect_support_checkbox.toggled.connect(lambda c: self.app.config.set("collect_Support_rewards", c))
        self.collect_support_checkbox.setStyleSheet(Theme.CHECKBOX_STYLE)
        card_layout.addWidget(self.collect_support_checkbox)

        card_layout.addStretch()
        layout.addWidget(card)
        layout.addStretch()
        return page

    def _build_consumables(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        card, card_layout = self._make_card()

        self.craft_items_checkbox = CheckBox("合成物品")
        self.craft_items_checkbox.setChecked(self.app.config.get("craft_items", False))
        self.craft_items_checkbox.toggled.connect(lambda c: self.app.config.set("craft_items", c))
        self.craft_items_checkbox.setStyleSheet(Theme.CHECKBOX_STYLE)
        card_layout.addWidget(self.craft_items_checkbox)

        self.use_reserve_checkbox = CheckBox("使用后备开拓力")
        self.use_reserve_checkbox.setChecked(self.app.config.get("use_reserve_power", False))
        self.use_reserve_checkbox.toggled.connect(lambda c: self.app.config.set("use_reserve_power", c))
        self.use_reserve_checkbox.setStyleSheet(Theme.CHECKBOX_STYLE)
        card_layout.addWidget(self.use_reserve_checkbox)

        self.use_fuel_checkbox = CheckBox("使用燃料（单次上限5个）")
        self.use_fuel_checkbox.setChecked(self.app.config.get("use_fuel", False))
        self.use_fuel_checkbox.toggled.connect(lambda c: self.app.config.set("use_fuel", c))
        self.use_fuel_checkbox.setStyleSheet(Theme.CHECKBOX_STYLE)
        card_layout.addWidget(self.use_fuel_checkbox)

        card_layout.addStretch()
        layout.addWidget(card)
        layout.addStretch()
        return page

    def _build_copy_selection(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        card, card_layout = self._make_card()

        cr = QHBoxLayout()
        ct = self.app.config.get("selected_fuben_type", "拟造花蕾(金)")
        cn = self.app.config.get("selected_fuben_name", "回忆之蕾（角色经验）")
        cdl = QLabel(f"当前选择:  {ct}  →  {cn}")
        cdl.setStyleSheet(f"color:{Theme.TEXT_PRIMARY};font-size:13px;background:transparent;")
        cr.addWidget(cdl)
        config_btn = PushButton("📋 选择副本")
        config_btn.setFixedHeight(34)
        config_btn.clicked.connect(self.open_copy_dialog)
        config_btn.setStyleSheet(Theme.secondary_button_style(34))
        cr.addWidget(config_btn)
        cr.addStretch()
        card_layout.addLayout(cr)

        self.copy_display_label = QLabel("")
        self.copy_display_label.setStyleSheet(f"color:{Theme.TEXT_SECONDARY};font-size:12px;background:transparent;")
        card_layout.addWidget(self.copy_display_label)

        card_layout.addStretch()
        layout.addWidget(card)
        layout.addStretch()
        return page

    def _build_support(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        card, card_layout = self._make_card()

        self.enable_support_role_checkbox = CheckBox("使用支援角色")
        self.enable_support_role_checkbox.setChecked(self.app.config.get("enable_support_role", False))
        self.enable_support_role_checkbox.toggled.connect(self._on_support_role_toggled)
        self.enable_support_role_checkbox.setStyleSheet(Theme.CHECKBOX_STYLE)
        card_layout.addWidget(self.enable_support_role_checkbox)

        sr = QHBoxLayout()
        current_role_name = self.app.config.get("selected_support_role", "支援角色1")
        self.selected_role_label = QLabel(f"已选:  {current_role_name}")
        self.selected_role_label.setStyleSheet(f"color:{Theme.TEXT_PRIMARY};font-size:13px;background:transparent;")
        sr.addWidget(self.selected_role_label)
        support_btn = PushButton("👤 选择角色")
        support_btn.setFixedHeight(34)
        support_btn.clicked.connect(self.open_support_dialog)
        support_btn.setStyleSheet(Theme.secondary_button_style(34))
        sr.addWidget(support_btn)
        sr.addStretch()
        card_layout.addLayout(sr)

        friend_name = self.app.config.get("support_friend_name", "")
        self.support_display_label = QLabel(f"好友: {friend_name}" if friend_name else "")
        self.support_display_label.setStyleSheet(f"color:{Theme.TEXT_SECONDARY};font-size:12px;background:transparent;")
        card_layout.addWidget(self.support_display_label)

        card_layout.addStretch()
        layout.addWidget(card)
        layout.addStretch()
        return page

    def _build_weekly_boss(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        card, card_layout = self._make_card()

        self.enable_echoing_war_checkbox = CheckBox("挑战历战余响（周本）")
        self.enable_echoing_war_checkbox.setChecked(self.app.config.get("enable_echoing_war", False))
        self.enable_echoing_war_checkbox.toggled.connect(lambda c: self.app.config.set("enable_echoing_war", c))
        self.enable_echoing_war_checkbox.setStyleSheet(Theme.CHECKBOX_STYLE)
        card_layout.addWidget(self.enable_echoing_war_checkbox)

        card_layout.addStretch()
        layout.addWidget(card)
        layout.addStretch()
        return page

    # ---- Tab Switching ----

    def _on_pivot_changed(self, route_key):
        index = self.section_keys.index(route_key)
        self.section_stack.setCurrentIndex(index)

    # ---- Existing Methods ----

    def open_copy_dialog(self):
        def on_copy_selected(st, sn, fid):
            self.copy_display_label.setText(f"{st} → {sn}")
        dialog = CopySelectDialog(self, self.app.config, on_copy_selected)
        dialog.exec()

    def open_support_dialog(self):
        def on_support_selected(selected_role, friend_name):
            self.selected_role_label.setText(f"已选:  {selected_role}")
            self.support_display_label.setText(f"好友: {friend_name}" if friend_name else "")
            self.app.config.set("selected_support_role", selected_role)
            self.app.config.set("support_friend_name", friend_name)
            role_id = SupportSelectDialog.get_role_id(selected_role)
            self.app.config.set("selected_role", role_id)
        current_role = self.app.config.get("selected_support_role", "支援角色1")
        current_friend = self.app.config.get("support_friend_name", "")
        dialog = SupportSelectDialog(self, self.app.config, current_role, current_friend, on_support_selected)
        dialog.exec()

    def log(self, msg):
        import logger as logger_module
        logger_module.append_log(msg)
        self.app.log_page.append_log(msg)

    def run_task(self):
        if self.worker and self.worker.isRunning():
            self.log("任务已在运行中")
            return
        self.app.start_runtime_services()
        self.app.minimize_window()
        self.app.open_game()
        time.sleep(1)
        config = self.app.config.config
        self.task_manager = TaskManager()
        self.task_manager.config = config
        self.task_manager.prepare_tasks()
        self.worker = TaskWorker(self.task_manager)
        self.worker.log_signal.connect(self.log)
        self.worker.finished_signal.connect(self.on_task_finished)
        self.app.register_runtime_worker(self.worker, self.task_manager)
        self.worker.start()
        self.run_btn.setEnabled(False)
        self.run_btn.setText("▶ 任务运行中...")

    def stop_task(self):
        if self.worker and self.worker.isRunning():
            self.log("用户请求结束任务")
            self.worker.request_stop("用户点击结束任务")
            self.worker.terminate()
            self.worker.wait()
            self.app.on_runtime_finished(self.worker)
            self.worker = None
            self.task_manager = None
            self.run_btn.setEnabled(True)
            self.run_btn.setText("▶ 完整运行")
            self.log("任务已终止")
        else:
            self.log("没有正在运行的任务")

    def on_task_finished(self, success):
        self.run_btn.setEnabled(True)
        self.run_btn.setText("▶ 完整运行")
        if success:
            self.log("所有任务执行完毕！")
        else:
            self.log("任务执行失败或已停止")
        self.app.on_runtime_finished(self.worker)
        self.worker = None
        self.task_manager = None

    def _on_support_role_toggled(self, checked):
        self.app.config.set("enable_support_role", checked)
        self.app.config.set("select_support", 1 if checked else 0)

    def _parse_support_role_string(self, role_str):
        return SupportSelectDialog.get_role_id(role_str)
