#!/usr/bin/env python
"""
探索RapidOCR API
"""
import sys
import os

# 添加当前目录到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def explore_rapidocr():
    """探索RapidOCR API"""
    print("=== 探索RapidOCR API ===")

    # 尝试导入
    try:
        import rapidocr_onnxruntime
        print("导入 rapidocr_onnxruntime 成功")

        # 查看模块内容
        print(f"模块内容: {dir(rapidocr_onnxruntime)}")

        # 尝试找到RapidOCR类
        if hasattr(rapidocr_onnxruntime, 'RapidOCR'):
            print("找到 RapidOCR 类")
            from rapidocr_onnxruntime import RapidOCR
        else:
            # 尝试导入rapidocr
            try:
                from rapidocr import RapidOCR
                print("从 rapidocr 导入 RapidOCR 类")
            except ImportError:
                print("无法找到 RapidOCR 类")
                return None

        # 初始化
        print("\n初始化RapidOCR...")
        ocr = RapidOCR()
        print(f"RapidOCR 初始化成功: {ocr}")

        # 查看对象方法
        print(f"\nOCR对象方法: {[m for m in dir(ocr) if not m.startswith('_')]}")

        # 测试调用
        print("\n测试调用方法...")
        # 创建测试图像
        import cv2
        import numpy as np

        test_image = np.ones((100, 200, 3), dtype=np.uint8) * 255
        cv2.putText(test_image, "123", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 0), 3)
        test_path = "test_explore.png"
        cv2.imwrite(test_path, test_image)

        # 尝试不同调用方式
        print("\n尝试 ocr() 调用...")
        try:
            result = ocr(test_path)
            print(f"ocr() 调用成功")
            print(f"结果类型: {type(result)}")
            print(f"结果: {result}")
        except Exception as e:
            print(f"ocr() 调用失败: {e}")

        print("\n尝试 ocr.ocr() 调用...")
        try:
            result = ocr.ocr(test_path)
            print(f"ocr.ocr() 调用成功")
            print(f"结果类型: {type(result)}")
            print(f"结果: {result}")
        except Exception as e:
            print(f"ocr.ocr() 调用失败: {e}")

        print("\n尝试 ocr.predict() 调用...")
        try:
            result = ocr.predict(test_path)
            print(f"ocr.predict() 调用成功")
            print(f"结果类型: {type(result)}")
            print(f"结果: {result}")
        except Exception as e:
            print(f"ocr.predict() 调用失败: {e}")

        # 清理
        if os.path.exists(test_path):
            os.remove(test_path)

        return ocr

    except Exception as e:
        print(f"探索失败: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    explore_rapidocr()