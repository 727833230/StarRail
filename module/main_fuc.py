import cv2
import pyautogui
import random
import time
import pygetwindow as gw
from rapidocr_onnxruntime import RapidOCR
import os
# import resources  # 暂时注释掉，因为可能不需要
import public_data


Img_Path = public_data.Img_Path


def minimize_pycharm_easy():
    """
    使用pygetwindow简化窗口操作
    最小化当前PyCharm窗口
    """
    try:
        # 查找所有包含PyCharm的窗口
        pycharm_windows = gw.getWindowsWithTitle('StarRail')

        for window in pycharm_windows:
            if window.visible:
                window.minimize()
                print(f"已最小化: {window.title}")
        auto_click((970,920))
        return len(pycharm_windows) > 0

    except Exception as e:
        print(f"错误: {e}")
        return False




def chaxun():
    """
    查询当前有多少体力，前提是要在可以看到体力剩余的界面
    :param img_Path: 体力截图的路径
    :return:
    """
    try:
        pyautogui.screenshot().save(Img_Path+"/screenshot.png")
        img = cv2.imread(Img_Path+"/screenshot.png")
        img_moban = cv2.imread(Img_Path+"/tili1.png")
        height,weight,i = img_moban.shape
        result = cv2.matchTemplate(img,img_moban,cv2.TM_SQDIFF_NORMED)
        upper_left = cv2.minMaxLoc(result)[2]
        upper_right = [int(upper_left[0]+weight),int(upper_left[1]+height)]
        img_goal = img[upper_left[1]:upper_right[1],upper_left[0]:upper_right[0]] #截取体力部分截图，方便识别
        gray = cv2.cvtColor(img_goal, cv2.COLOR_BGR2GRAY)
        cv2.imwrite(Img_Path+"/tili_goal.png", gray)
        data = wenzi(Img_Path+"/tili_goal.png")                    #data接收剩余体力
        return data
    except:
        print("检测失败")
        return 0




def zhiyuan(role_Path):
    """
    差分宇宙的支援
    :return:
    """
    auto_click_pro(Img_Path+"/zhiyuan.png")
    time.sleep(2)
    auto_click_pro1(role_Path)



def zhiyuan1(role_path):
    """
    除差分宇宙之外的支援
    :return:
    """
    auto_click_pro(Img_Path+"/zhiyuan1.png")
    time.sleep(2)
    auto_click_pro1(role_path)
    time.sleep(2)
    auto_click(get_xy(Img_Path+"/rudui.png"))


def xuanze(i,role_Path):
    """
    根据选择的副本不同，选择副本
    1~12(模拟宇宙)：
    1.翁瓦克


    13~20(天赋材料):
    13：毁灭
    14：存护
    15：巡猎
    16：丰饶
    17：智识
    18：同谐
    19：虚无
    20：记忆

    :param i:
    :return:
    """
    if  i<13:
        auto_click_pro(Img_Path+"/yuzhou.png")
        auto_click_pro(Img_Path+"/chafen.png")
        auto_click_pro(Img_Path+"/go.png")
        time.sleep(2)
        if xuntu(Img_Path+"/guize.png")   :         #检测是否进入差分宇宙奖励界面
            pyautogui.press("esc")
            print("检测到进入差分宇宙奖励界面")
            time.sleep(2)
        auto_click_pro(Img_Path+"/kaishi.png")
        auto_click_pro(Img_Path+"/tiqu.png")

        while not xuntu(public_data.fuben_yuzhou[i-1]):
            auto_drag_left()
        auto_click(get_xy(public_data.fuben_yuzhou[i-1]))
        time.sleep(2)
        while xuntu(Img_Path+"/zhiyuanwei.png"):
              zhiyuan(role_Path)
        auto_click_pro(Img_Path+"/kaida.png")
        time.sleep(5)
    if i > 12:
        auto_click_pro(Img_Path + "/tianfu.png")
        time.sleep(1)
        while not xuntu(public_data.fuben_tianfu[i-13]):
            auto_drag_up1()
        auto_click(get_xy(public_data.fuben_tianfu[i-13]))
        time.sleep(2)
        auto_click_pro(Img_Path + "/tianfu1.png")
        while not xuntu(Img_Path + "/cishu.png"):
            time.sleep(2)
        x = get_xy(Img_Path + "/cishu.png")
        for y in range(5):
            auto_click(x)
            time.sleep(1)
        auto_click(get_xy(Img_Path + "/kaida1.png"))
        auto_click(get_xy(Img_Path + "/zhiyuan1.png"))
        zhiyuan1(role_Path)
        auto_click_pro(Img_Path+"/kaida.png")
        time.sleep(5)









    return


def  zhandou():
    x = 1
    while xuntu(Img_Path+"/tuichu.png") and x <20:
        pyautogui.press("w")
        time.sleep(1)
        pyautogui.click()
        time.sleep(1)
        x += 1

    if x > 20 :
        print("进入战斗超时，退出副本重进")
        return False
    return True


