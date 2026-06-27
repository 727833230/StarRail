import cv2


def get_image_similarity(img1_path, img2_path):
    """计算两张图片的相似度"""
    img1 = cv2.imread(img1_path)
    img2 = cv2.imread(img2_path)

    if img1 is None or img2 is None:
        return 0

    # 统一尺寸
    img2 = cv2.resize(img2, (img1.shape[1], img1.shape[0]))

    # 计算相似度
    result = cv2.matchTemplate(img1, img2, cv2.TM_CCOEFF_NORMED)
    return result[0][0]


# 使用
similarity = get_image_similarity("D:/StarRail/StarRail/img/battle_img/share/Robin.png",
                                  "D:/StarRail/StarRail/img/battle_img/share/1.png")
print(f"相似度: {similarity:.4f}")

