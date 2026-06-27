"""
游戏控制模块
包含：图像识别、鼠标操作、游戏状态检测、体力查询
"""

import re
import cv2
import random
import time
import pyautogui
import pygetwindow as gw
import numpy as np
import easyocr

# 尝试导入RapidOCR的枚举类型，用于配置
import win32gui
import win32ui
import win32con
import ctypes
from PIL import Image

# ==================== 全局配置 ====================
Img_Path = "D:/StarRail/StarRail/img"  # 默认图片路径


# 初始化 easyocr Reader（只识别数字和斜杠，提高准确性）
easyocr_reader = easyocr.Reader(['en'], gpu=False, verbose=False)

# ==================== 1. 图像识别与定位模块 ====================
class ImageRecognizer:
    """图像识别相关功能"""

    _last_valid_hwnd = None
    _last_valid_region = None

    @classmethod
    def set_img_path(cls, path):
        """设置图片路径"""
        global Img_Path
        Img_Path = path

    @staticmethod
    def get_game_hwnd():
        """获取最可靠的游戏窗口句柄（优先可见且客户区有效的窗口）"""
        try:
            # 1) 优先复用上次有效句柄（需校验仍可用）
            if ImageRecognizer._last_valid_hwnd and win32gui.IsWindow(ImageRecognizer._last_valid_hwnd):
                try:
                    c_left, c_top, c_right, c_bottom = win32gui.GetClientRect(ImageRecognizer._last_valid_hwnd)
                    if (c_right - c_left) > 0 and (c_bottom - c_top) > 0 and not win32gui.IsIconic(ImageRecognizer._last_valid_hwnd):
                        return ImageRecognizer._last_valid_hwnd
                except Exception:
                    pass
                ImageRecognizer._last_valid_hwnd = None

            # 2) 精确标题
            exact_hwnd = win32gui.FindWindow(None, "崩坏：星穹铁道")

            # 3) 枚举模糊匹配，按面积筛选最可能的主窗口
            candidates = []

            if exact_hwnd and win32gui.IsWindow(exact_hwnd):
                candidates.append(exact_hwnd)

            def enum_callback(hwnd, hwnds):
                if not win32gui.IsWindowVisible(hwnd):
                    return True
                if win32gui.IsIconic(hwnd):
                    return True

                title = win32gui.GetWindowText(hwnd)
                if "崩坏" in title or "星穹" in title:
                    hwnds.append(hwnd)
                return True

            fuzzy_hwnds = []
            win32gui.EnumWindows(enum_callback, fuzzy_hwnds)
            candidates.extend([h for h in fuzzy_hwnds if h not in candidates])

            best_hwnd = None
            best_score = -1

            for h in candidates:
                try:
                    c_left, c_top, c_right, c_bottom = win32gui.GetClientRect(h)
                    c_width = c_right - c_left
                    c_height = c_bottom - c_top

                    if c_width > 0 and c_height > 0:
                        score = c_width * c_height
                    else:
                        w_left, w_top, w_right, w_bottom = win32gui.GetWindowRect(h)
                        w_width = max(0, w_right - w_left)
                        w_height = max(0, w_bottom - w_top)
                        score = w_width * w_height

                    if score > best_score:
                        best_score = score
                        best_hwnd = h
                except Exception:
                    continue

            if best_hwnd and win32gui.IsWindow(best_hwnd):
                ImageRecognizer._last_valid_hwnd = best_hwnd
                return best_hwnd

            return None
        except Exception as e:
            print(f"获取游戏窗口句柄失败: {e}")
            return None

    @staticmethod
    def get_window_region(hwnd):
        """获取窗口客户区在屏幕中的区域 (left, top, width, height)"""
        try:
            # 句柄失效时尝试更新
            if hwnd is None or not win32gui.IsWindow(hwnd):
                hwnd = ImageRecognizer.get_game_hwnd()
                if hwnd is None:
                    raise ValueError("无可用窗口句柄")

            c_left, c_top, c_right, c_bottom = win32gui.GetClientRect(hwnd)
            client_width = c_right - c_left
            client_height = c_bottom - c_top

            if client_width > 0 and client_height > 0:
                screen_left, screen_top = win32gui.ClientToScreen(hwnd, (0, 0))
                region = (screen_left, screen_top, client_width, client_height)
                ImageRecognizer._last_valid_region = region
                return region

            raise ValueError(f"客户区尺寸异常: {client_width}x{client_height}")

        except Exception as e:
            print(f"获取客户区失败，回退整窗区域: {e}")
            try:
                if hwnd and win32gui.IsWindow(hwnd):
                    w_left, w_top, w_right, w_bottom = win32gui.GetWindowRect(hwnd)
                    w_width = w_right - w_left
                    w_height = w_bottom - w_top
                    if w_width > 0 and w_height > 0:
                        region = (w_left, w_top, w_width, w_height)
                        ImageRecognizer._last_valid_region = region
                        return region
            except Exception as e2:
                print(f"获取窗口区域失败: {e2}")

            # 最后回退到历史有效区域，避免瞬时0尺寸导致流程中断
            if ImageRecognizer._last_valid_region:
                return ImageRecognizer._last_valid_region
            return None

    @staticmethod
    def capture_window_background(hwnd, region, crop_params=None):
        """
        后台截取窗口（优先 PrintWindow 整窗，再裁剪客户区）
        这样能规避部分游戏下 GetClientRect / PrintWindow 客户区标志不稳定的问题。
        :param hwnd: 窗口句柄
        :param region: (left, top, width, height) 客户区屏幕区域（保留参数，兼容旧调用）
        :param crop_params: (left_ratio, top_ratio, width_ratio, height_ratio) 裁剪比例
        :return: PIL Image 对象
        """
        if hwnd is None:
            return None

        try:
            # 1) 先抓整窗
            w_left, w_top, w_right, w_bottom = win32gui.GetWindowRect(hwnd)
            w_width = w_right - w_left
            w_height = w_bottom - w_top

            if w_width <= 0 or w_height <= 0:
                print(f"窗口尺寸无效: {w_width}x{w_height}")
                return None

            hwnd_dc = win32gui.GetWindowDC(hwnd)
            mfc_dc = win32ui.CreateDCFromHandle(hwnd_dc)
            save_dc = mfc_dc.CreateCompatibleDC()

            save_bitmap = win32ui.CreateBitmap()
            save_bitmap.CreateCompatibleBitmap(mfc_dc, w_width, w_height)
            save_dc.SelectObject(save_bitmap)

            # 尝试强制渲染标志，失败再回退普通标志
            result = ctypes.windll.user32.PrintWindow(hwnd, save_dc.GetSafeHdc(), 2)
            if result != 1:
                result = ctypes.windll.user32.PrintWindow(hwnd, save_dc.GetSafeHdc(), 0)

            bmp_info = save_bitmap.GetInfo()
            bmp_bits = save_bitmap.GetBitmapBits(True)
            img_full = Image.frombuffer(
                'RGB',
                (bmp_info['bmWidth'], bmp_info['bmHeight']),
                bmp_bits,
                'raw',
                'BGRX',
                0,
                1
            )

            win32gui.DeleteObject(save_bitmap.GetHandle())
            save_dc.DeleteDC()
            mfc_dc.DeleteDC()
            win32gui.ReleaseDC(hwnd, hwnd_dc)

            if result != 1:
                print("PrintWindow 截图失败")
                return None

            # 2) 从整窗图中裁剪客户区：优先实时客户区，失败时使用传入region推导偏移
            c_left, c_top, c_right, c_bottom = win32gui.GetClientRect(hwnd)
            c_width = c_right - c_left
            c_height = c_bottom - c_top

            if c_width > 0 and c_height > 0:
                c_screen_left, c_screen_top = win32gui.ClientToScreen(hwnd, (0, 0))
                offset_x = c_screen_left - w_left
                offset_y = c_screen_top - w_top
            else:
                # 某些阶段客户区会瞬时返回0x0，回退到上层已算好的region
                region_left, region_top, region_width, region_height = region
                c_width, c_height = region_width, region_height
                offset_x = region_left - w_left
                offset_y = region_top - w_top

            if c_width > 0 and c_height > 0 and 0 <= offset_x < w_width and 0 <= offset_y < w_height:
                crop_box = (
                    offset_x,
                    offset_y,
                    min(offset_x + c_width, w_width),
                    min(offset_y + c_height, w_height),
                )
                img = img_full.crop(crop_box)
            else:
                img = img_full

            # 3) 额外比例裁剪（可选）
            if crop_params:
                width, height = img.size
                crop_left = int(width * crop_params[0])
                crop_top = int(height * crop_params[1])
                crop_width = int(width * crop_params[2])
                crop_height = int(height * crop_params[3])
                img = img.crop((crop_left, crop_top, crop_left + crop_width, crop_top + crop_height))

            return img

        except Exception as e:
            print(f"后台截图失败: {e}")
            return None

    @staticmethod
    def capture_game_window(use_background=True):
        """
        截取游戏窗口
        :param use_background: 是否使用后台截图（避免悬浮窗遮挡）
        :return: PIL Image 对象
        """
        # 动态获取窗口句柄（每次截图都重新获取，避免句柄失效）
        hwnd = ImageRecognizer.get_game_hwnd()

        if hwnd is None:
            print("未找到游戏窗口，使用全屏截图")
            return pyautogui.screenshot()

        # 获取窗口区域
        region = ImageRecognizer.get_window_region(hwnd)
        if region is None:
            print("无法获取窗口区域，使用全屏截图")
            return pyautogui.screenshot()

        left, top, width, height = region
        if width <= 0 or height <= 0:
            print("窗口尺寸无效，使用全屏截图")
            return pyautogui.screenshot()

        # 尝试后台截图
        if use_background:
            try:
                screenshot = ImageRecognizer.capture_window_background(hwnd, region)
                if screenshot is not None:
                    # print(f"后台截图成功: {width}x{height}")
                    return screenshot
                # print("后台截图失败，回退到普通截图")
            except Exception as e:
                print(f"后台截图异常: {e}")

        # 普通截图（回退方案）
        screenshot = pyautogui.screenshot(region=(left, top, width, height))
        return screenshot

    @staticmethod
    def find_image_on_screenshot(screenshot_path, template_path, confidence=0.8):
        """在已有截图中查找图片"""
        try:
            screenshot = cv2.imread(screenshot_path)
            template = cv2.imread(template_path)

            if screenshot is None or template is None:
                return False, None

            height, width, _ = template.shape
            result = cv2.matchTemplate(screenshot, template, cv2.TM_CCOEFF_NORMED)
            _, max_val, _, max_loc = cv2.minMaxLoc(result)

            if max_val < confidence:
                return False, None

            location = (max_loc[0], max_loc[1], width, height)
            return True, location

        except Exception as e:
            print(f"图片识别错误: {e}")
            return False, None


    @staticmethod
    def find_all_images_on_screenshot(screenshot_path, template_path, confidence=0.8, nms_threshold=0.3):
        """在已有截图中查找所有匹配的图片位置

        Args:
            screenshot_path: 截图文件路径
            template_path: 模板图片路径
            confidence: 匹配置信度阈值
            nms_threshold: 非极大值抑制阈值（用于去除重叠框）

        Returns:
            tuple: (是否找到, 位置列表) 位置列表为Location对象列表
        """
        try:
            screenshot = cv2.imread(screenshot_path)
            template = cv2.imread(template_path)

            if screenshot is None or template is None:
                return False, []

            height, width, _ = template.shape
            result = cv2.matchTemplate(screenshot, template, cv2.TM_CCOEFF_NORMED)

            # 获取所有超过置信度的位置
            locations = np.where(result >= confidence)
            locations = list(zip(*locations[::-1]))  # 转换为(x, y)列表

            if not locations:
                return False, []

            # 直接返回所有位置（不去重）
            location_list = []
            for (x, y) in locations:
                location = (x, y, width, height)
                location_list.append(location)

            return True, location_list

        except Exception as e:
            print(f"多图片识别错误: {e}")
            return False, []

    @staticmethod
    def is_image_on_screenshot(screenshot_path, template_path):
        """判断图片是否在已有的截图中"""
        found, _ = ImageRecognizer.find_image_on_screenshot(screenshot_path, template_path)
        return found

    @staticmethod
    def find_image_on_game_window(template_path, confidence=0.8):
        """在游戏窗口中查找图片"""
        try:
            screenshot = ImageRecognizer.capture_game_window(use_background=True)
            if screenshot is None:
                return False, None

            screenshot_path = f"{Img_Path}/game_window_screenshot.png"
            screenshot.save(screenshot_path)
            return ImageRecognizer.find_image_on_screenshot(screenshot_path, template_path, confidence)

        except Exception as e:
            print(f"在游戏窗口中查找图片失败: {e}")
            return False, None

    @staticmethod
    def find_all_images_on_game_window(template_path, confidence=0.8, nms_threshold=0.3):
        """在游戏窗口中查找所有匹配的图片位置

        Args:
            template_path: 模板图片路径
            confidence: 匹配置信度阈值
            nms_threshold: 非极大值抑制阈值

        Returns:
            tuple: (是否找到, 位置列表) 位置列表为Location对象列表
        """
        try:
            screenshot = ImageRecognizer.capture_game_window(use_background=True)
            if screenshot is None:
                return False, []

            screenshot_path = f"{Img_Path}/game_window_screenshot.png"
            screenshot.save(screenshot_path)
            return ImageRecognizer.find_all_images_on_screenshot(
                screenshot_path, template_path, confidence, nms_threshold
            )

        except Exception as e:
            print(f"在游戏窗口中查找所有图片失败: {e}")
            return False, []

    @staticmethod
    def is_image_on_screen(template_path):
        """判断图片是否在游戏窗口中"""
        found, _ = ImageRecognizer.find_image_on_game_window(template_path)
        return found

    @staticmethod
    def find_image_on_screen(template_path, confidence=0.8):
        """实时全屏截图查找图片（备用方案）"""
        try:
            screenshot = pyautogui.screenshot()
            screenshot_path = f"{Img_Path}/temp_screenshot.png"
            screenshot.save(screenshot_path)
            return ImageRecognizer.find_image_on_screenshot(screenshot_path, template_path, confidence)
        except Exception as e:
            print(f"图片识别错误: {e}")
            return False, None

    @staticmethod
    def get_click_position(template_path):
        """获取要点击的图片的中心点坐标（带随机偏移）"""
        found, location = ImageRecognizer.find_image_on_game_window(template_path)

        if found and location:
            random_ratio = random.randint(45, 55) / random.randint(90, 100)
            click_x = int(location[0] + location[2] * random_ratio)
            click_y = int(location[1] + location[3] * random_ratio)

            # print(f"找到图片 {template_path}: 点击坐标({click_x}, {click_y})")
            return (click_x, click_y)

        # print(f"未找到图片: {template_path}")
        return None

    @staticmethod
    def get_game_window():
        """获取游戏窗口信息"""
        hwnd = ImageRecognizer.get_game_hwnd()
        if hwnd:
            try:
                left, top, right, bottom = win32gui.GetWindowRect(hwnd)
                return {
                    "left": left,
                    "top": top,
                    "width": right - left,
                    "height": bottom - top,
                }
            except:
                pass
        return None


