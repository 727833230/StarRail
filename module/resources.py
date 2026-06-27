# -*- coding: utf-8 -*-
"""Shared resources"""

FONT_FAMILY = "Microsoft YaHei UI"
FONT_SIZE_TITLE = 22
FONT_SIZE_SUBTITLE = 16
FONT_SIZE_BUTTON = 14
FONT_SIZE_LABEL = 12

from PySide6.QtGui import QFont

def get_title_font():
    return QFont(FONT_FAMILY, FONT_SIZE_TITLE, QFont.Weight.DemiBold)
def get_subtitle_font():
    return QFont(FONT_FAMILY, FONT_SIZE_SUBTITLE, QFont.Weight.Medium)
def get_button_font():
    return QFont(FONT_FAMILY, FONT_SIZE_BUTTON)
def get_label_font():
    return QFont(FONT_FAMILY, FONT_SIZE_LABEL)

class Theme:
    BG_PRIMARY = "#0B0E1A"
    BG_SECONDARY = "#141829"
    BG_CARD = "#1A1F3A"
    BG_CARD_HOVER = "#222852"
    BG_INPUT = "#1E2340"
    PRIMARY = "#6C7BFF"
    PRIMARY_DARK = "#4A5AE0"
    PRIMARY_LIGHT = "#8E9AFF"
    ACCENT = "#00D4FF"
    GOLD = "#FFD700"
    TEXT_PRIMARY = "#E8EAF0"
    TEXT_SECONDARY = "#8892B0"
    TEXT_DISABLED = "#4A5070"
    BORDER = "#2A2F52"
    BORDER_LIGHT = "#353B60"
    SUCCESS = "#00E676"
    WARNING = "#FFAB40"
    ERROR = "#FF5252"
    GRADIENT_BLUE = "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #6C7BFF, stop:1 #00D4FF)"
    PAGE_STYLE = "background-color: #0B0E1A;"

    @staticmethod
    def primary_button_style(height=40):
        return f"""QPushButton {{
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #6C7BFF, stop:1 #00D4FF);
            color: white; border: none; border-radius: {height//2}px;
            padding: 0 28px; height: {height}px; font-size: 14px; font-weight: 600;
        }}
        QPushButton:hover {{ background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #8E9AFF, stop:1 #33DDFF); }}
        QPushButton:disabled {{ background: #2A2F52; color: #4A5070; }}
        """

    @staticmethod
    def danger_button_style(height=40):
        return f"""QPushButton {{
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #FF5252, stop:1 #FF1744);
            color: white; border: none; border-radius: {height // 2}px;
            padding: 0 28px; height: {height}px; font-size: 14px; font-weight: 600;
        }}
        QPushButton:disabled {{ background: #2A2F52; color: #4A5070; }}
        """

    @staticmethod
    def secondary_button_style(height=40):
        return f"""QPushButton {{
            background-color: transparent; color: #6C7BFF;
            border: 1px solid #6C7BFF; border-radius: {height // 2}px;
            padding: 0 28px; height: {height}px; font-size: 14px;
        }}
        QPushButton:hover {{ background-color: rgba(108, 123, 255, 0.1); border: 1px solid #8E9AFF; }}
        """

    CHECKBOX_STYLE = """QCheckBox {
        spacing: 10px; color: #E8EAF0; font-size: 13px;
        padding: 10px 14px; background-color: #1A1F3A;
        border: 1px solid #2A2F52; border-radius: 8px;
    }
    QCheckBox:hover { background-color: #222852; border: 1px solid #6C7BFF; }
    QCheckBox::indicator {
        width: 20px; height: 20px; border-radius: 4px;
        border: 2px solid #353B60; background-color: #1E2340;
    }
    QCheckBox::indicator:checked { background-color: #6C7BFF; border: 2px solid #6C7BFF; }
    """

    COMBOBOX_STYLE = """QComboBox {
        background-color: #1E2340; color: #E8EAF0;
        border: 1px solid #2A2F52; border-radius: 6px;
        padding: 8px 12px; font-size: 13px;
    }
    QComboBox:hover { border: 1px solid #6C7BFF; }
    QComboBox QAbstractItemView {
        background-color: #1A1F3A; border: 1px solid #2A2F52; border-radius: 6px;
        selection-background-color: #6C7BFF; outline: none;
    }
    QComboBox QAbstractItemView::item { padding: 8px 12px; border-radius: 4px; }
    QComboBox QAbstractItemView::item:hover { background-color: #222852; }
    """




