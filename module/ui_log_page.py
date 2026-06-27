# -*- coding: utf-8 -*-
"""Log page"""
from PySide6.QtGui import QFont, QColor
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from qfluentwidgets import TextEdit
from resources import get_title_font, Theme

class LogPage(QWidget):
    def __init__(self, app, parent=None):
        super().__init__(parent)
        self.app = app
        self.setObjectName("log")
        self.setStyleSheet(Theme.PAGE_STYLE)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(16)

        header = QLabel("运行日志")
        header.setFont(get_title_font())
        header.setStyleSheet(f"color:{Theme.TEXT_PRIMARY};background:transparent;")
        layout.addWidget(header)

        # Terminal-style log area
        self.log_text = TextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setFont(QFont("Consolas", 11))
        self.log_text.setStyleSheet(f"""
            QTextEdit {{
                background-color: #0A0D1A;
                color: {Theme.SUCCESS};
                border: 1px solid {Theme.BORDER};
                border-radius: 12px;
                padding: 20px;
                font-family: "Consolas", "Microsoft YaHei UI", monospace;
                font-size: 13px;
                line-height: 1.6;
            }}
            QScrollBar:vertical {{ background:#0A0D1A; width:8px; }}
            QScrollBar::handle:vertical {{ background:{Theme.BORDER}; border-radius:4px; min-height:30px; }}
            QScrollBar::handle:vertical:hover {{ background:{Theme.PRIMARY}; }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height:0px; }}
        """)
        layout.addWidget(self.log_text)

    def append_log(self, msg):
        import time
        ts = time.strftime('%H:%M:%S')
        self.log_text.append(f'[{ts}] {msg}')
        sb = self.log_text.verticalScrollBar()
        sb.setValue(sb.maximum())