def auto_fight(cishu):
    for i in range(cishu) :
        print(f"开始第{i+1}次战斗")
        time.sleep(5)
        while xuntu(Img_Path+"/auto.png"):
            auto_click_pro(Img_Path+"/auto.png")
            time.sleep(2)
        while not xuntu(Img_Path+"/zailai.png"):
            time.sleep(2)
        print(f"第{i+1}次战斗结束")
        if i+1<cishu:
            auto_click_pro(Img_Path+"/zailai.png")
        else:
            auto_click_pro(Img_Path+"/back.png")
            print("战斗结束，返回领奖励")







def wenzi(img_goal):
    """
    :param img_goal: 要识别的体力
    :return: 返回剩余体力
    """
    try:
        print("正在识别剩余体力")
        ocr = RapidOCR()
        data = ocr(img_goal)
        # RapidOCR返回元组 (ocr_data, timings)
        if data:
            ocr_data = data[0]  # 第一个元素是识别结果列表
            if ocr_data and len(ocr_data) > 0:
                # ocr_data[0] 是 [bbox, text, confidence]
                text = ocr_data[0][1]
            else:
                text = ''
        else:
            text = ''
        number = text.split('/')[0]
        print(f"当前剩余{number}体力")
        return number
    except:
        print("识别失败，重试")
        y = get_xy(Img_Path+"/daohang.png")
        time.sleep(1)
        auto_click(y)
        wenzi(img_goal)


def cishu1(i,tili):
    if i < 12 or i >20:
        cishu = tili // 40
    else: cishu = tili // 60
    return cishu

def renwu(i):
    """
    计算当前能打几次所选副本
    :param i: 副本编号
    :return: 能打的次数
    """
    print("开始检测剩余体力")
    x = get_xy(Img_Path+"/1.png")
    pyautogui.keyDown("alt")
    time.sleep(2)
    auto_click(x)
    time.sleep(1)
    pyautogui.keyUp("alt")
    time.sleep(2)
    y = get_xy(Img_Path+"/daohang.png")
    time.sleep(1)
    auto_click(y)
    tili = int(chaxun())
    cishu = cishu1(i,tili)
    print(f"当前可以打所选副本{cishu}次")
    return cishu



def xuntu(Path_goal):
    """
    查找目标图片是否在屏幕中，返回布尔值
    :param Path_goal:
    :return: True or False
    """
    try:
        # confidence参数需要安装OpenCV, grayscale=True可加速匹配但可能降低准确性:cite[9]
        pyautogui.screenshot().save(Img_Path+"/screenshot.png")
        img = cv2.imread(Img_Path+"/screenshot.png")
        img_goal = cv2.imread(Path_goal)
        height, width, i = img_goal.shape
        result = cv2.matchTemplate(img,img_goal,cv2.TM_SQDIFF_NORMED)
        upper_left = cv2.minMaxLoc(result)[2]
        location = pyautogui.locateOnScreen(Path_goal,
                                            region=(upper_left[0], upper_left[1], width, height),
                                            confidence=0.8,
                                            grayscale=False)
        if location is not None:
            # print("找到点击位置在：", location)
            found = True
        else:
            # print("未找到点击位置。")
            found = False
        return found
    except pyautogui.ImageNotFoundException: # 某些版本可能抛出异常
        # print("未找到点击位置。")
        return False








def zhujiemian():
    """
    按esc直到检测到左上角小手机
    :return:
    """
    i = xuntu(Img_Path+"/shouji.png")
    if i:
        print("当前已在主界面")
    else:
        while not i:
            pyautogui.press("esc")
            time.sleep(2)
            i = xuntu(Img_Path+"/shouji.png")
            if i:
                print("已返回主界面")


def yueka():
    """
    检测小月卡，直到小月卡被领取，若没有小月卡，直接跳过
    :return: 无
    """
    try:
        yueka = xuntu(Img_Path+"/yueka.png")
        if not yueka:
            print("未检测到小月卡")
            return
        print("识别到小月卡，开始自动领取")
        while yueka:  # 当检测到月卡时继续循环
            auto_click((970, 920))
            time.sleep(1)
            # 重新检测月卡状态
            yueka = xuntu(Img_Path+"/yueka.png")
            # 可以添加一些安全机制，避免无限循环
            # 比如设置最大尝试次数
        print("已成功领取小月卡")
    except:
        print("小月卡领取失败")




def get_xy(img_Path):
    """
    获取要点击的图片的中心点坐标
    :param img_Path: 目标图片路径
    :return: 返回点击目标坐标
    """
    random_number = random.randint(45, 55)
    random_number1 = random.randint(90, 100)                          #两个随机数相除，结果约为1/2
    pyautogui.screenshot().save(Img_Path+"/screenshot.png")
    img = cv2.imread(Img_Path+"/screenshot.png")
    img_moban = cv2.imread(img_Path)
    height,weight,i = img_moban.shape
    result = cv2.matchTemplate(img,img_moban,cv2.TM_SQDIFF_NORMED)
    upper_left = cv2.minMaxLoc(result)[2]
    avg = (int(upper_left[0]+(weight*random_number/random_number1)),
           int(upper_left[1]+(height*random_number/random_number1)))       #最终结果在要点击的图片中心点附近
    return avg