COPY_DATA = {
    "拟造花蕾(金)": {
        "回忆之蕾（角色经验）": 1,
        "以太之蕾（武器经验）": 2,
        "藏珍之蕾（信用点）": 3,
    },
    "拟造花蕾(赤)": {
        "收容舱段（毁灭之蕾）": 4,
        "鳠上境（毁灭之蕾）": 5,
        "支援舱段（存护之蕾）": 6,
        "克劳克影视乐园（存护之蕾）": 7,
        "城郊雪原（巡猎之蕾）": 8,
        "苏乐达热砂海选会场（巡猎之蕾）": 9,
        "「葬忆彼岸」时光归墓（巡猎之蕾）": 10,
        "边界通路（丰饶之蕾）": 11,
        "绥园（丰饶之蕾）": 12,
        "铅钉镇（智识之蕾）": 13,
        "匹诺康尼大剧院（智识之蕾）": 14,
        "机械聚落（同谐之蕾）": 15,
        "「白日梦」酒店-梦境（同谐之蕾）": 16,
        "大矿区（虚无之蕾）": 17,
        "丹鼎司（虚无之蕾）": 18,
        "「纷争荒墟」悬锋城（记忆之蕾）": 19,
        "「世界尽头」酒馆（欢愉之蕾）": 20,
    },
    "凝滞之影": {
        "空海之形（希儿/ 银狼 / 青雀）": 21,
        "巫风之形（布洛妮威/ 丹恒 / 桑博）": 22,
        "鸣雷之形（白露/ 停云 / 希露瓦 / 阿兰）": 23,
        "灼华之形（姬子/ 艾丝姨 / 虎克）": 24,
        "锋芒之形（克拉拉/ 素裳 / 娜塔莎 / 卢卡）": 25,
        "霜晶之形（杰帕德/ 三月七 / 佩拉 / 黑塔）": 26,
        "幻光之形（罗刹/ 瓦尔特 / 驭空）": 27,
        "冰棱之形（镜流/ 彦卿 / 貌泽）": 28,
        "震厄之形（景元/ 卡芙卡 / 黄泉）": 29,
        "傀償之形（丹恒·饮月/ 真理医生 / 砂金）": 30,
        "孽兽之形（符玄/ 玲可 / 雪衣）": 31,
        "天人之形（刃/ 薿薿 / 黑天鹅）": 32,
        "幽府之形（银枝/ 寒鸦）": 33,
        "熔炬之形（托帕&账账/ 桂乃芬 / 忘归人）": 34,
        "冰酿之形（米沙/ 大黑塔）": 35,
        "焦炙之形（花火/ 翡翠）": 36,
        "嗔怒之形（加拉赫/ 流萤 / 椒丘 / 灵砂）": 37,
        "职司之形（知更鸟/ 波提欧 / 云琓）": 38,
        "机狼之形（貌泽/ 阿格莱雅）": 39,
        "今诰之形（飞霄/ 那刻夏 / 风垓/ Saber）": 40,
        "弦音之形（乱破/ 星期日）": 41,
        "凛月之形（缇宝/ 遐蝶 / 赛飞儿/ Archer）": 42,
        "岱舂之形（万敌）": 43,
        "淵漂之形（白厄/ 海瑟音 / 丹恒·腾骁 / 曔光）": 44,
        "灼日之形（刻律德菈）": 45,
        "塞垆之形（长夜月/ 曔涟）": 46,
        "残灰之形（大丽花/ 火花）": 47,
        "音爆之形（不死途）": 48,
    },
    "侵隧洞穴(遗器本)": {
        "霜风之径（冰套/ 风套）": 49,
        "迅拳之径（物理套/ 击破套）": 50,
        "漂泊之径（治疗套/ 快枪手）": 51,
        "睧治之径（铁卫套/ 量子套）": 52,
        "圣骸之径（防御套/ 雷套）": 53,
        "野熓之径（火套/ 虚数套）": 54,
        "药使之径（生命套/ 速度套）": 55,
        "幽嗾之径（追击套/ dot套）": 56,
        "梦潜之径（负面套/ 新击破套）": 57,
        "勇骑之径（铁骑套/ 勇烈套）": 58,
        "迷识之径（司铎套/ 学者套）": 59,
        "弦歌之径（英雄套/ 诗人套）": 60,
        "霆涌之径（女武神/ 船长套）": 61,
        "隐救之径（救世套/ 隐士套）": 62,
        "魔占之径（少女套/ 占卜者套）": 63,
    },
    "饰品提取": {
        "獎金追忆（零号/ 千星）": 64,
        "西风丛中（永恒/ 天国）": 65,
        "月下朱殷（妖诡/ 沉欢）": 66,
        "纷争不休（拾骨地/ 巨树）": 67,
        "螨虫饥肠（露莎卡/ 蒙乐园）": 68,
        "永恒笑剧（寿龟/ 劫火）": 69,
        "伴你入眠（茛冈尼亚/ 高天神国）": 70,
        "天剑如雨（苍穹/ 匹诺康尼）": 71,
        "荮果盘生（繁星/ 龙骨）": 72,
        "百年冻土（贝洛伯格/ 萨尔索图）": 73,
        "温柔话语（公会/ 差分机）": 74,
        "浴火钢心（盗贼/ 翁瓦克）": 75,
        "坚城不倒（太空/ 仙舟）": 76,
    },
    "历战余响": {
        "毁灭的开端（末日兽）": 77,
        "寒潮的落幕（可可利亚，虚妄之母）": 78,
        "不死的神实（幻胀）": 79,
        "蛇星的旧来（碎星王虫）": 80,
        "尘梦的赞礼（「齐响诗班」神主日）": 81,
        "心兽的战场（「飞霄」之影）": 82,
        "晨昏的回瞳（至高，至阳，天空的化身）": 83,
        "铁驹的锈宫（反造物主，流溢之恨）": 84,
    },
}