# ==================== 2. 鼠标操作模块 ====================
class MouseController:
    """鼠标操作相关功能"""

    @staticmethod
    def click(position, delay=1):
        """点击指定位置"""
        if position is None:
            print("点击位置为空")
            return
        pyautogui.click(position[0], position[1])
        time.sleep(delay)

    @staticmethod
    def click_if_exists(template_path):
        """如果图片存在则点击"""
        if ImageRecognizer.is_image_on_screen(template_path):
            position = ImageRecognizer.get_click_position(template_path)
            if position:
                pyautogui.moveTo(position[0], position[1])
                time.sleep(0.3)
                pyautogui.click(position[0], position[1])
                return True
        return False

    @staticmethod
    def press_key(key, delay=0.5):
        """按键操作"""
        pyautogui.press(key)
        time.sleep(delay)


# ==================== 3. 游戏状态检测模块 ====================
class GameStateChecker:
    """游戏状态检测"""

    @staticmethod
    def get_current_interface():
        """识别当前界面并返回"""
        # 使用后台截图
        screenshot = ImageRecognizer.capture_game_window(use_background=True)
        if screenshot is None:
            print("无法获取游戏窗口截图，回退到全屏截图")
            screenshot = pyautogui.screenshot()

        screenshot.save(f"{Img_Path}/temp_screenshot.png")

        # 优先级顺序（从最常见到最不常见）
        priority_checks = [
            ("主页", [
                (f"{Img_Path}/Homepage_img/Homepage_1.png", 25),
                (f"{Img_Path}/Homepage_img/Homepage_2.png", 25),
                (f"{Img_Path}/Homepage_img/hechen.png", 25),
            ], 40),
            ("主界面", [
                (f"{Img_Path}/main_img/shouji.png", 25),
                (f"{Img_Path}/main_img/renwu.png", 25),
                (f"{Img_Path}/main_img/suoyin.png", 25),
            ], 40),
            ("索引", [
                (f"{Img_Path}/suoyin_img/suoyin_2.png", 25),
                (f"{Img_Path}/suoyin_img/suoyin_3.png", 25),
                (f"{Img_Path}/suoyin_img/suoyin_4.png", 25),
            ], 40),
            ("地图", [
                (f"{Img_Path}/map_img/map_1.png", 25),
                (f"{Img_Path}/map_img/map_2.png", 25),
            ], 40),
            ("勋礼", [
                (f"{Img_Path}/xunli_img/xunli_1.png", 40),
                (f"{Img_Path}/xunli_img/xunli_2.png", 40),
            ], 30),
            ("派遣", [
                (f"{Img_Path}/mission_img/mission_1.png", 40),
                (f"{Img_Path}/mission_img/mission_2.png", 40),
            ], 30),
            ("合成", [
                (f"{Img_Path}/compose_img/compose_1.png", 40),
                (f"{Img_Path}/compose_img/compose_2.png", 40),
            ], 30),
            ("标签", [
                (f"{Img_Path}/label_img/label_1.png", 40),
                (f"{Img_Path}/label_img/label_2.png", 40),
            ], 30),
            ("次数选择1", [
                (f"{Img_Path}/battle_img/cishu_1.png", 40),
                (f"{Img_Path}/battle_img/cishu_2.png", 40),
                (f"{Img_Path}/battle_img/cishu_3.png", 40),
                (f"{Img_Path}/battle_img/cishu_4.png", -100),
            ], 70),
            ("次数选择2", [
                (f"{Img_Path}/battle_img/cishu_1.png", 40),
                (f"{Img_Path}/battle_img/cishu_2.png", 40),
                (f"{Img_Path}/battle_img/cishu_3.png", 40),
                (f"{Img_Path}/battle_img/cishu_4.png", 100),
            ], 100),
            ("队伍配置", [
                (f"{Img_Path}/battle_img/peizhi_1.png", 40),
                (f"{Img_Path}/battle_img/peizhi_2.png", 40),
            ], 50),
            ("战斗", [
                (f"{Img_Path}/battle_img/auto.png", 40),
                (f"{Img_Path}/battle_img/auto1.png", 40),
            ], 30),
            ("领奖", [
                (f"{Img_Path}/battle_img/zailai.png", 40),
                (f"{Img_Path}/battle_img/back.png", 40),
            ], 50),
            ("月卡", [
                (f"{Img_Path}/main_img/yueka.png", 30),
            ], 20),
            ("登录", [
                (f"{Img_Path}/main_img/open.png", 30),
                (f"{Img_Path}/main_img/login.png", 30),
            ], 40),
        ]

        for scene_name, checks, threshold in priority_checks:
            score = 0
            for img_path, weight in checks:
                if ImageRecognizer.is_image_on_screenshot(f"{Img_Path}/temp_screenshot.png", img_path):
                    score += weight

                if score >= threshold:
                    # print(f"识别到界面: {scene_name}")
                    return scene_name

        return "未找到界面"




