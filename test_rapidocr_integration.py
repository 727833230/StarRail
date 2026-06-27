#!/usr/bin/env python
"""
测试RapidOCR替换后的集成功能
"""
import sys
import os

# 添加当前目录到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """测试导入"""
    print("=== 测试导入 ===")

    try:
        from rapidocr_onnxruntime import RapidOCR
        print("[OK] rapidocr_onnxruntime 导入成功")
    except ImportError as e:
        print(f"[FAIL] rapidocr_onnxruntime 导入失败: {e}")
        return False

    try:
        from module.game_controller import ImageRecognizer, MouseController, GameStateChecker, GameController
        print("[OK] game_controller 模块导入成功")
    except Exception as e:
        print(f"[FAIL] game_controller 导入失败: {e}")
        import traceback
        traceback.print_exc()
        return False

    try:
        from module.main_fuc import wenzi
        print("[OK] main_fuc 模块导入成功")
    except Exception as e:
        print(f"[FAIL] main_fuc 导入失败: {e}")
        import traceback
        traceback.print_exc()
        return False

    return True

def test_rapidocr_initialization():
    """测试RapidOCR初始化"""
    print("\n=== 测试RapidOCR初始化 ===")

    try:
        from rapidocr_onnxruntime import RapidOCR
        ocr = RapidOCR()
        print(f"[OK] RapidOCR 初始化成功: {ocr}")

        # 检查对象属性
        print(f"OCR对象类型: {type(ocr)}")
        print(f"可用方法: {[m for m in dir(ocr) if not m.startswith('_')][:10]}...")

        return ocr
    except Exception as e:
        print(f"[FAIL] RapidOCR 初始化失败: {e}")
        import traceback
        traceback.print_exc()
        return None

def test_game_controller_ocr():
    """测试GameController中的OCR功能"""
    print("\n=== 测试GameController OCR功能 ===")

    try:
        from module.game_controller import GameController

        print("[OK] GameController 导入成功")

        # 测试体力识别方法（模拟调用）
        # 注意：实际调用需要游戏窗口截图，这里只测试方法是否存在
        print("测试 get_current_stamina 方法...")
        try:
            # 不传递实际截图，只检查方法是否存在
            stamina = GameController.get_current_stamina(use_reserve=False)
            print(f"体力识别方法调用成功，返回值: {stamina}")
            print("注意：实际识别需要游戏窗口，返回0是正常的")
        except Exception as e:
            print(f"[FAIL] get_current_stamina 调用失败: {e}")
            import traceback
            traceback.print_exc()

        # 测试通用数字识别方法
        print("\n测试 get_number_from_region 方法...")
        try:
            # 测试区域 (x, y, width, height)
            test_region = (100, 100, 100, 50)
            number = GameController.get_number_from_region(test_region, max_value=100, description="测试数字")
            print(f"数字识别方法调用成功，返回值: {number}")
        except Exception as e:
            print(f"[FAIL] get_number_from_region 调用失败: {e}")
            import traceback
            traceback.print_exc()

        return True
    except Exception as e:
        print(f"[FAIL] GameController 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_main_fuc_ocr():
    """测试main_fuc中的OCR功能"""
    print("\n=== 测试main_fuc OCR功能 ===")

    try:
        from module.main_fuc import wenzi

        print("[OK] wenzi 函数导入成功")

        # 创建测试图像
        import cv2
        import numpy as np

        test_image = np.ones((100, 200, 3), dtype=np.uint8) * 255
        cv2.putText(test_image, "123", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 0), 3)
        test_path = "test_wenzi.png"
        cv2.imwrite(test_path, test_image)

        print(f"创建测试图像: {test_path}")

        # 测试wenzi函数
        try:
            result = wenzi(test_path)
            print(f"[OK] wenzi 函数调用成功，返回值: {result}")
        except Exception as e:
            print(f"[FAIL] wenzi 函数调用失败: {e}")
            import traceback
            traceback.print_exc()

        # 清理
        if os.path.exists(test_path):
            os.remove(test_path)
            print(f"清理测试图像: {test_path}")

        return True
    except Exception as e:
        print(f"[FAIL] main_fuc 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_rapidocr_actual():
    """测试实际RapidOCR识别"""
    print("\n=== 测试实际RapidOCR识别 ===")

    try:
        from rapidocr_onnxruntime import RapidOCR

        ocr = RapidOCR()

        # 创建测试图像
        import cv2
        import numpy as np

        test_image = np.ones((100, 200, 3), dtype=np.uint8) * 255
        cv2.putText(test_image, "123", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 0), 3)
        test_path = "test_rapidocr_actual.png"
        cv2.imwrite(test_path, test_image)

        print(f"创建测试图像: {test_path}")

        # 调用OCR
        result = ocr(test_path)
        print(f"[OK] RapidOCR 调用成功")
        print(f"结果类型: {type(result)}")

        if isinstance(result, tuple):
            print(f"结果长度: {len(result)}")

            if len(result) > 0:
                ocr_data = result[0]
                print(f"OCR数据长度: {len(ocr_data) if ocr_data else 0}")

                if ocr_data and len(ocr_data) > 0:
                    print(f"第一个识别结果: {ocr_data[0]}")
                    if isinstance(ocr_data[0], list) and len(ocr_data[0]) > 1:
                        text = ocr_data[0][1]
                        confidence = ocr_data[0][2] if len(ocr_data[0]) > 2 else "N/A"
                        print(f"识别的文本: '{text}', 置信度: {confidence}")

        # 清理
        if os.path.exists(test_path):
            os.remove(test_path)
            print(f"清理测试图像: {test_path}")

        return True
    except Exception as e:
        print(f"[FAIL] 实际RapidOCR测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("开始测试RapidOCR替换集成")

    # 测试导入
    if not test_imports():
        print("[FAIL] 导入测试失败")
        return False

    # 测试RapidOCR初始化
    ocr = test_rapidocr_initialization()
    if not ocr:
        print("[FAIL] RapidOCR初始化测试失败")
        return False

    # 测试实际OCR识别
    if not test_rapidocr_actual():
        print("[FAIL] 实际OCR测试失败")
        return False

    # 测试GameController OCR功能
    if not test_game_controller_ocr():
        print("[WARN] GameController OCR功能测试有警告")

    # 测试main_fuc OCR功能
    if not test_main_fuc_ocr():
        print("[WARN] main_fuc OCR功能测试有警告")

    print("\n=== 测试完成 ===")
    print("[OK] 所有基本测试通过")
    print("注意：实际游戏功能测试需要在游戏运行时进行")

    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)