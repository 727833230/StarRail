"""
测试RapidOCR替换效果
"""
import sys
import os

# 添加模块路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_rapidocr_import():
    """测试RapidOCR导入"""
    try:
        from rapidocr_onnxruntime import RapidOCR
        print("[OK] RapidOCR导入成功")
        return True
    except ImportError as e:
        print(f"[FAIL] RapidOCR导入失败: {e}")
        return False

def test_rapidocr_api():
    """测试RapidOCR API"""
    try:
        from rapidocr_onnxruntime import RapidOCR
        ocr = RapidOCR()
        print("[OK] RapidOCR初始化成功")

        # 测试创建测试图像
        import cv2
        import numpy as np

        # 创建测试图像
        test_image = np.ones((100, 200, 3), dtype=np.uint8) * 255
        cv2.putText(test_image, "123", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 0), 3)

        # 保存测试图像
        test_path = "test_ocr.png"
        cv2.imwrite(test_path, test_image)

        # 测试调用
        try:
            result = ocr(test_path)
            print(f"[OK] RapidOCR调用成功，结果类型: {type(result)}")
            print(f"结果结构: {result}")

            # 解析结果
            if result:
                if isinstance(result, tuple):
                    ocr_data = result[0]
                else:
                    ocr_data = result

                print(f"OCR数据: {ocr_data}")

                if ocr_data and len(ocr_data) > 0:
                    print(f"识别的文本: {ocr_data[0][1] if isinstance(ocr_data[0], list) and len(ocr_data[0]) > 1 else '未知'}")
        except Exception as e:
            print(f"[FAIL] RapidOCR调用失败: {e}")
            # 尝试其他可能的调用方式
            try:
                result = ocr.ocr(test_path)
                print(f"[OK] 使用ocr.ocr()调用成功")
                print(f"结果: {result}")
            except Exception as e2:
                print(f"[FAIL] ocr.ocr()调用也失败: {e2}")

        # 清理
        if os.path.exists(test_path):
            os.remove(test_path)

    except Exception as e:
        print(f"[FAIL] RapidOCR测试失败: {e}")
        return False

def test_game_controller():
    """测试GameController修改"""
    try:
        from module.game_controller import GameController
        print("[OK] GameController导入成功")

        # 测试体力识别方法
        stamina = GameController.get_current_stamina(use_reserve=False)
        print(f"体力识别结果: {stamina}")

        return True
    except Exception as e:
        print(f"[FAIL] GameController测试失败: {e}")
        return False

if __name__ == "__main__":
    print("=== 测试RapidOCR替换 ===")

    print("\n1. 测试导入...")
    import_ok = test_rapidocr_import()

    if import_ok:
        print("\n2. 测试API...")
        test_rapidocr_api()

    print("\n3. 测试GameController...")
    test_game_controller()