# ==================== 4. 游戏操作模块 ====================
class GameController:
    """游戏内操作"""

    @staticmethod
    def _recognize_number_from_image(img, max_value=None, description="数字", debug_prefix=""):
        """
        从PIL图像中识别数字（通用方法）

        Args:
            img: PIL Image对象
            max_value: 允许的最大值（用于验证）
            description: 描述文本（用于日志）
            debug_prefix: 调试文件前缀

        Returns:
            int: 识别到的数字，如果识别失败返回0
        """
        if img is None:
            print(f"图片为空，无法识别{description}")
            return 0

        try:
            # 转换为 OpenCV 格式（PIL Image -> numpy array -> BGR）
            img_np = np.array(img)
            img_bgr = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)
            gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)

            # 图像预处理
            # Otsu 二值化（对均匀背景的 UI 截图效果比自适应阈值更稳定）
            _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

            # 如果白色占比过多，说明是暗色背景亮色字，需要反转
            if np.sum(binary == 255) / binary.size > 0.5:
                binary = cv2.bitwise_not(binary)

            # (调试) 保存预处理图像，方便查看效果
            if debug_prefix:
                debug_path = f"{debug_prefix}_preprocessed.png"
                cv2.imwrite(debug_path, binary)

            # easyocr 识别（只识别数字和斜杠）
            result = easyocr_reader.readtext(binary, allowlist='0123456789/')

            if not result:
                print(f"{description}OCR 未识别到任何文本")
                return 0

            # 提取第一个结果的文本
            recognized_text = result[0][1]
            print(f"{description}OCR 原始识别: '{recognized_text}'")

            # 提取数字
            numbers = re.findall(r'\d+', recognized_text)
            if not numbers:
                print(f"{description}未提取到数字")
                return 0

            number = int(numbers[0])

            # 校验范围
            if max_value is not None:
                if 0 <= number <= max_value:
                    print(f"识别到{description}: {number}")
                    return number
                else:
                    print(f"{description} {number} 超出范围 [0, {max_value}]")
                    return 0
            else:
                # 没有最大值限制，只检查非负
                if number >= 0:
                    print(f"识别到{description}: {number}")
                    return number
                else:
                    print(f"{description} {number} 为负数")
                    return 0

        except Exception as e:
            print(f"{description}OCR 识别出错: {e}")
            return 0

    @staticmethod
    def get_current_stamina(use_reserve: bool = False):
        """
        使用 easyocr 识别体力值（直接传入截图区域）
        :param use_reserve: False=普通体力, True=后备体力
        :return: 当前体力值（整数）
        """
        # 截图区域配置
        if use_reserve:
            print("正在检测后备体力")
            STAMINA_REGION = (1500, 55, 70, 20)
            max_stamina = 2400
        else:
            print("正在检测普通体力")
            # 查找tili.png在屏幕中的位置，动态计算体力数值区域
            tili_img_path = f"{Img_Path}/map_img/tili.png"
            found, location = ImageRecognizer.find_image_on_game_window(tili_img_path)
            if found and location:
                left, top, img_width, img_height = location
                region_left = left + img_width + 6  # 图片右侧x值+6
                region_width = 1682 - region_left
                if region_width > 0:
                    STAMINA_REGION = (region_left, 56, region_width, 20)
                    # print(f"根据tili.png定位体力区域: {STAMINA_REGION}")
                else:
                    # print(f"计算的区域宽度无效({region_width})，使用默认区域")
                    STAMINA_REGION = (1648, 56, 40, 20)
            else:
                print("未找到tili.png，使用默认区域")
                STAMINA_REGION = (1648, 56, 40, 20)
            max_stamina = 300

        # 截图
        img = pyautogui.screenshot(region=STAMINA_REGION)
        img.save("D:/StarRail/StarRail/img/tili.png")
        if img is None:
            print("截图失败")
            return 0

        # 使用通用识别方法
        stamina_type = "后备" if use_reserve else "普通"
        return GameController._recognize_number_from_image(
            img=img,
            max_value=max_stamina,
            description=f"{stamina_type}体力",
            debug_prefix=f"{Img_Path}/temp_number"
        )

    @staticmethod
    def get_number_from_region(region, max_value=None, description="数字"):
        """
        从指定屏幕区域识别数字

        Args:
            region: (x, y, width, height) 屏幕区域
            max_value: 允许的最大值（用于验证和修正）
            description: 描述文本（用于日志）

        Returns:
            int: 识别到的数字，如果识别失败返回0
        """
        print(f"正在识别{description}，区域: {region}")

        img = pyautogui.screenshot(region=region)
        if img is None:
            print(f"截图失败，区域: {region}")
            return 0

        # 使用通用识别方法
        return GameController._recognize_number_from_image(
            img=img,
            max_value=max_value,
            description=description,
            debug_prefix=f"{Img_Path}/temp_number"
        )


