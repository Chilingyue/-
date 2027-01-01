import cv2
import numpy as np
import pyautogui
import mss
import time
import os
import sys
import ctypes

# ====================== 配置参数 ======================
# pyinstaller -F --icon="icon.ico" --name "自动点击x5" --add-data "icon.ico;." --add-data "yuanshen_target1.png;." yuanshen.py
"""
-F：打包为单个 exe 文件（方便使用，缺点是体积稍大）
-w：无控制台窗口（如果需要看打印日志，去掉-w）
--name：指定 exe 文件名称（可选）
auto_click.py：你的代码文件名
--add-data:打包依赖文件
"""
# 解决打包问题
def resource_path(relative_path):
    #获取打包后资源文件的绝对路径
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)
# 给定图片的路径
print(resource_path("yuanshen_target1.png"))

stream = np.fromfile(resource_path("yuanshen_target1.png"), dtype=np.uint8)
template = cv2.imdecode(stream, 0)
if template is None:
    raise FileNotFoundError(f"未找到目标图片!")

# 屏幕检测区域：左上角(x1,y1) 到 右下角(x2,y2)
X1 = 66
Y1 = 38
X2 = 66+13  # x+a
Y2 = 38+20  # y+b
# 匹配成功后要点击的坐标(dx,dy)
CLICK_X = 1300  # 你指定的dx
CLICK_Y = 800  # 你指定的dy
# 匹配阈值（0-1，值越高匹配越严格）
MATCH_THRESHOLD = 0.85
# 检测周期0.3s
DETECT_INTERVAL = 0.3

# ====================== 核心功能 ======================
def capture_screen_region(x1, y1, x2, y2):
    """截取屏幕指定区域并转换为灰度图"""
    global sct
    monitor = {"top": y1, "left": x1, "width": x2-x1, "height": y2-y1}
    screen_shot = np.array(sct.grab(monitor))
    gray_shot = cv2.cvtColor(screen_shot, cv2.COLOR_BGRA2GRAY)
    return gray_shot

def match_image(template, screen_gray):
    """模板匹配，返回是否匹配成功"""
    result = cv2.matchTemplate(screen_gray, template, cv2.TM_CCOEFF_NORMED)
    # 获取最大匹配值
    max_val = np.max(result)
    # 如果匹配值超过阈值，认为匹配成功
    if max_val >= MATCH_THRESHOLD:
        # 左键点击(dx,dy)
        pyautogui.click(CLICK_X,CLICK_Y)
        time.sleep(0.3)
        print(f"匹配成功！已点击坐标：({CLICK_X}, {CLICK_Y})")
    elif max_val>0.75:
        print(max_val)
        if np.random.rand()<0.75:
            pyautogui.click(CLICK_X, CLICK_Y)

def run_as_admin():
    """以管理员权限重启当前程序"""
    if not ctypes.windll.shell32.IsUserAnAdmin():
        print("检测到无管理员权限，正在自动请求...")
        # 以管理员权限启动新进程
        ctypes.windll.shell32.ShellExecuteW(
            None, "runas", sys.executable, os.path.abspath(sys.argv[0]), None, 1
        )
        # 退出原进程
        sys.exit(0)

if __name__ == "__main__":
    run_as_admin()
    sct=mss.mss()
    print("图像检测程序(1920*1080)已启动...")
    print(f"检测区域：({X1}, {Y1}) - ({X2-1}, {Y2-1})")
    print(f"匹配阈值：{MATCH_THRESHOLD}")
    print("开始执行，按 Ctrl+C 停止程序\n")
    try:
        while True:
            # 1. 截取屏幕指定区域
            screen_gray = capture_screen_region(X1, Y1,X2, Y2)
            # 2. 图像匹配
            match_image(template, screen_gray)
            # 3. 控制检测频率
            time.sleep(DETECT_INTERVAL)
    except KeyboardInterrupt:
        print("\n程序已停止")
    except Exception as e:
        print(f"\n程序出错：{e}")
    sct.close()
    input("\n按回车键退出程序...")  # exe环境才暂停
    sys.exit(0)  # 正常退出程序