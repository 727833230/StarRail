import json
import os
from typing import Any, Dict


class ConfigManager:
    """配置管理器"""

    def __init__(self, config_path="user_config.json"):
        self.config_path = config_path
        self.config = self.load_config()

    def load_config(self) -> Dict:
        """加载配置文件"""
        default_config = self._get_default_config()

        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    saved_config = json.load(f)
                    default_config.update(saved_config)
                    print("已加载用户配置")
            except Exception as e:
                print(f"加载配置文件失败: {e}")

        return default_config

    def _get_default_config(self) -> Dict:
        """获取默认配置"""
        return {
            "use_reserve_power": False,  # 是否使用后备开拓力（单次上限300点）
            "use_fuel": False,  # 是否使用燃料（单次上限5个）
            "fuel_limit": 5,  # 燃料使用上限（单位：个）
            "auto_decompose": False,  # 是否自动锁定五星双爆遗器（防止误分解）
            "teleport": False,  # 清体力前是否传送至任意锚点
            "game_path": self._find_game_path(),  # 游戏启动器路径
            "select_support": 1,  # 是否开启支援角色
            "selected_role": 1,  # 选择的支援角色编号（1:遐蝶, 2:飞霄, 3:白厄）
            "collect_Support_rewards": False,  # 是否领取支援奖励（每日）
            "craft_items": False,  # 是否合成物品
            "enable_echoing_war": False,  # 是否挑战历战余响（周本）

            "enable_visible_log": True,  # 启动游戏时是否开启游戏内可视日志

            "claim_dispatch_reward": True,  # 是否领取派遣奖励（默认开启）

            "selected_fuben_type": "模拟宇宙",  # 选择的副本类型
            "selected_fuben_name": "翁瓦克",  # 选择的副本名称
            "selected_fuben_id": 22,
            "last_selected_拟造花萼(金)": "藏珍之蕾（信用点）",
            "last_selected_拟造花萼(赤)": "同谐之蕾",
            "last_selected_侵蚀隧洞(遗器本)": "勇骑之径（铁骑套 / 勇烈套）",
            "last_selected_饰品提取": "浴火钢心（盗贼 / 翁瓦克）",
            "last_selected_历战余响": "尘梦的赞礼（「齐响诗班」神主日）",

            # 新增UI配置项
            "enable_support_role": False,  # 是否启用支援角色（UI使用）
            "selected_support_role": "卡芙卡",  # 选择的支援角色字符串（UI使用）
            "support_friend_name": "",  # 好友名称
            "support_role_mapping": {},  # 支援角色映射 {角色数字ID: 图片文件名}
            "support_role_names": {},  # 支援角色显示名称 {角色数字ID: 显示名称}

        }

    def _find_game_path(self) -> str:
        """自动查找游戏路径"""
        common_paths = [
            "D:/StarRail/StarRail.exe",
            "C:/Program Files/StarRail/StarRail.exe",
            "E:/StarRail/StarRail.exe",
        ]
        for path in common_paths:
            if os.path.exists(path):
                return path
        return "D:/StarRail/StarRail.exe"

    def save_config(self) -> bool:
        """保存配置到文件"""
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=4)
            print("配置已保存")
            return True
        except Exception as e:
            print(f"保存配置失败: {e}")
            return False

    def get(self, key: str, default=None):
        return self.config.get(key, default)

    def set(self, key: str, value):
        self.config[key] = value
        self.save_config()

    def update(self, updates: Dict):
        self.config.update(updates)
        self.save_config()