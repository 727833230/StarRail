# -*- coding: utf-8 -*-
"""Settings page"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFileDialog, QFrame
from qfluentwidgets import LineEdit, PushButton, PrimaryPushButton, InfoBar, CheckBox
from resources import get_title_font, get_label_font, Theme

class SettingsPage(QWidget):
    def __init__(self, app, parent=None):
        super().__init__(parent)
        self.app = app
        self.setObjectName("settings")
        self.setStyleSheet(Theme.PAGE_STYLE)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(22)

        title = QLabel("程序设置")
        title.setFont(get_title_font())
        title.setStyleSheet(f"color:{Theme.TEXT_PRIMARY};background:transparent;")
        layout.addWidget(title)

        # Path card
        pc = QFrame()
        pc.setObjectName("pc")
        pc.setStyleSheet(f"""
            QFrame#pc {{
                background: {Theme.BG_CARD};
                border: 1px solid {Theme.BORDER};
                border-radius: 14px;
                padding: 24px 28px;
            }}
        """)
        pl = QVBoxLayout(pc)
        pl.setSpacing(14)
        plb = QLabel("游戏路径")
        plb.setFont(get_label_font())
        plb.setStyleSheet(f"color:{Theme.ACCENT};font-weight:600;background:transparent;font-size:15px;")
        pl.addWidget(plb)

        ir = QHBoxLayout()
        ir.setSpacing(10)
        self.path_edit = LineEdit()
        self.path_edit.setText(self.app.config.get("game_path", ""))
        self.path_edit.setMinimumWidth(400)
        self.path_edit.setFixedHeight(42)
        self.path_edit.setStyleSheet(f"""
            QLineEdit {{
                background: {Theme.BG_INPUT};
                border: 1px solid {Theme.BORDER};
                border-radius: 8px;
                padding: 10px 16px;
                color: {Theme.TEXT_PRIMARY};
                font-size: 13px;
            }}
            QLineEdit:focus {{
                border: 1px solid {Theme.PRIMARY};
            }}
        """)
        ir.addWidget(self.path_edit)

        sb = PushButton("📁 选择路径")
        sb.clicked.connect(self.select_path)
        sb.setStyleSheet(Theme.secondary_button_style(38))
        ir.addWidget(sb)

        sv = PrimaryPushButton("💾 保存设置")
        sv.clicked.connect(self.save_settings)
        sv.setStyleSheet(Theme.primary_button_style(38))
        ir.addWidget(sv)
        ir.addStretch()
        pl.addLayout(ir)
        layout.addWidget(pc)

        # Log card
        lc = QFrame()
        lc.setObjectName("lc")
        lc.setStyleSheet(f"""
            QFrame#lc {{
                background: {Theme.BG_CARD};
                border: 1px solid {Theme.BORDER};
                border-radius: 14px;
                padding: 24px 28px;
            }}
        """)
        ll = QVBoxLayout(lc)
        ll.setSpacing(14)
        llb = QLabel("日志设置")
        llb.setFont(get_label_font())
        llb.setStyleSheet(f"color:{Theme.ACCENT};font-weight:600;background:transparent;font-size:15px;")
        ll.addWidget(llb)

        self.vc = CheckBox("启动游戏时显示运行日志窗口")
        self.vc.setChecked(self.app.config.get("enable_visible_log", True))
        self.vc.toggled.connect(lambda c: self.app.config.set("enable_visible_log", c))
        self.vc.setStyleSheet(Theme.CHECKBOX_STYLE)
        ll.addWidget(self.vc)
        layout.addWidget(lc)

        layout.addStretch()

    def select_path(self):
        path, _ = QFileDialog.getOpenFileName(self, "选择游戏启动器", "", "可执行文件(*.exe)")
        if path:
            self.path_edit.setText(path)

    def save_settings(self):
        self.app.config.set("game_path", self.path_edit.text())
        InfoBar.success(title="保存成功", content="游戏路径已保存", parent=self, duration=2000)
