from collections import deque
from typing import Dict, Any
from task_manager import Task
from game_controller import GameStateChecker, ImageRecognitionHelper, MouseController, GameController
import time
import os

Img_Path = "D:/StarRail/StarRail/img"  # 默认图片路径


class TaskBuilder:
    """任务构建器 - 根据用户配置构建任务队列"""

    # 副本类型映射
    DUNGEON_TYPE_MAPPING = {
        "拟造花萼(金)": {"type_img": "type_1.png", "subdir": "Basic_Materials"},
        "拟造花萼(赤)": {"type_img": "type_2.png", "subdir": "Gifted_Materials"},
        "凝滞之影": {"type_img": "type_3.png", "subdir": "Upgrade_Materials"},
        "侵蚀隧洞": {"type_img": "type_4.png", "subdir": "Remnants"},
        "饰品提取": {"type_img": "type_5.png", "subdir": "Decorations"},
        "历战余响": {"type_img": "type_6.png", "subdir": "Week_Instanced"},
    }

    # 支援角色图片映射
    SUPPORT_ROLE_IMAGES = []  # 将在初始化时填充


    def __init__(self, config: Dict[str, Any], task_manager=None):
        # 初始化支援角色图片列表（如果为空）
        if len(TaskBuilder.SUPPORT_ROLE_IMAGES) == 0:
            self._load_support_role_images()

        self.config = config
        self.task_manager = task_manager
        self.tasks = deque()
        self.time_out = 0
        self.task_start_time = None

        # 体力记录变量
        self.current_stamina = 0
        self.reserve_stamina = 0

        # 窗口管理标志
        self._window_maximized = False

        # 挑战次数记录
        self.current_per_challenge = 0
        self.current_num_challenges = 0

        # 历战余响记录
        self.echoing_war_remaining_attempts = 0
        self.echoing_war_stamina_cost = 0

        # 已完成挑战次数记录
        self.completed_challenges = 0

        # 体力不足时跳过副本任务的标志
        self.skip_dungeon = False

    def _load_support_role_images(self):
        """加载支援角色图片列表"""
        share_dir = os.path.join(Img_Path, "battle_img", "share")
        if os.path.exists(share_dir):
            files = [f for f in os.listdir(share_dir) if f.lower().endswith('.png')]
            files.sort()  # 按字母顺序排序
            TaskBuilder.SUPPORT_ROLE_IMAGES = files
            pass
        else:
            print(f"警告: 支援角色图片目录不存在: {share_dir}")
            TaskBuilder.SUPPORT_ROLE_IMAGES = []

    def get_support_role_image(self, role_id: int) -> str:
        """根据角色ID获取对应的图片文件名

        Args:
            role_id: 角色编号（1-5）

        Returns:
            图片文件名，如 'Acheron.png'
        """
        # 优先使用用户配置的映射
        mapping = self.config.get("support_role_mapping", {})
        if isinstance(mapping, dict) and str(role_id) in mapping:
            return mapping[str(role_id)]
        elif isinstance(mapping, dict) and role_id in mapping:
            return mapping[role_id]

        # 硬编码的默认图片映射（修改为你需要的图片文件名）
        DEFAULT_IMAGE_MAPPING =  {
            1: "Kafka.png",  # 卡芙卡
            2: "Jingliu.png",  # 镜流
            3: "Blade.png",  # 刃
            4: "DanHengImbibitorLunae.png",  # 丹恒·饮月
            5: "JingYuan.png",  # 景元
            6: "Seele.png",  # 希儿
            7: "SilverWolf.png",  # 银狼
            8: "Luocha.png",  # 罗刹
            9: "Bronya.png",  # 布洛妮娅
            10: "Himeko.png",  # 姬子
            11: "Welt.png",  # 瓦尔特
            12: "Clara.png",  # 克拉拉
            13: "Yanqing.png",  # 彦卿
            14: "Bailu.png",  # 白露
            15: "Gepard.png",  # 杰帕德
            16: "March7th.png",  # 三月七（冰）
            17: "March7thImaginary.png",  # 三月七（虚数）
            18: "March7thNascentSpring.png",  # 三月七「冬去煦至」
            19: "DanHeng.png",  # 丹恒
            20: "Serval.png",  # 希露瓦
            21: "Pela.png",  # 佩拉
            22: "Arlan.png",  # 阿兰
            23: "Asta.png",  # 艾丝妲
            24: "Herta.png",  # 黑塔
            25: "Natasha.png",  # 娜塔莎
            26: "Sampo.png",  # 桑博
            27: "Hook.png",  # 虎克
            28: "Sushang.png",  # 素裳
            29: "Qingque.png",  # 青雀
            30: "Yukong.png",  # 驭空
            31: "Luka.png",  # 卢卡
            32: "Guinaifen.png",  # 桂乃芬
            33: "Hanya.png",  # 寒鸦
            34: "Xueyi.png",  # 雪衣
            35: "Misha.png",  # 米沙
            36: "Gallagher.png",  # 加拉赫
            37: "Lynx.png",  # 玲可
            38: "Moze.png",  # 貊泽
            39: "BlackSwan.png",  # 黑天鹅
            40: "Sparkle.png",  # 花火
            41: "Acheron.png",  # 黄泉
            42: "Aventurine.png",  # 砂金
            43: "Robin.png",  # 知更鸟
            44: "Boothill.png",  # 波提欧
            45: "Firefly.png",  # 流萤
            46: "FireflySpringMissive.png",  # 流萤「春日手信」
            47: "Jade.png",  # 翡翠
            48: "Jiaoqiu.png",  # 椒丘
            49: "Yunli.png",  # 云璃
            50: "Feixiao.png",  # 飞霄
            51: "Lingsha.png",  # 灵砂
            52: "Rappa.png",  # 乱破
            53: "Sunday.png",  # 星期日
            54: "Fugue.png",  # 忘归人
            55: "Aglaea.png",  # 阿格莱雅
            56: "TheHerta.png",  # 大黑塔
            57: "Mydei.png",  # 万敌
            58: "Tribbie.png",  # 缇宝
            59: "Anaxa.png",  # 那刻夏
            60: "Castorice.png",  # 遐蝶
            61: "Hyacine.png",  # 风堇
            62: "Cipher.png",  # 赛飞儿
            63: "Phainon.png",  # 白厄（未找到对应图片）
            64: "Cerydra.png",  # 刻律德菈
            65: "Hysilens.png",  # 海瑟音
            66: "Evernight.png",  # 长夜月
            67: "Cyrene.png",  # 昔涟
            68: "YaoGuang.png",  # 爻光
            69: "Sparxie.png",  # 火花（未找到对应图片）
            70: "",  # 不死途
            71: "DanHengPermansorTerrae.png",  # 丹恒·腾荒
            72: "Archer.png",  # Archer
            73: "Saber.png",  # Saber
            74: "CaelumDestruction.png",  # 穹(毁灭)
            75: "CaelumPreservation.png",  # 穹(存护)
            76: "CaelumImaginary.png",  # 穹(同谐)
            77: "CaelumRemembrance.png",  # 穹(记忆)
            78: "StelleDestruction.png",  # 星(毁灭)
            79: "StellePreservation.png",  # 星(存护)
            80: "StelleImaginary.png",  # 星(同谐)
            81: "StelleRemembrance.png",  # 星(记忆)
            82: "TopazandNumby.png",  # 托帕&账账
            83: "RuanMei.png",  # 阮·梅
            84: "RuanMeiPlumblossomLetter.png",  # 阮·梅「雪绽梅笺」
            85: "DrRatio.png",  # 真理医生
            86: "Argenti.png",  # 银枝
            87: "Huohuo.png",  # 藿藿
            88: "FuXuan.png",  # 符玄
        }

        if role_id in DEFAULT_IMAGE_MAPPING:
            return DEFAULT_IMAGE_MAPPING[role_id]

        # 默认映射：使用图片列表中的顺序
        if not TaskBuilder.SUPPORT_ROLE_IMAGES:
            self._load_support_role_images()

        if not TaskBuilder.SUPPORT_ROLE_IMAGES:
            return "Acheron.png"  # 默认

        # role_id 1 对应第一个图片，以此类推
        idx = (role_id - 1) % len(TaskBuilder.SUPPORT_ROLE_IMAGES)
        return TaskBuilder.SUPPORT_ROLE_IMAGES[idx]

    def build_tasks(self) -> deque:
        """根据用户配置构建任务队列"""

        # 1. 登录游戏
        self.tasks.append(Task("登录游戏", self._task_launch_game, self.task_manager))

        # 2. 领取月卡
        self.tasks.append(Task("领取月卡", self._task_Get_monthly_card, self.task_manager))

        # 检测剩余体力

        # 3. 领取支援奖励（可选）
        if self.config.get("collect_Support_rewards", False):
            self.tasks.append(Task("领取支援奖励", self._task_claim_support_reward, self.task_manager))

        # 领取派遣奖励(可选)
        if self.config.get("claim_dispatch_reward", True):
            self.tasks.append(Task("领取派遣奖励", self._task_claim_dispatch_reward, self.task_manager))



        self.tasks.append(Task("检测剩余体力", self._task_check_stamina, self.task_manager))

        # 查询历战余响剩余次数（如果启用）
        if self.config.get("enable_echoing_war", False):
            self.tasks.append(Task("查询历战余响剩余次数", self._task_check_echoing_war_attempts, self.task_manager))
            self.tasks.append(Task("挑战历战余响", self._task_echoing_war, self.task_manager))

        # 预计算副本挑战次数（体力不足则跳过后续副本任务）
        self.tasks.append(Task("计算副本挑战次数", self._task_pre_calculate_challenges, self.task_manager))

        selected_fuben = self.config.get("selected_fuben_id", 1)

        # 6. 选择副本（体力检查在任务执行时进行）
        self.tasks.append(Task("选择副本", self._task_select_dungeon, self.task_manager, selected_fuben))

        # 7. 设置挑战次数并进入队伍配置界面
        self.tasks.append(Task("设置挑战次数", self._task_set_challenge_and_enter, self.task_manager))

        # 8. 选择支援角色（可选）
        if self.config.get("select_support", True):
            selected_role = self.config.get("selected_role", 1)
            self.tasks.append(Task("选择支援角色", self._task_select_support, self.task_manager, selected_role))

        # 9. 自动战斗
        self.tasks.append(Task("自动战斗", self._task_auto_battle, self.task_manager))

        # 11. 挑战历战余响（可选）
        if self.config.get("enable_echoing_war", False):
            self.tasks.append(Task("挑战历战余响", self._task_echoing_war, self.task_manager))

        if self.config.get("craft_items", False):
            craft_config = self.config.get("craft_config", {})
            self.tasks.append(Task("合成物品", self._task_craft_items, self.task_manager, craft_config))
            
        # 11. 领取委托奖励
        if self.config.get("auto_claim_reward", True):
            self.tasks.append(Task("领取委托奖励", self._task_claim_reward, self.task_manager))

        # 12. 结束
        self.tasks.append(Task("任务结束", self._task_finish, self.task_manager))

        return self.tasks

    def start_task(self):
        """开始任务时调用"""
        self.task_start_time = time.time()
        self.time_out = 0  # 重置超时记录

    def check_timeout(self, limit=20):
        if self.task_start_time is None:
            return False
        elapsed = time.time() - self.task_start_time
        if elapsed > limit:
            self.time_out = max(self.time_out, elapsed - limit)
            return True
        return False

    def _extract_location_coords(self, location):
        """统一提取位置坐标，支持元组和对象两种格式"""
        try:
            if isinstance(location, tuple):
                if len(location) == 2:
                    x, y = location
                    return x, y, 0, 0
                elif len(location) == 4:
                    left, top, width, height = location
                    return left, top, width, height
                else:
                    return 0, 0, 0, 0
            elif hasattr(location, 'left') and hasattr(location, 'top'):
                left = location[0]
                top = location[1]
                width = getattr(location, 'width', 0)
                height = getattr(location, 'height', 0)
                return left, top, width, height
            else:
                return 0, 0, 0, 0
        except Exception:
            return 0, 0, 0, 0

    def _get_stamina_cost(self, fuben_id: int) -> int:
        """根据副本ID获取体力消耗（根据用户提供的类型映射）"""
        if 1 <= fuben_id <= 20:
            return 10  # 拟造花萼(金/赤) 消耗10体力
        elif 21 <= fuben_id <= 48:
            return 30  # 凝滞之影 消耗30体力
        elif 49 <= fuben_id <= 76:
            return 40  # 侵蚀隧洞/饰品提取 消耗40体力
        elif 77 <= fuben_id <= 84:
            return 30  # 历战余响 消耗30体力
        else:
            return 40  # 默认40体力

    def _get_dungeon_type_from_id(self, fuben_id: int) -> str:
        """根据副本ID获取副本类型（根据图片文件夹结构）"""
        if 1 <= fuben_id <= 3:
            return "拟造花萼(金)"
        elif 4 <= fuben_id <= 20:
            return "拟造花萼(赤)"
        elif 21 <= fuben_id <= 48:
            return "凝滞之影"
        elif 49 <= fuben_id <= 63:
            return "侵蚀隧洞"
        elif 64 <= fuben_id <= 76:
            return "饰品提取"
        elif 77 <= fuben_id <= 84:
            return "历战余响"
        else:
            return "未知类型"

    def _get_dungeon_position(self, fuben_id: int):
        """
        根据副本ID获取在副本列表中的位置（坐标或样片索引）
        返回样片索引(1-5)和垂直偏移量
        """
        # 每个类型内的副本索引（根据新的类型映射）
        if 1 <= fuben_id <= 3:  # 拟造花萼(金) 1-3
            index_in_type = fuben_id - 1
            sample_index = (index_in_type % 5) + 1  # 使用1-5样片循环
            y_offset = (index_in_type // 5) * 150  # 每5个副本向下滚动150像素
        elif 4 <= fuben_id <= 20:  # 拟造花萼(赤) 4-20
            index_in_type = fuben_id - 4
            sample_index = (index_in_type % 5) + 1
            y_offset = (index_in_type // 5) * 150
        elif 21 <= fuben_id <= 48:  # 凝滞之影 21-48
            index_in_type = fuben_id - 21
            sample_index = (index_in_type % 5) + 1
            y_offset = (index_in_type // 5) * 150
        elif 49 <= fuben_id <= 63:  # 侵蚀隧洞 49-63
            index_in_type = fuben_id - 49
            sample_index = (index_in_type % 5) + 1
            y_offset = (index_in_type // 5) * 150
        elif 64 <= fuben_id <= 76:  # 饰品提取 64-76
            index_in_type = fuben_id - 64
            sample_index = (index_in_type % 5) + 1
            y_offset = (index_in_type // 5) * 150
        elif 77 <= fuben_id <= 84:  # 历战余响 77-84
            index_in_type = fuben_id - 77
            sample_index = (index_in_type % 5) + 1
            y_offset = (index_in_type // 5) * 150
        else:
            sample_index = 1
            y_offset = 0

        return sample_index, y_offset

    def _get_subdir_from_id(self, fuben_id: int) -> str:
        """根据副本ID获取图片子目录（根据实际图片文件位置）"""
        # 根据实际图片文件位置确定子目录
        if 1 <= fuben_id <= 3:
            return "Basic_Materials"
        elif 4 <= fuben_id <= 20:
            return "Gifted_Materials"
        elif 21 <= fuben_id <= 48:
            return "Upgrade_Materials"
        elif 49 <= fuben_id <= 63:
            return "Remnants"
        elif 64 <= fuben_id <= 76:
            return "Decorations"
        elif 77 <= fuben_id <= 84:
            return "Week_Instanced"
        else:
            return "Basic_Materials"  # 默认

    def _get_max_challenges_per_set(self, fuben_id: int) -> int:
        """根据副本ID获取单次最大挑战次数"""
        dungeon_type = self._get_dungeon_type_from_id(fuben_id)
        if dungeon_type in ["拟造花萼(金)", "拟造花萼(赤)"]:
            return 24  # 类型一和二最大24次
        elif dungeon_type == "凝滞之影":
            return 8   # 类型三最大8次
        elif dungeon_type in ["侵蚀隧洞", "饰品提取"]:
            return 6   # 类型四和五最大6次
        elif dungeon_type == "历战余响":
            return 8   # 类型六最大8次（假设）
        else:
            return 6   # 默认

    def _calculate_optimal_challenge_sets(self, fuben_id: int, total_stamina: int) -> list:
        """
        计算最优挑战次数分配方案
        :param fuben_id: 副本ID
        :param total_stamina: 总可用体力（普通+后备）
        :return: 每次设置的挑战次数列表，如[15, 15]表示分两次，每次15次
        """
        stamina_cost = self._get_stamina_cost(fuben_id)
        max_per_set = self._get_max_challenges_per_set(fuben_id)

        # 计算最大可挑战次数
        if stamina_cost == 0:
            return []
        max_challenges = total_stamina // stamina_cost
        if max_challenges <= 0:
            return []

        # 如果总次数不超过单次最大，直接返回
        if max_challenges <= max_per_set:
            return [max_challenges]

        # 计算最小设置次数
        min_sets = (max_challenges + max_per_set - 1) // max_per_set  # ceil除法

        # 尝试寻找最优设置次数
        best_sets = None
        best_balance_score = float('inf')

        # 从最小设置次数开始，尝试减少设置次数（更均衡）
        for sets in range(min_sets, 0, -1):
            # 分配挑战次数：前 max_challenges % sets 次为 ceil(max_challenges/sets)，其余为 floor
            base = max_challenges // sets
            remainder = max_challenges % sets
            distribution = []
            for i in range(sets):
                if i < remainder:
                    distribution.append(base + 1)
                else:
                    distribution.append(base)

            # 检查是否超过单次最大限制
            if max(distribution) > max_per_set:
                continue  # 此方案不可行

            # 计算均衡分数：方差越小越均衡
            avg = sum(distribution) / len(distribution)
            variance = sum((x - avg) ** 2 for x in distribution) / len(distribution)
            balance_score = variance

            # 同时考虑设置次数越少越好，给予权重
            # 设置次数权重：每多一次设置增加惩罚
            sets_penalty = (sets - 1) * 0.1  # 轻微惩罚

            total_score = balance_score + sets_penalty

            if total_score < best_balance_score:
                best_balance_score = total_score
                best_sets = distribution

        # 如果没找到可行方案（应该不会），回退到最小设置次数方案
        if best_sets is None:
            # 最小设置次数方案：前min_sets-1次为max_per_set，最后一次为剩余次数
            distribution = [max_per_set] * (min_sets - 1)
            last = max_challenges - (min_sets - 1) * max_per_set
            if last > 0:
                distribution.append(last)
            best_sets = distribution

        # 确保所有次数为正
        best_sets = [x for x in best_sets if x > 0]
        return best_sets

    def _calculate_optimal_challenge_pair(self, fuben_id: int, total_stamina: int) -> tuple:
        """
        计算最优挑战次数分配方案，返回单次挑战次数和挑战次数
        :param fuben_id: 副本ID
        :param total_stamina: 总可用体力（普通+后备）
        :return: (单次挑战次数, 挑战次数) 元组，两者相乘等于总挑战次数
        """
        stamina_cost = self._get_stamina_cost(fuben_id)
        max_per_set = self._get_max_challenges_per_set(fuben_id)

        # 计算最大可挑战次数
        if stamina_cost == 0:
            return (0, 0)
        total_challenges = total_stamina // stamina_cost
        if total_challenges <= 0:
            return (0, 0)

        # 如果总次数不超过单次最大，直接返回
        if total_challenges <= max_per_set:
            return (total_challenges, 1)

        # 寻找最优的单次挑战次数和挑战次数
        # 目标：找到 per_challenge * num_challenges = total_challenges
        # 约束：per_challenge <= max_per_set
        # 优先选择 per_challenge 最大（即 num_challenges 最小）的方案

        best_per_challenge = 0
        best_num_challenges = 0

        # 遍历所有可能的挑战次数（num_challenges）
        # 最小挑战次数：ceil(total_challenges / max_per_set)
        # 最大挑战次数：total_challenges（当 per_challenge=1 时）
        min_num = (total_challenges + max_per_set - 1) // max_per_set
        max_num = total_challenges

        for num_challenges in range(min_num, max_num + 1):
            # 检查 total_challenges 是否能被 num_challenges 整除
            if total_challenges % num_challenges == 0:
                per_challenge = total_challenges // num_challenges
                if per_challenge <= max_per_set:
                    # 这是一个可行解
                    # 由于我们按 num_challenges 递增遍历，后面会有更小的 per_challenge
                    # 所以第一个找到的可行解就是 per_challenge 最大的解
                    # 因为 per_challenge = total_challenges / num_challenges
                    # num_challenges 越小，per_challenge 越大
                    best_per_challenge = per_challenge
                    best_num_challenges = num_challenges
                    break

        # 如果找到了可行解，返回
        if best_per_challenge > 0:
            return (best_per_challenge, best_num_challenges)

        # 如果没有找到精确解（理论上应该总是能找到，因为至少 per_challenge=1 是可行的）
        # 但为了安全，返回一个接近的解
        # 这里返回单次最大挑战次数和相应的挑战次数
        per_challenge = max_per_set
        num_challenges = (total_challenges + max_per_set - 1) // max_per_set
        return (per_challenge, num_challenges)

    def _select_challenge_count_and_enter(self, task_manager, fuben_id: int, per_challenge: int):
        """
        在次数选择界面中选择挑战次数并进入队伍配置界面
        :param task_manager: 任务管理器
        :param fuben_id: 副本ID
        :param per_challenge: 单次挑战次数（来自 _calculate_optimal_challenge_pair）
        :return: True if success, False otherwise
        """
        from game_controller import ImageRecognizer
        import pyautogui

        print(f"设置挑战次数: {per_challenge}次")

        from game_controller import GameStateChecker
        scene = GameStateChecker.get_current_interface()
        if scene not in ["次数选择1", "次数选择2"]:
            time.sleep(2)
            scene = GameStateChecker.get_current_interface()
            if scene not in ["次数选择1", "次数选择2"]:
                print(f"错误: 当前界面不是次数选择界面，而是: {scene}")
                return False

        cishu_2_path = f"{Img_Path}/battle_img/cishu_2.png"
        found, location = ImageRecognizer.find_image_on_game_window(cishu_2_path, confidence=0.8)
        if not found:
            cishu_1_path = f"{Img_Path}/battle_img/cishu_1.png"
            found, location = ImageRecognizer.find_image_on_game_window(cishu_1_path, confidence=0.8)
            if not found:
                print("错误: 未找到次数选择按钮")
                return False

        left, top, width, height = self._extract_location_coords(location)
        click_x = left + width // 2
        click_y = top + height // 2

        click_count = per_challenge - 1
        if click_count > 0:
            for i in range(click_count):
                pyautogui.click(click_x, click_y)
                time.sleep(0.3)

        time.sleep(1)

        dungeon_type = self._get_dungeon_type_from_id(fuben_id)
        if dungeon_type == "饰品提取":
            tiqu_path = f"{Img_Path}/battle_img/tiqu.png"
            found, location = ImageRecognizer.find_image_on_game_window(tiqu_path, confidence=0.8)
            if found:
                left, top, width, height = self._extract_location_coords(location)
                tiqu_x = left + width // 2
                tiqu_y = top + height // 2
                pyautogui.click(tiqu_x, tiqu_y)
                time.sleep(2)
            return True

        battle_path = f"{Img_Path}/battle_img/battle.png"
        found, location = ImageRecognizer.find_image_on_game_window(battle_path, confidence=0.8)
        if not found:
            print("错误: 未找到战斗开始按钮")
            return False

        left, top, width, height = self._extract_location_coords(location)
        battle_x = left + width // 2
        battle_y = top + height // 2
        pyautogui.click(battle_x, battle_y)

        time.sleep(2)

        scene = GameStateChecker.get_current_interface()
        if scene != "队伍配置":
            print(f"警告: 点击后未进入队伍配置界面，当前界面: {scene}")
        return True

    # ==================== 任务具体实现 ====================

    def _task_launch_game(self, task_manager):
        """检查是否进入游戏（稳定到达可操作界面后才完成）"""
        print("启动登录...")
        try:
            from game_controller import ImageRecognizer
            import win32gui
            import win32con

            hwnd = ImageRecognizer.get_game_hwnd()
            if hwnd and win32gui.IsWindow(hwnd):
                if win32gui.IsIconic(hwnd):
                    win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
                    time.sleep(0.3)
                win32gui.ShowWindow(hwnd, win32con.SW_MAXIMIZE)
                win32gui.SetForegroundWindow(hwnd)
                time.sleep(0.3)
                if not self._window_maximized:
                    self._window_maximized = True
            else:
                self._window_maximized = False
        except Exception as e:
            print(f"窗口最大化失败: {e}")
            self._window_maximized = False

        scene = GameStateChecker.get_current_interface()

        if scene == "未找到界面":
            time.sleep(0.5)
            return False

        if scene == "登录":
            task_manager.script_click(960, 1010)
            time.sleep(0.5)
            return False

        return True
    def _task_Get_monthly_card(self, task_manager):
        """检查是否有月卡并领取"""
        print("领取月卡...")
        scene = GameStateChecker.get_current_interface()

        if scene == "未找到界面":
            time.sleep(0.5)
            return False

        if scene == "月卡":
            task_manager.script_click(960, 1010)
            time.sleep(0.5)
            return False

        return True

    # module/task_builder.py

    def go_to_scene(self, goal_scene, task_manager):
        """
        返回指定界面
        """
        max_attempts = 20
        attempt = 0

        strategies = {
            "主界面": {
                "主页": lambda: task_manager.script_press("esc"),
                "索引": lambda: task_manager.script_press("esc"),
                "派遣": lambda: task_manager.script_press("esc"),
                "合成": lambda: task_manager.script_press("esc"),
                "勋礼": lambda: task_manager.script_press("esc"),
                "地图": lambda: task_manager.script_press("esc"),
                "标签": lambda: task_manager.script_press("esc"),
                "队伍配置": lambda: task_manager.script_press("esc"),
                "次数选择1": lambda: task_manager.script_press("esc"),
                "次数选择2": lambda: task_manager.script_press("esc"),
                "默认": lambda: task_manager.script_press("esc"),
            },
            "主页": {
                "主界面": lambda: task_manager.script_press("esc"),
                "索引": lambda: task_manager.script_press("esc"),
                "派遣": lambda: task_manager.script_press("esc"),
                "合成": lambda: task_manager.script_press("esc"),
                "勋礼": lambda: task_manager.script_press("esc"),
                "地图": lambda: task_manager.script_press("esc"),
                "队伍配置": lambda: task_manager.script_press("esc"),
                "次数选择1": lambda: task_manager.script_press("esc"),
                "次数选择2": lambda: task_manager.script_press("esc"),
                "标签": lambda: task_manager.script_press("esc"),
                "默认": lambda: task_manager.script_press("esc"),
            },
            "索引": {
                "主界面": lambda: self.homepage_click(task_manager, 1340, 745, image_path=f"{Img_Path}/Homepage_img/suoyin.png"), # ✅ 改为 lambda
                "主页": lambda: self.homepage_click(task_manager, 1340, 745, image_path=f"{Img_Path}/Homepage_img/suoyin.png"),
                "勋礼": lambda: self.homepage_click(task_manager, 1340, 745, image_path=f"{Img_Path}/Homepage_img/suoyin.png"),
                "合成": lambda: self.homepage_click(task_manager, 1340, 745, image_path=f"{Img_Path}/Homepage_img/suoyin.png"),
                "派遣": lambda: self.homepage_click(task_manager, 1340, 745, image_path=f"{Img_Path}/Homepage_img/suoyin.png"),
                "地图": lambda: self.homepage_click(task_manager, 1340, 745, image_path=f"{Img_Path}/Homepage_img/suoyin.png"),
                "标签": lambda: self.homepage_click(task_manager, 1340, 745, image_path=f"{Img_Path}/Homepage_img/suoyin.png"),
                "默认": lambda: self.homepage_click(task_manager, 1340, 745, image_path=f"{Img_Path}/Homepage_img/suoyin.png"),
            },
            "勋礼": {
                "主界面": lambda: self.homepage_click(task_manager,1470, 620, image_path=f"{Img_Path}/Homepage_img/reward_button.png"),
                "主页": lambda: self.homepage_click(task_manager,1470, 620, image_path=f"{Img_Path}/Homepage_img/reward_button.png"),
                "索引": lambda: self.homepage_click(task_manager,1470, 620, image_path=f"{Img_Path}/Homepage_img/reward_button.png"),
                "合成": lambda: self.homepage_click(task_manager,1470, 620, image_path=f"{Img_Path}/Homepage_img/reward_button.png"),
                "派遣": lambda: self.homepage_click(task_manager,1470, 620, image_path=f"{Img_Path}/Homepage_img/reward_button.png"),
                "地图": lambda: self.homepage_click(task_manager,1470, 620, image_path=f"{Img_Path}/Homepage_img/reward_button.png"),
                "标签": lambda: self.homepage_click(task_manager,1470, 620, image_path=f"{Img_Path}/Homepage_img/reward_button.png"),
                "默认": lambda: self.homepage_click(task_manager,1470, 620, image_path=f"{Img_Path}/Homepage_img/reward_button.png"),
            },
            "地图": {
                "主界面": lambda: task_manager.script_press("m"),
                "索引": lambda: self.goto_map(task_manager),
                "派遣": lambda: self.goto_map(task_manager),
                "合成": lambda: self.goto_map(task_manager),
                "勋礼": lambda: self.goto_map(task_manager),
                "主页": lambda: self.goto_map(task_manager),
                "标签": lambda: self.goto_map(task_manager),
                "默认": lambda: self.goto_map(task_manager),
            },
            "合成": {
                "主界面": lambda: self.homepage_click(task_manager,1600, 492, image_path=f"{Img_Path}/Homepage_img/hechen.png"),
                "主页": lambda: self.homepage_click(task_manager,1600, 492, image_path=f"{Img_Path}/Homepage_img/hechen.png"),
                "勋礼": lambda: self.homepage_click(task_manager,1600, 492, image_path=f"{Img_Path}/Homepage_img/hechen.png"),
                "索引": lambda: self.homepage_click(task_manager,1600, 492, image_path=f"{Img_Path}/Homepage_img/hechen.png"),
                "派遣": lambda: self.homepage_click(task_manager,1600, 492, image_path=f"{Img_Path}/Homepage_img/hechen.png"),
                "地图": lambda: self.homepage_click(task_manager,1600, 492, image_path=f"{Img_Path}/Homepage_img/hechen.png"),
                "标签": lambda: self.homepage_click(task_manager,1600, 492, image_path=f"{Img_Path}/Homepage_img/hechen.png"),
                "默认": lambda: self.homepage_click(task_manager,1600, 492, image_path=f"{Img_Path}/Homepage_img/hechen.png"),
            },
            "派遣": {
                "主界面": lambda: self.homepage_click(task_manager,1730, 360, image_path=f"{Img_Path}/Homepage_img/Homepage_2.png"),
                "主页": lambda: self.homepage_click(task_manager,1730, 360, image_path=f"{Img_Path}/Homepage_img/Homepage_2.png"),
                "勋礼": lambda: self.homepage_click(task_manager,1730, 360, image_path=f"{Img_Path}/Homepage_img/Homepage_2.png"),
                "索引": lambda: self.homepage_click(task_manager,1730, 360, image_path=f"{Img_Path}/Homepage_img/Homepage_2.png"),
                "合成": lambda: self.homepage_click(task_manager,1730, 360, image_path=f"{Img_Path}/Homepage_img/Homepage_2.png"),
                "地图": lambda: self.homepage_click(task_manager,1730, 360, image_path=f"{Img_Path}/Homepage_img/Homepage_2.png"),
                "标签": lambda: self.homepage_click(task_manager,1730, 360, image_path=f"{Img_Path}/Homepage_img/Homepage_2.png"),
                "默认": lambda: self.homepage_click(task_manager,1730, 360, image_path=f"{Img_Path}/Homepage_img/Homepage_2.png"),
            },
            "标签": {
                "主界面": lambda: self.label_click(task_manager),
                "主页": lambda: self.label_click(task_manager),
                "勋礼": lambda: self.label_click(task_manager),
                "索引": lambda: self.label_click(task_manager),
                "合成": lambda: self.label_click(task_manager),
                "地图": lambda: self.label_click(task_manager),
                "派遣": lambda: self.label_click(task_manager),
                "默认": lambda: self.label_click(task_manager),
            },
        }

        while attempt < max_attempts:
            current_scene = GameStateChecker.get_current_interface()

            if current_scene == goal_scene:
                # print(f"已到达目标界面: {goal_scene}")
                return True

            strategy = strategies.get(goal_scene, {})
            action = strategy.get(current_scene, strategy.get("默认", lambda: None))

            if action:
                action()  # 执行 lambda 函数

            attempt += 1
            time.sleep(1)

        print(f"返回 {goal_scene} 失败")
        return False

    def goto_map(self, task_manager):
        self.go_to_scene("主界面", task_manager)
        task_manager.script_press("m")

    def homepage_click(self, task_manager, x=None, y=None, image_path=None):
        """在主页上点击指定位置或图片"""
        self.go_to_scene("主页", task_manager)

        if image_path:
            from game_controller import ImageRecognizer
            import time

            if ImageRecognizer.is_image_on_screen(image_path):
                position = ImageRecognizer.get_click_position(image_path)
                if position:
                    if isinstance(position, tuple):
                        if len(position) == 2:
                            click_x, click_y = position
                            task_manager.script_click(click_x, click_y)
                            time.sleep(0.5)
                            return True
                        elif len(position) == 4:
                            left, top, width, height = position
                            click_x = left + width // 2
                            click_y = top + height // 2
                            task_manager.script_click(click_x, click_y)
                            time.sleep(0.5)
                            return True
                    elif hasattr(position, 'left') and hasattr(position, 'top'):
                        click_x = position.left + position.width // 2
                        click_y = position.top + position.height // 2
                        task_manager.script_click(click_x, click_y)
                        time.sleep(0.5)
                        return True

        if x is not None and y is not None:
            task_manager.script_click(x, y)
            return True
        return False

    def label_click(self, task_manager):
        self.go_to_scene("主页", task_manager)
        task_manager.script_click(1750, 100)
        time.sleep(2)
        task_manager.script_click(1600, 140)

    def click_index_button(self, task_manager, button_index):
        """
        点击索引界面上的按钮
        button_index: 0-3 对应四个按钮 (360,210),(480,210),(600,210),(720,210)
        """
        x_coords = [360, 480, 600, 720]
        y_coord = 210
        if 0 <= button_index < len(x_coords):
            task_manager.script_click(x_coords[button_index], y_coord)
            time.sleep(1)
        else:
            print(f"错误: 按钮索引 {button_index} 超出范围")

    def go_to_dungeon_selection_from_index(self, task_manager):
        """从索引界面进入副本选择界面"""
        self.click_index_button(task_manager, 1)
        time.sleep(2)
        return True

    def select_dungeon_type(self, task_manager, dungeon_type):
        """选择副本类型 (已废弃，请使用 _select_dungeon_type_by_image)"""
        type_positions = {
            "拟造花萼(金)": (300, 300),
            "拟造花萼(赤)": (400, 300),
            "侵蚀隧洞": (500, 300),
            "饰品提取": (600, 300),
            "历战余响": (700, 300),
        }
        if dungeon_type in type_positions:
            x, y = type_positions[dungeon_type]
            task_manager.script_click(x, y)
            time.sleep(1)
            return True
        else:
            print(f"错误: 未知的副本类型 {dungeon_type}")
            return False

    def click_enter_button(self, task_manager):
        """点击副本旁边的'进入'按钮"""
        from game_controller import ImageRecognizer

        enter_path = f"{Img_Path}/enter.png"
        if ImageRecognizer.is_image_on_screen(enter_path):
            position = ImageRecognizer.get_click_position(enter_path)
            if position:
                try:
                    task_manager.script_click(position[0], position[1])
                    time.sleep(1)
                    return True
                except Exception as e:
                    print(f"错误: 点击进入按钮失败: {e}")

        return False

    def check_echoing_war(self, task_manager):
        """检查历战余响次数和体力（旧版，保留兼容）"""
        total_stamina = self.current_stamina + self.reserve_stamina
        if total_stamina < 60:
            print(f"体力不足60，无法挑战历战余响")
            return False

        remaining_attempts = GameController.get_number_from_region(
            region=(1500, 200, 100, 50),
            max_value=3,
            description="历战余响剩余次数"
        )

        if remaining_attempts <= 0:
            print(f"历战余响没有剩余次数，跳过")
            return False

        return self.enter_echoing_war_battle(task_manager)

    def enter_echoing_war_battle(self, task_manager):
        """进入历战余响战斗（旧版，保留兼容）"""
        if not self.go_to_scene("索引", task_manager):
            print("错误: 无法到达索引界面")
            return False

        self.click_index_button(task_manager, 3)
        time.sleep(2)

        fuben_id = 77
        dungeon_type = "历战余响"

        if not self._select_dungeon_type_by_image(task_manager, dungeon_type):
            print(f"错误: 无法选择副本类型 {dungeon_type}")
            return False

        if not self._find_dungeon_image_and_click_enter(task_manager, fuben_id, dungeon_type):
            print(f"错误: 无法找到历战余响副本 {fuben_id}")
            return False

        time.sleep(2)
        from game_controller import GameStateChecker
        scene = GameStateChecker.get_current_interface()
        if scene not in ["次数选择1", "次数选择2"]:
            print(f"警告: 未进入次数选择界面，当前界面: {scene}")
        return self._select_challenge_count_and_enter(task_manager, fuben_id, 1)

    def check_dungeon_attempts(self, task_manager, fuben_id):
        """检查副本进入次数和体力（旧版，保留兼容）"""
        dungeon_type = self._get_dungeon_type_from_id(fuben_id)
        stamina_cost = self._get_stamina_cost(fuben_id)

        total_stamina = self.current_stamina + self.reserve_stamina
        if total_stamina < stamina_cost:
            print(f"体力不足{stamina_cost}，无法进入{fuben_id}({dungeon_type})")
            return False

        if dungeon_type == "历战余响":
            remaining_attempts = GameController.get_number_from_region(
                region=(1500, 200, 100, 50),
                max_value=3,
                description=f"历战余响剩余次数 (副本{fuben_id})"
            )

            if remaining_attempts <= 0:
                print(f"历战余响副本{fuben_id}没有剩余次数，跳过")
                return False

        return True

    def click_if_exists(self, template_path, task_manager):
        """如果图片存在则点击"""
        from game_controller import ImageRecognizer
        if ImageRecognizer.is_image_on_screen(template_path):
            position = ImageRecognizer.get_click_position(template_path)
            if position:
                try:
                    if isinstance(position, tuple):
                        if len(position) == 2:
                            x, y = position
                            task_manager.script_click(x, y)
                            return True
                        elif len(position) == 4:
                            left, top, width, height = position
                            task_manager.script_click(left, top)
                            return True
                    elif hasattr(position, 'left') and hasattr(position, 'top'):
                        task_manager.script_click(position.left, position.top)
                        return True
                except Exception:
                    return False
        return False

    def _task_claim_dispatch_reward(self, task_manager):
        """领取派遣奖励"""
        self.go_to_scene("派遣", task_manager)
        if self.click_if_exists(f"{Img_Path}/mission_img/mission_reward.png", task_manager):
            time.sleep(1)
            task_manager.script_click(1500, 1000)  # 点击空白处
            return False
        else:
            return True
    def _task_claim_support_reward(self, task_manager):
        """领取支援奖励"""
        self.go_to_scene("标签", task_manager)
        if self.click_if_exists(f"{Img_Path}/label_img/reward.png", task_manager):
            time.sleep(1)
            task_manager.script_click(1000, 1000)   # 点击空白处
            return False
        else:
            return True

    def _task_craft_items(self, craft_config: Dict, task_manager):
        """合成物品"""
        self.go_to_scene("合成", task_manager)


    def _task_check_stamina(self, task_manager):
        """检测剩余体力任务"""
        from game_controller import GameController

        use_reserve = self.config.get("use_reserve_power", False)
        self.go_to_scene("地图", task_manager)

        if not use_reserve:
            stamina = GameController.get_current_stamina(False)
            if not self._validate_stamina(stamina, 0, 300):
                print(f"错误: 体力值校验失败，当前值: {stamina}")
                return False
            self.current_stamina = stamina
            self.reserve_stamina = 0
            task_manager.current_stamina = stamina
            task_manager.reserve_stamina = 0
            print(f"当前体力: {stamina}")
        else:
            stamina = GameController.get_current_stamina(False)
            reserve = GameController.get_current_stamina(True)
            if not self._validate_stamina(stamina, 0, 300):
                print(f"错误: 普通体力值校验失败，当前值: {stamina}")
                return False
            if not self._validate_stamina(reserve, 0, 2400):
                print(f"错误: 后备体力值校验失败，当前值: {reserve}")
                return False
            self.current_stamina = stamina
            self.reserve_stamina = reserve
            task_manager.current_stamina = stamina
            task_manager.reserve_stamina = reserve
            print(f"当前体力: {stamina}，后备体力: {reserve}")
        return True

    def _validate_stamina(self, value: int, min_val: int, max_val: int) -> bool:
        """校验体力值是否在有效范围内"""
        return min_val <= value <= max_val

    def _task_check_echoing_war_attempts(self, task_manager):
        """查询历战余响剩余次数并扣除相应体力"""
        from game_controller import GameController

        print("查询历战余响剩余次数...")

        if not self.go_to_scene("索引", task_manager):
            print("错误: 无法到达索引界面")
            return False

        self.go_to_dungeon_selection_from_index(task_manager)
        time.sleep(2)

        dungeon_type = "历战余响"
        if not self._select_dungeon_type_by_image(task_manager, dungeon_type):
            print(f"错误: 无法选择副本类型 {dungeon_type}")
            return False

        region = (890, 350, 32, 50)
        remaining_attempts = GameController.get_number_from_region(
            region=region,
            max_value=3,
            description="历战余响剩余次数"
        )

        stamina_per_attempt = 30
        required_stamina = remaining_attempts * stamina_per_attempt

        if remaining_attempts > 0:
            if self.current_stamina >= required_stamina:
                self.current_stamina -= required_stamina
            else:
                remaining_from_reserve = required_stamina - self.current_stamina
                self.current_stamina = 0
                self.reserve_stamina = max(0, self.reserve_stamina - remaining_from_reserve)

            task_manager.current_stamina = self.current_stamina
            task_manager.reserve_stamina = self.reserve_stamina
            self.echoing_war_stamina_cost = required_stamina
        else:
            self.echoing_war_stamina_cost = 0

        self.echoing_war_remaining_attempts = remaining_attempts

        task_manager.script_press("esc")
        time.sleep(1)
        task_manager.script_press("esc")
        time.sleep(1)

        print(f"历战余响剩余次数: {remaining_attempts}，扣除体力: {self.echoing_war_stamina_cost}")
        return True

    def _select_dungeon_type_by_image(self, task_manager, dungeon_type):
        """通过type_图片选择副本类型"""
        from game_controller import ImageRecognizer
        import pyautogui

        if dungeon_type not in self.DUNGEON_TYPE_MAPPING:
            return False

        type_info = self.DUNGEON_TYPE_MAPPING[dungeon_type]
        type_img_name = type_info["type_img"]
        type_img_path = f"{Img_Path}/instanced_choice_img/{type_info['subdir']}/{type_img_name}"

        max_scroll_attempts = 8
        for attempt in range(max_scroll_attempts):
            if ImageRecognizer.is_image_on_screen(type_img_path):
                position = ImageRecognizer.get_click_position(type_img_path)
                if position:
                    try:
                        left, top, width, height = self._extract_location_coords(position)
                        task_manager.script_click(left, top)
                        time.sleep(1)
                        return True
                    except Exception:
                        print(f"错误: 点击副本类型图片失败: {dungeon_type}")
                        return False

            pyautogui.moveTo(420, 540)
            time.sleep(0.3)
            for _ in range(10):
                pyautogui.scroll(-400)
                time.sleep(0.1)
            time.sleep(0.8)

        print(f"错误: 未找到副本类型: {dungeon_type}")
        return False

    def _scroll_dungeon_list(self, task_manager, direction="down", times=2, interval=0.1):
        """滚动副本列表
        direction: "up" 或 "down"
        times: 滚动次数（默认2次，短时间内多次滚动）
        interval: 每次滚动间隔（秒）
        """
        import pyautogui
        import time

        # 光标移动至（1200，850）后滚动滚轮键
        pyautogui.moveTo(1200, 850)
        time.sleep(0.5)

        scroll_amount = -500 if direction == "down" else 500
        for i in range(times):
            pyautogui.scroll(scroll_amount)
            time.sleep(interval)

        time.sleep(0.5)

    def _find_dungeon_image_and_click_enter(self, task_manager, fuben_id, dungeon_type):
        """查找副本图片并点击进入按钮"""
        from game_controller import ImageRecognizer

        if dungeon_type not in self.DUNGEON_TYPE_MAPPING:
            return False

        subdir = self._get_subdir_from_id(fuben_id)
        dungeon_img_path = f"{Img_Path}/instanced_choice_img/{subdir}/{fuben_id}.png"

        max_attempts = 10
        for attempt in range(max_attempts):
            found, location = ImageRecognizer.find_image_on_game_window(dungeon_img_path, confidence=0.8)
            if found:
                left, top, width, height = self._extract_location_coords(location)
                enter_img_path = f"{Img_Path}/enter.png"
                region_offset = (width, -40, 800, height + 80)

                success, _ = ImageRecognitionHelper.find_in_region(
                    base_image_path=dungeon_img_path,
                    target_image_path=enter_img_path,
                    region_offset=region_offset,
                    task_manager=task_manager,
                    confidence=0.8
                )
                if success:
                    time.sleep(0.5)
                    return True

            if attempt < max_attempts - 1:
                self._scroll_dungeon_list(task_manager, direction="down", times=15, interval=0.1)
                time.sleep(0.8)

        print(f"错误: 未找到副本图片: {dungeon_img_path}")
        return False

    def _select_echoing_war_dungeon(self, task_manager, fuben_id, skip_check=False):
        """单独处理历战余响副本选择"""
        print(f"选择历战余响副本: ID={fuben_id}")

        if not skip_check:
            if not self.check_dungeon_attempts(task_manager, fuben_id):
                print("历战余响副本没有剩余次数或体力不足，跳过")
                return False

        if not self.go_to_scene("索引", task_manager):
            print("错误: 无法到达索引界面")
            return False

        self.go_to_dungeon_selection_from_index(task_manager)

        dungeon_type = "历战余响"
        if not self._select_dungeon_type_by_image(task_manager, dungeon_type):
            print(f"错误: 无法选择副本类型 {dungeon_type}")
            return False

        if not self._find_dungeon_image_and_click_enter(task_manager, fuben_id, dungeon_type):
            print(f"错误: 无法找到历战余响副本 {fuben_id}")
            return False

        time.sleep(2)
        return True

    def _task_select_dungeon(self, task_manager, fuben_id=None):
        """选择副本并进入"""
        if self.skip_dungeon:
            return True

        if fuben_id is None:
            fuben_id = self.config.get("selected_fuben_id", 1)

        print(f"选择副本: ID={fuben_id}")
        dungeon_type = self._get_dungeon_type_from_id(fuben_id)

        if not self.go_to_scene("索引", task_manager):
            print("错误: 无法到达索引界面")
            return False

        self.go_to_dungeon_selection_from_index(task_manager)

        if not self._select_dungeon_type_by_image(task_manager, dungeon_type):
            print(f"错误: 无法选择副本类型 {dungeon_type}")
            return False

        if not self._find_dungeon_image_and_click_enter(task_manager, fuben_id, dungeon_type):
            print(f"错误: 无法找到副本 {fuben_id}")
            return False

        time.sleep(2)
        return True

    def _task_set_challenge_and_enter(self, task_manager):
        """设置挑战次数并进入队伍配置界面"""
        if self.skip_dungeon:
            return True

        fuben_id = self.config.get("selected_fuben_id", 1)
        return self._select_challenge_count_and_enter(task_manager, fuben_id, self.current_per_challenge)

    def _task_select_support(self, task_manager, role_id: int = 1):
        """选择支援角色"""
        if self.skip_dungeon:
            return True

        from game_controller import ImageRecognizer
        import pyautogui
        import json
        import os
        import easyocr
        import numpy as np
        reader = easyocr.Reader(['ch_sim', 'en'], gpu=True, verbose=False)

        print(f"选择支援角色: {role_id}")

        config_file_path = os.path.join(os.path.dirname(__file__), "user_config.json")
        support_friend_name = ""
        try:
            if os.path.exists(config_file_path):
                with open(config_file_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    support_friend_name = config.get("support_friend_name", "开拓者")
        except Exception:
            support_friend_name = ""

        zhiyuan1_path = os.path.join(Img_Path, "battle_img", "zhiyuan.png")
        list_Path = os.path.join(Img_Path, "battle_img", "list.png")

        for _ in range(10):
            position = ImageRecognizer.get_click_position(zhiyuan1_path)
            if position:
                try:
                    left, top = position[0], position[1]
                    task_manager.script_click(left, top)
                    time.sleep(1)
                except Exception:
                    pass
            else:
                if ImageRecognizer.is_image_on_screen(list_Path):
                    break

        image_name = self.get_support_role_image(role_id)
        image_path = os.path.join(Img_Path, "battle_img", "share", image_name)

        search_region = (0, 0, 600, 1080)
        max_attempts = 10
        found_location = None

        class GlobalLocation:
            def __init__(self, left, top, width, height):
                self.left = left
                self.top = top
                self.width = width
                self.height = height

        for attempt in range(max_attempts):
            hwnd = ImageRecognizer.get_game_hwnd()
            window_region = ImageRecognizer.get_window_region(hwnd) if hwnd else None
            if window_region:
                win_left, win_top, win_width, win_height = window_region
                rel_left = search_region[0] - win_left
                rel_top = search_region[1] - win_top
                rel_width = search_region[2]
                rel_height = search_region[3]
                if rel_left >= 0 and rel_top >= 0 and rel_left + rel_width <= win_width and rel_top + rel_height <= win_height:
                    window_screenshot = ImageRecognizer.capture_game_window(use_background=True)
                    region_screenshot = window_screenshot.crop((rel_left, rel_top, rel_left + rel_width, rel_top + rel_height))
                else:
                    region_screenshot = pyautogui.screenshot(region=search_region)
            else:
                region_screenshot = pyautogui.screenshot(region=search_region)
            region_path = os.path.join(Img_Path, "temp_search_region.png")
            region_screenshot.save(region_path)

            found, location_list = ImageRecognizer.find_all_images_on_screenshot(
                region_path, image_path, confidence=0.8
            )

            if found and location_list:
                selected_location = None
                try:
                    for location_item in location_list:
                        left, top, width, height = self._extract_location_coords(location_item)
                        global_left = search_region[0] + left
                        global_top = search_region[1] + top

                        rect_left = global_left + width + 10
                        rect_top = global_top - 10
                        rect_width = 300
                        rect_height = height + 20

                        screen_width, screen_height = pyautogui.size()
                        rect_left = max(0, rect_left)
                        rect_top = max(0, rect_top)
                        rect_width = min(rect_width, screen_width - rect_left)
                        rect_height = min(rect_height, screen_height - rect_top)

                        if rect_width <= 0 or rect_height <= 0:
                            continue

                        rect_region = (rect_left, rect_top, rect_width, rect_height)
                        hwnd = ImageRecognizer.get_game_hwnd()
                        window_region = ImageRecognizer.get_window_region(hwnd) if hwnd else None
                        if window_region:
                            win_left, win_top, win_width, win_height = window_region
                            rel_left = rect_left - win_left
                            rel_top = rect_top - win_top
                            if rel_left >= 0 and rel_top >= 0 and rel_left + rect_width <= win_width and rel_top + rect_height <= win_height:
                                window_screenshot = ImageRecognizer.capture_game_window(use_background=True)
                                screenshot = window_screenshot.crop((rel_left, rel_top, rel_left + rect_width, rel_top + rect_height))
                            else:
                                screenshot = pyautogui.screenshot(region=rect_region)
                        else:
                            screenshot = pyautogui.screenshot(region=rect_region)

                        try:
                            result = reader.readtext(np.array(screenshot), detail=0)
                            recognized_text = ' '.join(result)

                            if support_friend_name in recognized_text:
                                selected_location = GlobalLocation(global_left, global_top, width, height)
                                break
                        except Exception:
                            continue

                except Exception:
                    selected_location = None

                if selected_location is not None:
                    found_location = selected_location
                    break

            if attempt < max_attempts - 1:
                pyautogui.moveTo(280, 590)
                for _ in range(15):
                    pyautogui.scroll(-300)
                    time.sleep(0.1)
                time.sleep(0.2)
            else:
                print(f"未找到支援好友 '{support_friend_name}'")

        if found_location:
            click_x = found_location.left + found_location.width // 2
            click_y = found_location.top + found_location.height // 2

            for _ in range(5):
                task_manager.click(click_x, click_y)

                out_path = os.path.join(Img_Path, "battle_img", "confirm.png")
                if ImageRecognizer.is_image_on_screen(out_path):
                    rect_left = 850
                    rect_top = 250
                    rect_width = 220
                    rect_height = 105
                    rect_region = (rect_left, rect_top, rect_width, rect_height)
                    hwnd = ImageRecognizer.get_game_hwnd()
                    window_region = ImageRecognizer.get_window_region(hwnd) if hwnd else None
                    if window_region:
                        win_left, win_top, win_width, win_height = window_region
                        rel_left = rect_left - win_left
                        rel_top = rect_top - win_top
                        if rel_left >= 0 and rel_top >= 0 and rel_left + rect_width <= win_width and rel_top + rect_height <= win_height:
                            window_screenshot = ImageRecognizer.capture_game_window(use_background=True)
                            screenshot = window_screenshot.crop((rel_left, rel_top, rel_left + rect_width, rel_top + rect_height))
                        else:
                            screenshot = pyautogui.screenshot(region=rect_region)
                    else:
                        screenshot = pyautogui.screenshot(region=rect_region)

                    try:
                        result = reader.readtext(np.array(screenshot), detail=0)
                        recognized_text = ' '.join(result) if isinstance(result, list) else ''

                        if "已满" in recognized_text:
                            task_manager.script_click(1700, 570)
                            time.sleep(1)
                            continue
                        else:
                            break
                    except Exception:
                        break
                else:
                    break

        confirm_path = os.path.join(Img_Path, "battle_img", "confirm.png")
        if ImageRecognizer.is_image_on_screen(confirm_path):
            position = ImageRecognizer.get_click_position(confirm_path)
            if position:
                try:
                    left, top, width, height = self._extract_location_coords(position)
                    task_manager.script_click(left, top)
                    time.sleep(0.5)
                except Exception:
                    pass

        return True

    def _task_pre_calculate_challenges(self, task_manager):
        """预计算挑战次数，体力不足则跳过后续副本任务"""
        fuben_id = self.config.get("selected_fuben_id", 1)
        stamina_cost = self._get_stamina_cost(fuben_id)
        total_stamina = self.current_stamina + self.reserve_stamina

        if total_stamina < stamina_cost:
            print("体力不足，跳过副本任务")
            self.skip_dungeon = True
            return True

        per_challenge, num_challenges = self._calculate_optimal_challenge_pair(fuben_id, total_stamina)

        if per_challenge == 0 or num_challenges == 0:
            print("体力不足以挑战任何副本，跳过")
            self.skip_dungeon = True
            return True

        print(f"挑战方案: 单次{per_challenge}次，共{num_challenges}次")
        self.current_per_challenge = per_challenge
        self.current_num_challenges = num_challenges
        self.skip_dungeon = False
        return True

    def _task_auto_battle(self, task_manager):
        """自动战斗任务"""
        if self.skip_dungeon:
            return True

        from game_controller import ImageRecognizer, GameStateChecker
        import pyautogui

        print("自动战斗...")

        fuben_id = self.config.get("selected_fuben_id", 1)
        dungeon_type = self._get_dungeon_type_from_id(fuben_id)

        self.completed_challenges = 0

        battle_img_path = f"{Img_Path}/battle_img/battle.png"
        for _ in range(10):
            if ImageRecognizer.is_image_on_screen(battle_img_path):
                position = ImageRecognizer.get_click_position(battle_img_path)
                if position:
                    try:
                        left, top, width, height = self._extract_location_coords(position)
                        click_x = left + width // 2
                        click_y = top + height // 2
                        task_manager.script_click(click_x, click_y)
                        time.sleep(1)
                    except Exception:
                        pass
            else:
                break
            time.sleep(0.5)

        if dungeon_type == "饰品提取":
            return True

        auto_img_path = f"{Img_Path}/battle_img/auto.png"
        auto1_img_path = f"{Img_Path}/battle_img/auto1.png"
        zailai_img_path = f"{Img_Path}/battle_img/zailai.png"

        # 等待战斗场景加载完成，避免在队伍配置界面误检 auto1
        time.sleep(2)

        auto_confirmed = False
        for _ in range(30):
            auto1_found = ImageRecognizer.is_image_on_screen(auto1_img_path)
            auto_found = ImageRecognizer.is_image_on_screen(auto_img_path)

            if auto1_found and not auto_found:
                # auto1(已开启)找到 且 auto(关闭态)未找到 → 已开启自动战斗
                auto_confirmed = True
                break
            elif auto_found:
                # auto(关闭态)找到 → 点击开启
                position = ImageRecognizer.get_click_position(auto_img_path)
                if position:
                    try:
                        left, top, width, height = self._extract_location_coords(position)
                        click_x = left + width // 2
                        click_y = top + height // 2
                        task_manager.script_click(click_x, click_y)
                        time.sleep(0.5)
                        # 点击后验证 auto1 是否出现
                        if ImageRecognizer.is_image_on_screen(auto1_img_path):
                            auto_confirmed = True
                            break
                    except Exception:
                        pass
            time.sleep(1)

        if not auto_confirmed:
            print("警告: 未能确认自动战斗开启")

        while self.completed_challenges < self.current_num_challenges:
            print(f"第 {self.completed_challenges + 1}/{self.current_num_challenges} 次战斗")

            battle_start_time = time.time()
            max_battle_time = 300

            while time.time() - battle_start_time < max_battle_time:
                current_scene = GameStateChecker.get_current_interface()
                if current_scene == "领奖":
                    self.completed_challenges += 1
                    break
                time.sleep(2)
            else:
                print("警告: 战斗超时")
                self.completed_challenges += 1
                continue

            remaining_challenges = self.current_num_challenges - self.completed_challenges
            if remaining_challenges > 0:
                if ImageRecognizer.is_image_on_screen(zailai_img_path):
                    position = ImageRecognizer.get_click_position(zailai_img_path)
                    if position:
                        try:
                            left, top, width, height = self._extract_location_coords(position)
                            click_x = left + width // 2
                            click_y = top + height // 2
                            task_manager.script_click(click_x, click_y)
                            time.sleep(3)
                        except Exception:
                            pass
                else:
                    time.sleep(3)
            else:
                break

        back_img_path = f"{Img_Path}/battle_img/back.png"
        for _ in range(3):
            if ImageRecognizer.is_image_on_screen(back_img_path):
                position = ImageRecognizer.get_click_position(back_img_path)
                if position:
                    try:
                        left, top, width, height = self._extract_location_coords(position)
                        click_x = left + width // 2
                        click_y = top + height // 2
                        task_manager.script_click(click_x, click_y)
                        time.sleep(2)
                        break
                    except Exception:
                        pass
            else:
                time.sleep(1)

        return True

    def _task_echoing_war(self, task_manager):
        """挑战历战余响（周本）"""
        if self.echoing_war_remaining_attempts <= 0:
            return True

        print("挑战历战余响...")
        fuben_id = self.config.get("selected_fuben_id", 77)
        dungeon_type = self._get_dungeon_type_from_id(fuben_id)

        if dungeon_type != "历战余响":
            return True

        if not self._select_echoing_war_dungeon(task_manager, fuben_id, skip_check=True):
            print("历战余响挑战失败")
        return True

    def _task_return_to_main(self, task_manager):
        print("退出到主界面...")
        for _ in range(3):
            time.sleep(0.5)

    def _task_claim_reward(self, task_manager):
        from game_controller import ImageRecognizer

        if not self.go_to_scene("索引", task_manager):
            print("错误: 无法到达索引界面")
            return False

        print("领取委托奖励...")
        time.sleep(1)

        self.click_index_button(task_manager, 0)

        lingqu_img_path = f"{Img_Path}/suoyin_img/lingqu.png"
        while ImageRecognizer.is_image_on_screen(lingqu_img_path):
            position = ImageRecognizer.get_click_position(lingqu_img_path)
            if position:
                try:
                    left, top, width, height = self._extract_location_coords(position)
                    click_x = left + width // 2
                    click_y = top + height // 2
                    task_manager.script_click(click_x, click_y)
                    time.sleep(1)
                except Exception:
                    break
            else:
                break

        jiangli_img_path = f"{Img_Path}/suoyin_img/jiangli.png"
        if ImageRecognizer.is_image_on_screen(jiangli_img_path):
            position = ImageRecognizer.get_click_position(jiangli_img_path)
            if position:
                try:
                    left, top, width, height = self._extract_location_coords(position)
                    click_x = left + width // 2
                    click_y = top + height // 2
                    task_manager.script_click(click_x, click_y)
                    time.sleep(1)
                    task_manager.script_click(1000, 950)
                except Exception:
                    pass

        return True

    def _task_finish(self, task_manager):
        print("=" * 20)
        print("任务汇总")
        print("=" * 20)

        # 1. 回到地图（显示体力）
        self.go_to_scene("地图", task_manager)

        # 2. 检测当前剩余体力
        try:
            from game_controller import GameController
            remaining_stamina = GameController.get_current_stamina(use_reserve=False)
        except Exception as e:
            print(f"检测普通体力失败: {e}")
            remaining_stamina = 0

        try:
            remaining_reserve = GameController.get_current_stamina(use_reserve=True)
        except Exception as e:
            print(f"检测后备体力失败: {e}")
            remaining_reserve = 0

        # 3. 识别每日委托进度
        try:
            import easyocr
            import numpy as np
            import pyautogui
            import re

            region = (310, 340, 60, 30)
            screenshot = pyautogui.screenshot(region=region)
            reader = easyocr.Reader(['en'], gpu=True, verbose=False)
            result = reader.readtext(np.array(screenshot), detail=0)
            recognized_text = ' '.join(result)
            print(f"每日委托进度识别结果: {recognized_text}")

            numbers = re.findall(r'\d+', recognized_text)
            if numbers:
                progress = int(numbers[0])
                if progress >= 500:
                    print("当前每日委托已全部完成")
                else:
                    print(f"当前每日委托未全部完成 (进度: {progress}/500)")
            else:
                print(f"未能识别出有效数字，原始识别结果: {recognized_text}")
        except Exception as e:
            print(f"OCR识别失败: {e}")

        # 4. 最终汇总
        print("=" * 50)
        print("所有任务执行完毕！")
        print(f"剩余普通体力: {remaining_stamina}")
        if remaining_reserve > 0:
            print(f"剩余后备体力: {remaining_reserve}")
        print("=" * 50)
        return True