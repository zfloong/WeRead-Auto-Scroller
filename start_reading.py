import cv2
import numpy as np
import pyautogui
import time
import webbrowser
import os
import random
from PIL import ImageGrab

# --- 核心配置区 ---
TARGET_URL = "https://weread.qq.com/web/reader/64032210721070a5640294f"#这里放 WX读书 的具体书籍链接

# 【重要】请确保文件夹里有这两张截图
BUTTON_IMAGES = ["next_page.png", "next_chapter.png"] 

# 动作间隔配置
PAGE_TURN_WAIT = 15  # 翻页后等待时间（秒）
SCROLL_WAIT = 4      # 滚动后等待时间（秒）
RUN_MINUTES = 2      # 运行总时长（分钟）

# --- 🚀 优化改动 1: 定义一个全局字典用来存图片数据 ---
TEMPLATES = {} 

def preload_images():
    """
    【性能优化】
    启动时一次性把所有图片读到内存里，避免循环中重复读硬盘
    """
    print("📂 正在预加载图片资源...")
    for img_name in BUTTON_IMAGES:
        if os.path.exists(img_name):
            # 读取图片并存入全局字典
            img_data = cv2.imread(img_name, 0)
            if img_data is not None:
                TEMPLATES[img_name] = img_data
                print(f"  - 已加载: {img_name}")
            else:
                print(f"  ❌ 读取失败: {img_name}")
        else:
            print(f"  ⚠️ 文件不存在: {img_name}")
    print("✅ 资源加载完毕。\n")

def find_and_click(image_name):
    """尝试寻找并点击指定的图片 (从内存中读取)"""
    try:
        # --- 🚀 优化改动 2: 直接从内存字典里拿数据，不查硬盘了 ---
        template = TEMPLATES.get(image_name)
        
        # 如果内存里没有这张图（比如加载失败了），就跳过
        if template is None:
            return False
            
        screen = np.array(ImageGrab.grab())
        screen_gray = cv2.cvtColor(screen, cv2.COLOR_RGB2GRAY)
        
        # 模板匹配
        res = cv2.matchTemplate(screen_gray, template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(res)

        if max_val >= 0.8: # 相似度阈值
            h, w = template.shape
            # 随机点击中心点附近
            center_x = max_loc[0] + w // 2 + random.randint(-5, 5)
            center_y = max_loc[1] + h // 2 + random.randint(-5, 5)
            
            pyautogui.click(center_x, center_y)
            print(f"✅ 点击成功: {image_name} (相似度: {max_val:.2f})")
            return True
    except Exception as e:
        print(f"⚠️ 识别出错: {e}")
    
    return False

def perform_scroll(counter):
    """
    根据计数器决定是向上滚还是向下滚
    规则：每7次操作为一个循环，前5次向下，后2次向上
    """
    # 取余数：0,1,2,3,4 -> 向下 | 5,6 -> 向上
    cycle_step = counter % 7 
    
    if cycle_step < 5:
        # --- 向下滚动 ---
        print(f"⬇️ [动作 {cycle_step+1}/7] 向下浏览...")
        scroll_amount = random.randint(-500, -300) # 负数是向下
        pyautogui.scroll(scroll_amount)
    else:
        # --- 向上滚动 (回看) ---
        print(f"⬆️ [动作 {cycle_step+1}/7] 向上回看...")
        scroll_amount = random.randint(300, 500)   # 正数是向上
        pyautogui.scroll(scroll_amount)

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    print(f"🚀 启动高级拟人阅读，将在 {RUN_MINUTES} 分钟后停止...")
    
    # --- 🚀 优化改动 3: 在打开网页前先加载图片 ---
    preload_images()
    
    webbrowser.open(TARGET_URL)
    time.sleep(10)
    
    start_time = time.time()
    end_time = start_time + (RUN_MINUTES * 60)
    
    # 初始化滚动计数器
    scroll_counter = 0
    
    try:
        while True:
            if time.time() >= end_time:
                print(f"\n⏰ 阅读结束。")
                break
            
            # --- 1. 优先找按钮（下一页 或 下一章） ---
            # 只要找到其中任何一个，就点击并重置滚动逻辑
            clicked = False
            for img_name in BUTTON_IMAGES:
                if find_and_click(img_name):
                    clicked = True
                    break # 找到一个就跳出，防止重复点击
            
            # --- 2. 逻辑分支 ---
            if clicked:
                # 如果翻页了，重置滚动计数器，从头开始读新页面
                scroll_counter = 0 
                wait_time = PAGE_TURN_WAIT + random.randint(0, 5)
                print(f"📖 翻页完成，重置计数，静读 {wait_time} 秒...")
                time.sleep(wait_time)
            else:
                # 没找到按钮，执行“5下2上”滚动逻辑
                perform_scroll(scroll_counter)
                
                # 计数器+1
                scroll_counter += 1
                
                wait_time = SCROLL_WAIT + random.randint(0, 2)
                time.sleep(wait_time)
                
            # 显示剩余时间
            remaining = int(end_time - time.time())
            if remaining > 0:
                print(f"⏳ 剩余: {remaining}s", end="\r")

    except KeyboardInterrupt:
        print("\n⏹ 用户手动停止。")

if __name__ == "__main__":
    main()