# ==================== 5. 图像识别辅助工具模块 ====================
class ImageRecognitionHelper:
    """图像识别辅助工具类，封装常见模式"""

    @staticmethod
    def find_and_click(template_path, task_manager=None, confidence=0.8,
                      max_attempts=1, scroll_between_attempts=False,
                      scroll_params=None, wait_after_click=1.0):
        """
        查找图片并点击（带重试和滚动支持）

        Args:
            template_path: 图片路径
            task_manager: 任务管理器（可选）
            confidence: 匹配置信度
            max_attempts: 最大尝试次数
            scroll_between_attempts: 尝试间是否滚动
            scroll_params: 滚动参数 (direction, times, interval)
            wait_after_click: 点击后等待时间

        Returns:
            bool: 是否成功点击
        """
        import pyautogui
        import time

        for attempt in range(max_attempts):
            found, location = ImageRecognizer.find_image_on_game_window(
                template_path, confidence=confidence
            )

            if found and location:
                # 计算点击位置
                click_x = location.left + location.width // 2
                click_y = location.top + location.height // 2

                # 点击
                if task_manager:
                    task_manager.script_click(click_x, click_y)
                else:
                    pyautogui.click(click_x, click_y)

                time.sleep(wait_after_click)
                print(f"成功点击图片: {template_path}")
                return True

            # 如果未找到且需要滚动，并且不是最后一次尝试
            if scroll_between_attempts and attempt < max_attempts - 1:
                if scroll_params:
                    direction, times, interval = scroll_params
                    ImageRecognitionHelper._scroll(direction, times, interval)
                else:
                    # 默认滚动
                    ImageRecognitionHelper._scroll("down", 2, 0.1)

                time.sleep(0.5)  # 等待滚动稳定

        print(f"无法找到图片: {template_path} (尝试 {max_attempts} 次)")
        return False

    @staticmethod
    def find_in_region(base_image_path, target_image_path, region_offset,
                      task_manager=None, confidence=0.8):
        """
        在基础图片的特定区域内查找目标图片

        Args:
            base_image_path: 基础图片路径
            target_image_path: 目标图片路径
            region_offset: 区域偏移 (left_offset, top_offset, width, height)
            task_manager: 任务管理器
            confidence: 匹配置信度

        Returns:
            tuple: (是否成功, 点击坐标) 或 (False, None)
        """

        # 查找基础图片
        found_base, base_loc = ImageRecognizer.find_image_on_game_window(
            base_image_path, confidence=confidence
        )

        if not found_base or not base_loc:
            return False, None

        # 计算搜索区域
        left = base_loc[0] + region_offset[0]
        top = base_loc[1] + region_offset[1]
        width = region_offset[2]
        height = region_offset[3]

        # 截取区域
        screenshot = ImageRecognizer.capture_game_window(use_background=True)
        if screenshot is None:
            return False, None

        # 确保区域在截图范围内
        img_width, img_height = screenshot.size
        left = max(0, left)
        top = max(0, top)
        right = min(img_width, left + width)
        bottom = min(img_height, top + height)

        if left >= right or top >= bottom:
            return False, None

        # 裁剪区域并保存临时文件
        region_img = screenshot.crop((left, top, right, bottom))
        region_path = f"{Img_Path}/temp_region.png"
        region_img.save(region_path)

        # 在区域内查找目标图片
        found_target, target_loc = ImageRecognizer.find_image_on_screenshot(
            region_path, target_image_path, confidence=confidence
        )

        if found_target and target_loc:
            # 计算全局坐标
            click_x = left + target_loc[0] + target_loc[2] // 2
            click_y = top + target_loc[1] + target_loc[3] // 2

            # 点击
            if task_manager:
                task_manager.script_click(click_x, click_y)
            else:
                import pyautogui
                pyautogui.click(click_x, click_y)

            # print(f"在区域内找到并点击: {target_image_path}")
            return True, (click_x, click_y)

        return False, None

    @staticmethod
    def click_if_image_exists(template_path, task_manager=None):
        """
        如果图片存在则点击（使用MouseController的增强版）

        Args:
            template_path: 图片路径
            task_manager: 任务管理器（可选）

        Returns:
            bool: 是否执行了点击
        """

        if task_manager:
            # 使用task_manager的点击
            position = ImageRecognizer.get_click_position(template_path)
            if position:
                task_manager.click(position[0], position[1])
                return True
        else:
            # 使用MouseController
            return MouseController.click_if_exists(template_path)

        return False

    @staticmethod
    def build_image_path(category, subdir=None, filename=None, fuben_id=None):
        """
        构建图片路径

        Args:
            category: 图片类别 (如 'instanced_choice_img', 'battle_img', 'main_img')
            subdir: 子目录（可选）
            filename: 文件名（可选）
            fuben_id: 副本ID（用于构建副本图片路径）

        Returns:
            str: 完整的图片路径
        """
        if fuben_id is not None:
            # 副本图片特殊处理 - 需要导入TaskBuilder，但这里简化处理
            # 实际使用时应在调用处处理
            return f"{Img_Path}/instanced_choice_img/{fuben_id}.png"
        elif subdir and filename:
            return f"{Img_Path}/{category}/{subdir}/{filename}"
        elif filename:
            return f"{Img_Path}/{category}/{filename}"
        else:
            return f"{Img_Path}/{category}"

    @staticmethod
    def _scroll(direction="down", times=2, interval=0.1):
        """滚动屏幕"""
        import pyautogui
        import time

        # 移动到安全位置（避免干扰）
        pyautogui.moveTo(1200, 850)
        time.sleep(0.5)

        scroll_amount = -500 if direction == "down" else 500
        for i in range(times):
            pyautogui.scroll(scroll_amount)
            time.sleep(interval)

        time.sleep(0.5)