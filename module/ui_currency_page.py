# -*- coding: utf-8 -*-
"""Currency page"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QFrame
from PySide6.QtCore import Qt
from resources import get_title_font, get_label_font, Theme

class CurrencyPage(QWidget):
    def __init__(self, app, parent=None):
        super().__init__(parent)
        self.app = app
        self.setObjectName("currency")
        self.setStyleSheet(Theme.PAGE_STYLE)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(20)

        title = QLabel("货币战争")
        title.setFont(get_title_font())
        title.setStyleSheet(f"color:{Theme.TEXT_PRIMARY};background:transparent;")
        layout.addWidget(title)

        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background: {Theme.BG_CARD};
                border: 1px solid {Theme.BORDER};
                border-radius: 14px;
                padding: 32px;
            }}
        """)
        cl = QVBoxLayout(card)
        cl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        icon_label = QLabel("🔧")
        icon_label.setStyleSheet("font-size: 48px; background: transparent;")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cl.addWidget(icon_label)

        info = QLabel("货币战争模块开发中...\n请移步「体力日常」页面执行任务")
        info.setFont(get_label_font())
        info.setStyleSheet(f"color:{Theme.TEXT_SECONDARY};background:transparent;")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info.setWordWrap(True)
        cl.addWidget(info)
        layout.addWidget(card)
        layout.addStretch()
