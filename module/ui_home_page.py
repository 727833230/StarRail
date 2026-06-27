# -*- coding: utf-8 -*-
"""Home page"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QSpacerItem, QSizePolicy, QScrollArea
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from resources import get_title_font, get_subtitle_font, get_label_font, Theme

class HomePage(QWidget):
    def __init__(self, app, parent=None):
        super().__init__(parent)
        self.app = app
        self.setObjectName("home")
        self.setStyleSheet(Theme.PAGE_STYLE)
        self.setup_ui()

    def setup_ui(self):
        # Outer scroll area to prevent overflow on smaller screens
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea{border:none;background:transparent;}")
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        container = QWidget()
        container.setStyleSheet("background:transparent;")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(28, 20, 28, 20)
        layout.setSpacing(16)

        # ------------------- Banner -------------------
        banner = QFrame()
        banner.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #1E2550, stop:0.5 #1A1F3A, stop:1 #0F1228);
                border: none;
                border-radius: 16px;
                padding: 24px 28px;
            }}
        """)
        bl = QVBoxLayout(banner)
        bl.setSpacing(8)
        welcome_label = QLabel("✨ 崩坏：星穹铁道 · 自动化助手")
        wf = QFont("Microsoft YaHei UI", 20, QFont.Weight.DemiBold)
        welcome_label.setFont(wf)
        welcome_label.setStyleSheet(f"color: {Theme.TEXT_PRIMARY}; background: transparent;")
        bl.addWidget(welcome_label)

        # Status mini-cards row
        sr = QHBoxLayout()
        sr.setSpacing(12)
        for label, value, color in [("运行状态", "待机中", Theme.SUCCESS), ("当前任务", "未启动", Theme.TEXT_SECONDARY)]:
            c = QFrame()
            c.setStyleSheet(f"QFrame{{background:{Theme.BG_CARD};border:1px solid {Theme.BORDER};border-radius:10px;padding:12px 20px;}}")
            cl = QVBoxLayout(c)
            cl.setSpacing(2)
            tl = QLabel(label)
            tl.setStyleSheet(f"color:{Theme.TEXT_SECONDARY};font-size:10px;background:transparent;border:none;letter-spacing:1px;")
            vl = QLabel(value)
            vl.setStyleSheet(f"color:{color};font-size:16px;font-weight:700;background:transparent;border:none;")
            cl.addWidget(tl)
            cl.addWidget(vl)
            sr.addWidget(c)
        bl.addLayout(sr)
        layout.addWidget(banner)

        # ------------------- Action Cards -------------------
        cr = QHBoxLayout()
        cr.setSpacing(16)
        card_data = [
            ("▶ 开始任务", "执行日常任务流程\n自动完成每日、清体力等", Theme.PRIMARY_LIGHT, 0),
            ("⚙ 程序设置", "配置游戏路径\n等运行参数", Theme.GOLD, 1),
        ]
        for title, desc, accent_color, idx in card_data:
            c = QFrame()
            c.setCursor(Qt.CursorShape.PointingHandCursor)
            c.setStyleSheet(f"""
                QFrame {{
                    background: qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #1A1F3A,stop:1 #141829);
                    border: none;
                    border-radius: 14px;
                    padding: 20px 20px;
                }}
                QFrame:hover {{
                    border: 1px solid {accent_color};
                    background: qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #222852,stop:1 #1A1F3A);
                }}
            """)
            cl = QVBoxLayout(c)
            cl.setSpacing(8)
            title_label = QLabel(title)
            title_label.setStyleSheet(f"color:{accent_color};font-size:18px;font-weight:700;background:transparent;")
            cl.addWidget(title_label)

            desc_label = QLabel(desc)
            desc_label.setStyleSheet(f"color:{Theme.TEXT_SECONDARY};font-size:12px;background:transparent;line-height:1.4;")
            desc_label.setWordWrap(True)
            cl.addWidget(desc_label)
            cr.addWidget(c)

            if idx == 0:
                def mk_start():
                    import time
                    self.app.open_game()
                    self.app.start_runtime_services()
                    time.sleep(1)
                    self.app.switch_to(self.app.energy_page)
                c.mousePressEvent = lambda e, f=mk_start: f()
            else:
                c.mousePressEvent = lambda e: self.app.switch_to(self.app.settings_page)

        layout.addLayout(cr)

        # ------------------- Footer -------------------
        ft = QLabel("→ 点击左侧导航切换页面  ·  首次使用请先在「设置」中配置游戏路径")
        ft.setStyleSheet(f"color:{Theme.TEXT_DISABLED};font-size:11px;background:transparent;")
        ft.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(ft)

        layout.addStretch()

        scroll.setWidget(container)
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)
