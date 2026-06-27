# -*- coding: utf-8 -*-
"""Instance selection dialog"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QGroupBox
from qfluentwidgets import MessageBox, ComboBox
from resources import COPY_DATA, Theme

class CopySelectDialog(MessageBox):
    def __init__(self, parent, config, callback):
        super().__init__("选择副本", "", parent)
        self.config = config
        self.callback = callback
        self.current_type = self.config.get("selected_fuben_type", "拟造花蕾(金)")
        self.current_name = self.config.get("selected_fuben_name", "回忆之蕾（角色经验）")
        self.copy_types = list(COPY_DATA.keys())
        self.setup_ui()
        self.load_current_selection()
        self.yesButton.setText("确认")
        self.cancelButton.setText("取消")
        self.widget.setStyleSheet(f"QWidget{{background:{Theme.BG_SECONDARY};}}")

    def setup_ui(self):
        for i in reversed(range(self.textLayout.count())):
            item = self.textLayout.itemAt(i)
            if item.widget():
                item.widget().deleteLater()
        cw = QWidget()
        layout = QVBoxLayout(cw)
        cw.setMinimumWidth(440)

        ng = QGroupBox("普通副本（日常体力）")
        ng.setStyleSheet(f"""
            QGroupBox {{
                background: {Theme.BG_CARD};
                border: 1px solid {Theme.BORDER};
                border-radius: 12px;
                margin-top: 18px;
                padding: 20px 16px 14px;
                color: {Theme.TEXT_PRIMARY};
            }}
            QGroupBox::title {{
                color: {Theme.ACCENT};
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 4px 14px;
                margin-left: 12px;
                font-weight: 600;
            }}
        """)
        nl = QVBoxLayout(ng)
        nl.setSpacing(8)
        tl = QLabel("副本类型")
        tl.setStyleSheet(f"color:{Theme.TEXT_SECONDARY};font-size:12px;background:transparent;")
        nl.addWidget(tl)
        self.type_combo = ComboBox()
        normal_types = [t for t in self.copy_types if t != "历战余响"]
        self.type_combo.addItems(normal_types)
        self.type_combo.currentTextChanged.connect(self.on_type_changed)
        self.type_combo.setMinimumWidth(320)
        self.type_combo.setStyleSheet(self._blue_combo_style())
        nl.addWidget(self.type_combo)
        nl2 = QLabel("副本名称")
        nl2.setStyleSheet(f"color:{Theme.TEXT_SECONDARY};font-size:12px;background:transparent;")
        nl.addWidget(nl2)
        self.name_combo = ComboBox()
        self.name_combo.setMinimumWidth(320)
        self.name_combo.setStyleSheet(self._blue_combo_style())
        nl.addWidget(self.name_combo)
        layout.addWidget(ng)

        wg = QGroupBox("历战余响（周本）")
        wg.setStyleSheet(f"""
            QGroupBox {{
                background: {Theme.BG_CARD};
                border: 1px solid {Theme.BORDER};
                border-radius: 12px;
                margin-top: 18px;
                padding: 20px 16px 14px;
                color: {Theme.TEXT_PRIMARY};
            }}
            QGroupBox::title {{
                color: {Theme.ACCENT};
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 4px 14px;
                margin-left: 12px;
                font-weight: 600;
            }}
        """)
        wl = QVBoxLayout(wg)
        wl.setSpacing(8)
        wl2 = QLabel("选择周本 Boss")
        wl2.setStyleSheet(f"color:{Theme.TEXT_SECONDARY};font-size:12px;background:transparent;")
        wl.addWidget(wl2)
        self.war_combo = ComboBox()
        war_data = COPY_DATA.get("历战余响", {})
        self.war_combo.addItems(list(war_data.keys()))
        self.war_combo.setMinimumWidth(320)
        self.war_combo.setStyleSheet(self._blue_combo_style())
        wl.addWidget(self.war_combo)
        layout.addWidget(wg)

        self.textLayout.addWidget(cw)
        self.widget.setMinimumWidth(520)
        self.widget.setStyleSheet(f"QWidget{{background:{Theme.BG_SECONDARY};border-radius:12px;}}")

    def _blue_combo_style(self):
        return f"""
            QPushButton {{
                background-color: {Theme.PRIMARY_DARK};
                color: {Theme.TEXT_PRIMARY};
                border: 1px solid {Theme.PRIMARY};
                border-radius: 6px;
                padding: 8px 32px 8px 12px;
                font-size: 13px;
            }}
            QPushButton:hover {{
                border: 1px solid {Theme.PRIMARY_LIGHT};
            }}
        """

    def load_current_selection(self):
        self.type_combo.setCurrentText(self.current_type)
        self.update_name_list()
        if self.current_name in COPY_DATA.get(self.current_type, {}):
            self.name_combo.setCurrentText(self.current_name)
        self.war_combo.setCurrentText(self.config.get("selected_war_name", "毁灭的开端（末日兽）"))

    def on_type_changed(self, choice):
        self.update_name_list()

    def update_name_list(self):
        st = self.type_combo.currentText()
        if st in COPY_DATA:
            names = list(COPY_DATA[st].keys())
            self.name_combo.clear()
            self.name_combo.addItems(names)

    def accept(self):
        is_war_mode = self.config.get("enable_echoing_war", False)
        if is_war_mode:
            sw = self.war_combo.currentText()
            if sw and sw in COPY_DATA.get("历战余响", {}):
                fid = COPY_DATA["历战余响"][sw]
                self.config.set("selected_fuben_type", "历战余响")
                self.config.set("selected_fuben_name", sw)
                self.config.set("selected_fuben_id", fid)
                self.config.set("selected_war_name", sw)
        else:
            st = self.type_combo.currentText()
            sn = self.name_combo.currentText()
            if not sn or sn not in COPY_DATA.get(st, {}):
                return
            fid = COPY_DATA[st][sn]
            self.config.set("selected_fuben_type", st)
            self.config.set("selected_fuben_name", sn)
            self.config.set("selected_fuben_id", fid)
        if self.callback:
            self.callback(self.config.get("selected_fuben_type"), self.config.get("selected_fuben_name"), self.config.get("selected_fuben_id"))
        super().accept()
