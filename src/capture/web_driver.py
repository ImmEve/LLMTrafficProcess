import configparser
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


class Webdriver():
    def __init__(self, model, url, message):
        conf = configparser.ConfigParser()
        conf.read('config.conf', encoding='UTF-8')
        self.workdir = conf.get('global', 'workdir')
        self.chrome_driver_path = self.workdir + conf.get('capture', 'chrome_driver_path')
        self.chrome_user_data_path = conf.get('capture', 'chrome_user_data_path')
        self.errorlog = self.workdir + conf.get('capture', 'errorlog')
        self.loop_count = 10
        self.model = model
        self.url = url
        self.message = message
        self.driver = self.chrome_driver_init()

    def __del__(self):
        try:
            if hasattr(self, 'driver') and self.driver:
                self.driver.quit()
        except:
            pass

    # 初始化chrom driver
    def chrome_driver_init(self):
        options = webdriver.ChromeOptions()
        service = Service(self.chrome_driver_path)
        options.add_argument('--user-data-dir=' + self.chrome_user_data_path)
        options.add_argument('--disable-cache')
        options.add_argument('--disk-cache-size=0')
        options.add_argument('--disable-blink-features=AutomationControlled')
        driver = webdriver.Chrome(service=service, options=options)
        driver.set_window_size(1000, 30000)
        wait = WebDriverWait(driver, 100)
        return driver

    # 持续访问URL直到成功
    def loop_get_url(self):
        for i in range(0, self.loop_count):
            try:
                time.sleep(3)
                self.driver.get(self.url)
                print(f'{self.model}: visit success')
                return 1
            except:
                pass
        print(f'{self.model}: visit error')
        with open(self.errorlog, 'a') as f:
            f.write(f'{self.model}: visit error\n')
        return 0

    # 控制Kimi
    def control_kimi(self):
        for i in range(0, self.loop_count):
            try:
                time.sleep(3)
                input_box = self.driver.find_element(By.XPATH, '//*[@id="page-layout-container"]/div/div[2]/div/div[2]/div[1]/div/div')
                input_box.click()
                input_box.clear()
                input_box.send_keys(self.message)
                time.sleep(3)
                send_button = self.driver.find_element(By.XPATH, '//*[@id="page-layout-container"]/div/div[2]/div/div[2]/div[2]/div[2]/div[4]/div')
                send_button.click()
                return 1
            except:
                pass
        print(f'{self.model}: control error')
        with open(self.errorlog, 'a') as f:
            f.write(f'{self.model}: control error\n')
        return 0

    # 控制Deepseek
    def control_deepseek(self):
        for i in range(0, self.loop_count):
            try:
                time.sleep(3)
                input_box = self.driver.find_element(By.XPATH, '//textarea')
                input_box.clear()
                input_box.send_keys(self.message)
                time.sleep(3)
                self.driver.find_element(By.XPATH, '//div[@role="button" and contains(@class, "_7436101")]').click()
                return 1
            except:
                pass
        print(f'{self.model}: control error')
        with open(self.errorlog, 'a') as f:
            f.write(f'{self.model}: control error\n')
        return 0

    # 控制Doubao
    def control_doubao(self):
        for i in range(0, self.loop_count):
            try:
                time.sleep(3)
                input_box = self.driver.find_element(By.XPATH, '//textarea')
                input_box.clear()
                input_box.send_keys(self.message)
                time.sleep(3)
                self.driver.find_element(By.XPATH, '//*[@id="flow-end-msg-send"]').click()
                return 1
            except:
                pass
        print(f'{self.model}: control error')
        with open(self.errorlog, 'a') as f:
            f.write(f'{self.model}: control error\n')
        return 0

    # 控制Qwen
    def control_qwen(self):
        for i in range(0, self.loop_count):
            try:
                time.sleep(3)
                input_box = self.driver.find_element(By.XPATH, '//textarea')
                input_box.clear()
                input_box.send_keys(self.message)
                time.sleep(3)
                self.driver.find_element(By.XPATH, '//*[@id="chat-message-input"]/div[2]/div/div/div[1]/div[3]/div[2]/button').click()
                return 1
            except:
                pass
        print(f'{self.model}: control error')
        with open(self.errorlog, 'a') as f:
            f.write(f'{self.model}: control error\n')
        return 0

    # 控制Yuanbao
    def control_yuanbao(self):
        for i in range(0, self.loop_count):
            try:
                time.sleep(3)
                input_box = self.driver.find_element(By.XPATH, '//*[@id="app"]/div/div[5]/div/div/div[1]/div/div[1]/div/div[3]/div/div[7]/div/div/div[2]/div[2]/div/div/div/div')
                input_box.clear()
                input_box.send_keys(self.message)
                time.sleep(3)
                self.driver.find_element(By.XPATH, '//*[@id="yuanbao-send-btn"]/span').click()
                return 1
            except:
                pass
        print(f'{self.model}: control error')
        with open(self.errorlog, 'a') as f:
            f.write(f'{self.model}: control error\n')
        return 0

    # 控制ChatGPT
    def control_chatgpt(self):
        for i in range(0, self.loop_count):
            try:
                time.sleep(3)
                input_box = self.driver.find_element(By.XPATH, '//*[@id="thread-bottom"]/div/div/div[2]/form/div[2]/div/div[1]/div')
                input_box.clear()
                input_box.send_keys(self.message)
                time.sleep(3)
                self.driver.find_element(By.XPATH, '//*[@id="composer-submit-button"]').click()
                return 1
            except:
                pass
        print(f'{self.model}: control error')
        with open(self.errorlog, 'a') as f:
            f.write(f'{self.model}: control error\n')
        return 0
        
        
if __name__ == '__main__':
    model_dict = {
        'kimi': 'https://kimi.moonshot.cn/',
        'deepseek': 'https://chat.deepseek.com/',
        'doubao': 'https://www.doubao.com/chat',
        'qwen': 'https://chat.qwen.ai/',
        'yuanbao': 'https://yuanbao.tencent.com/chat',
        'chatgpt': 'https://chatgpt.com/',
    }
    message_dict = {
        'write': 'Please help me write a 100-word essay about safety.',
        'translation': 'Please help me translate "Encrypted traffic analysis is an important method in network supervision" into English.',
        'code': 'Please help me write a piece of Python code to compute the result of 10 factorial.',
        'figure': 'Please help me draw a picture that depicts a little girl in a dress carrying a schoolbag while walking on her way home.',
        'video': 'Please help me create a video that depicts a little girl in a dress carrying a schoolbag while walking on her way home.',
        'music': 'Please help me create a 5-second piece of music that is gentle and melodious.',
        'ppt': 'Please help me create a three-page PPT with the theme of encrypted traffic analysis.'
    }
    wd = Webdriver('qwen', model_dict['qwen'], message_dict['write'])
    wd.loop_get_url()
    wd.control_qwen()
    time.sleep(5)