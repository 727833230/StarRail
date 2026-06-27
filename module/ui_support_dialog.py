# -*- coding: utf-8 -*-
"""Support character selection dialog"""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit
from qfluentwidgets import MessageBox, ComboBox
from resources import Theme

DEFAULT_ROLE_NAMES = {
    1: "卡芙卡",
    2: "镜流",
    3: "刃",
    4: "丹恒·饮月",
    5: "景元",
    6: "希儿",
    7: "银狼",
    8: "罗刹",
    9: "布洛妮娅",
    10: "姬子",
    11: "瓦尔特",
    12: "克拉拉",
    13: "彦卿",
    14: "白露",
    15: "杰帕德",
    16: "三月七（冰）",
    17: "三月七（虚数）",
    18: "三月七「冬去煦至」",
    19: "丹恒",
    20: "希露瓦",
    21: "佩拉",
    22: "阿兰",
    23: "艾丝妲",
    24: "黑塔",
    25: "娜塔莎",
    26: "桑博",
    27: "虎克",
    28: "素裳",
    29: "青雀",
    30: "驭空",
    31: "卢卡",
    32: "桂乃芬",
    33: "寒鸦",
    34: "雪衣",
    35: "米沙",
    36: "加拉赫",
    37: "玲可",
    38: "貊泽",
    39: "黑天鹅",
    40: "花火",
    41: "黄泉",
    42: "砂金",
    43: "知更鸟",
    44: "波提欧",
    45: "流萤",
    46: "流萤「春日手信」",
    47: "翡翠",
    48: "椒丘",
    49: "云璃",
    50: "飞霄",
    51: "灵砂",
    52: "乱破",
    53: "星期日",
    54: "忘归人",
    55: "阿格莱雅",
    56: "大黑塔",
    57: "万敌",
    58: "缇宝",
    59: "那刻夏",
    60: "遐蝶",
    61: "风堇",
    62: "赛飞儿",
    63: "白厄",
    64: "刻律德菈",
    65: "海瑟音",
    66: "长夜月",
    67: "昔涟",
    68: "爻光",
    69: "火花",
    70: "不死途",
    71: "丹恒·腾荒",
    72: "Archer",
    73: "Saber",
    74: "穹(毁灭)",
    75: "穹(存护)",
    76: "穹(同谐)",
    77: "穹(记忆)",
    78: "星(毁灭)",
    79: "星(存护)",
    80: "星(同谐)",
    81: "星(记忆)",
    82: "托帕&账账",
    83: "阮·梅",
    84: "阮·梅「雪绽梅笺」",
    85: "真理医生",
    86: "银枝",
    87: "藿藿",
    88: "符玄",
}

class SupportSelectDialog(MessageBox):
    def __init__(self, parent, config, current_role, current_friend, callback):
        super().__init__("设置支援角色", "", parent)
        self.config = config
        self.current_role = current_role
        self.current_friend = current_friend
        self.callback = callback
        self.support_roles = []
        self.role_ids = []
        self.name_to_id = {}
        self.id_to_name = {}
        for i in range(1, 89):
            dn = DEFAULT_ROLE_NAMES.get(i, f"支援角色{i}")
            self.support_roles.append(dn)
            self.role_ids.append(i)
            self.name_to_id[dn] = i
            self.id_to_name[i] = dn
        self.setup_ui()
        self.load_current_selection()
        self.yesButton.setText("确认")
        self.cancelButton.setText("取消")
        self.widget.setStyleSheet(f"QWidget{{background:{Theme.BG_SECONDARY};border-radius:12px;}}")

    def setup_ui(self):
        for i in reversed(range(self.textLayout.count())):
            item = self.textLayout.itemAt(i)
            if item.widget():
                item.widget().deleteLater()
        cw = QWidget()
        layout = QVBoxLayout(cw)
        cw.setMinimumWidth(420)

        rl = QLabel("选择支援角色")
        rl.setStyleSheet(f"color:{Theme.TEXT_PRIMARY};font-size:13px;font-weight:600;background:transparent;")
        layout.addWidget(rl)
        self.role_combo = ComboBox()
        self.role_combo.addItems(self.support_roles)
        self.role_combo.setMinimumWidth(320)
        self.role_combo.setStyleSheet(self._blue_combo_style())
        layout.addWidget(self.role_combo)
        layout.addSpacing(14)
        fl = QLabel("好友名称（可选）")
        fl.setStyleSheet(f"color:{Theme.TEXT_PRIMARY};font-size:13px;font-weight:600;background:transparent;")
        layout.addWidget(fl)
        self.friend_edit = QLineEdit()
        self.friend_edit.setPlaceholderText("请输入好友名称")
        self.friend_edit.setMinimumWidth(320)
        self.friend_edit.setStyleSheet(f"QLineEdit{{background:{Theme.BG_INPUT};border:1px solid {Theme.BORDER};border-radius:8px;padding:10px 16px;color:{Theme.TEXT_PRIMARY};font-size:13px;}}QLineEdit:focus{{border:1px solid {Theme.PRIMARY};}}")
        layout.addWidget(self.friend_edit)
        self.textLayout.addWidget(cw)
        self.widget.setMinimumWidth(480)

    def load_current_selection(self):
        display_role = self.current_role
        if display_role not in self.support_roles:
            role_id = SupportSelectDialog.get_role_id(display_role)
            display_role = SupportSelectDialog.get_role_name(role_id)
        if display_role in self.support_roles:
            self.role_combo.setCurrentText(display_role)
        if self.current_friend:
            self.friend_edit.setText(self.current_friend)

    def accept(self):
        selected_role = self.role_combo.currentText()
        friend_name = self.friend_edit.text().strip()
        if self.callback:
            self.callback(selected_role, friend_name)
        super().accept()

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

    @staticmethod
    def get_role_name(role_id):
        return DEFAULT_ROLE_NAMES.get(role_id, f"支援角色{role_id}")

    @staticmethod
    def get_role_id(role_name):
        for rid, name in DEFAULT_ROLE_NAMES.items():
            if name == role_name:
                return rid
        import re
        match = re.match(r"^支援角色(\d+)$", role_name)
        if match:
            return int(match.group(1))
        return 1