def auto_click(avg):
    pyautogui.click(avg[0],avg[1])
    time.sleep(1)


def auto_drag_left():
    pyautogui.mouseDown(1423,875)
    time.sleep(1)
    pyautogui.dragTo(x=(-1000),y=None,duration=2,mouseDownUp=False)
    time.sleep(3)
    pyautogui.mouseUp()


def auto_drag_up():
    """
    从下往上翻(支援位)
    :return:
    """
    pyautogui.mouseDown(320, 850)
    time.sleep(1)
    pyautogui.dragTo(x=None, y=-1, duration=2, mouseDownUp=True)
    # time.sleep(3)
    # pyautogui.mouseUp()

def auto_drag_up1():
    pyautogui.mouseDown(1050, 350)
    time.sleep(1)
    pyautogui.dragTo(x=None, y=-1, duration=1, mouseDownUp=True)
    # time.sleep(2)
    # pyautogui.mouseUp()





def auto_click_pro(img_Path):
    """
    先查询要点击的图片是否在当前页面
    若存在才点击，否则跳过
    :return:
    """
    x = xuntu(img_Path)
    if x :
        auto_click(get_xy(img_Path))
        time.sleep(1)
    else:
        time.sleep(1)


def auto_click_pro1(img_Path):
    """
    找支援角色专用！！！
    先查询要点击的图片是否在当前页面
    若存在才点击，否则跳过
    :return:
    """
    x = xuntu(img_Path)
    if x :
        y = get_xy(img_Path)
        auto_click(y)
    else:
        while not x :
            print("未找到目标角色，往下翻支援列表")
            auto_drag_up()
            x = xuntu(img_Path)
        y = get_xy(img_Path)
        auto_click(y)









def main1(task_number,role_number):
    """主函数，接收任务编号"""
    role_Path = public_data.role_Path[role_number-1]
    try:
        time.sleep(3)
        zhujiemian()

        # 使用传入的参数
        i = int(task_number)  # 转换为整数
        state = True
        while state:
            cishu = renwu(i)
            if cishu >0:
                print(f"开始执行副本: {i}")
                xuanze(i,role_Path)
                if i < 13 :
                    while zhandou():
                        if zhandou() :
                            auto_fight(cishu)
                            time.sleep(5)
                            break
                        else:
                            cishu = renwu(i)
                            xuanze(i,role_Path)
                elif i >12:
                    auto_fight(cishu)
                    zhujiemian()



            if cishu == 0 :
                if get_reward():
                   print("委托奖励领取完毕")
                else:
                    print("当前体力已清空，但不足以领取全部委托奖励")
                state = False
        print("所有任务执行完毕，关闭游戏(可选)")
        # window = gw.getWindowsWithTitle('崩坏：星穹铁道')[0]
        # window.close()

    except Exception as e:
        print(f"程序执行出错: {e}")


def get_reward():
    """
    领取委托奖励
    :return:
    """
    while not xuntu(Img_Path+'/lingqu.png'):
        if xuntu(Img_Path+'/reward.png'):
            auto_click(get_xy(Img_Path+'/reward.png'))
        elif xuntu(Img_Path+'/1.png'):
            x = get_xy(Img_Path + "/1.png")
            pyautogui.keyDown("alt")
            time.sleep(2)
            auto_click(x)
            time.sleep(1)
            pyautogui.keyUp("alt")
            time.sleep(2)
    while xuntu(Img_Path+'/lingqu.png'):
        auto_click_pro(Img_Path+'/lingqu.png')
        time.sleep(1)
    while xuntu(Img_Path+'/jiangli.png'):
        auto_click_pro(Img_Path + '/jiangli.png')
        time.sleep(1)

    x = xuntu(Img_Path + '/jiangli1.png')
    return not x



def open_game():
    """
    启动游戏并进入游戏
    :return:
    """
    try:
        os.startfile(public_data.Game_Path)
        time.sleep(2)
        minimize_pycharm_easy()
        while True:
            if xuntu(Img_Path+'/open.png'):
                time.sleep(2)
                auto_click_pro(Img_Path+'/open.png')
                time.sleep(5)

            elif xuntu(Img_Path+'/yueka.png') or xuntu(Img_Path+'/shouji.png'):
                break

    except:
        print("登录失败，退出重试")
        window = gw.getWindowsWithTitle('崩坏：星穹铁道')[0]
        window.close()
        time.sleep(5)
        print("重新打开游戏")
        open_game()






# def main():
#     """
#     提前输入副本编号以及支援角色编号
#     task_number:
#      1~12(模拟宇宙)：
#     1.翁瓦克
#
#
#     13~20(天赋材料):
#     13：毁灭
#     14：存护
#     15：巡猎
#     16：丰饶
#     17：智识
#     18：同谐
#     19：虚无
#     20：记忆
#
#
#     role_number:
#     1：遐蝶
#     2：飞霄
#     3：白厄
#     :return:
#     """
#     try:
#         open_game()
        # time.sleep(10)
        yueka()
        # task_number = 20
        # role_number = 1
        # main1(task_number,role_number)
        # print(1)



    # except:
    #     print("程序出错，终止运行")

# if __name__ == '__main__':
#     main()
