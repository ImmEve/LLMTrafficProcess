import configparser
import subprocess
import time
import os
import argparse
from web_driver import Webdriver

conf = configparser.ConfigParser()
conf.read('config.conf', encoding='UTF-8')
workdir = conf.get('global', 'workdir')


class Capture:
    def __init__(self, model, url, task, message, pcap_path, screenshot_path):
        self.tshark_interface = conf.get('capture', 'tshark_interface')
        self.tshark_path = conf.get('capture', 'tshark_path')
        self.pcap_path = pcap_path
        os.makedirs(self.pcap_path, exist_ok=True)
        self.screenshot_path = screenshot_path
        os.makedirs(self.screenshot_path, exist_ok=True)
        self.model = model
        self.url = url
        self.task = task
        self.message = message
        self.capture_time = 20
        self.wd = Webdriver(self.model, self.url, self.message)
    
    def cleanup(self):
        """显式清理资源"""
        if hasattr(self, 'wd') and self.wd:
            del self.wd
            self.wd = None

    # 开始记录网络流量
    def begin_tshark_mitm(self, pcapname):
        print('start tshark...')
        tsharkOut = open(pcapname, 'wb')
        tsharkCall = [self.tshark_path, '-F', 'pcap', '-i', self.tshark_interface, '-w', pcapname]
        tsharkProc = subprocess.Popen(tsharkCall, stdout=tsharkOut, executable=self.tshark_path)
        time.sleep(5)
        return tsharkProc, tsharkOut

    # 结束流量采集
    def end_tshark_mitm(self, tsharkProc, tsharkOut):
        tsharkProc.terminate()
        try:
            tsharkProc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            tsharkProc.kill()
            tsharkProc.wait()
        tsharkOut.close()
        time.sleep(3)

    # 提前退出流量采集
    def drop_out(self, tsharkProc, tsharkOut, pcapname):
        self.end_tshark_mitm(tsharkProc, tsharkOut)
        if os.path.exists(pcapname):
            for _ in range(5):
                try:
                    os.remove(pcapname)
                    break
                except PermissionError:
                    time.sleep(3)

    # 采集流量
    def capture_traffic(self, turn):
        for t in range(turn):
            # 开始记录网络流量
            self.wd.driver.get('about:blank')
            time.sleep(1)
            t_time = time.strftime('%Y_%m_%d_%H_%M_%S')
            pcapname = self.pcap_path + f'{self.model}_{self.task}_{t_time}.pcap'
            tsharkProc, tsharkOut = self.begin_tshark_mitm(pcapname)

            # 打开LLM网页端
            if self.wd.loop_get_url() == 0:
                self.drop_out(tsharkProc, tsharkOut, pcapname)
                continue

            # 与LLM进行会话
            control_llm = getattr(self.wd, f'control_{self.model}', None)
            if control_llm and control_llm() == 0:
                self.drop_out(tsharkProc, tsharkOut, pcapname)
                continue

            time.sleep(self.capture_time)
            # 结束流量采集
            self.end_tshark_mitm(tsharkProc, tsharkOut)
            # 保存截图
            # screenshotname = self.screenshot_path + f'{self.model}_{self.task}_{t_time}.png'
            # self.wd.driver.save_screenshot(screenshotname)


# 批量模型采集
def batch_model_capture(model_dict, task, message, turn, pcap_path, screenshot_path):
    for model, url in model_dict.items():
        capture = Capture(model, url, task, message, pcap_path, screenshot_path)
        try:
            capture.capture_traffic(turn)
        finally:
            capture.cleanup()  # 确保每次循环后清理资源


# 批量任务采集
def batch_task_capture(model, url, message_dict, turn, pcap_path, screenshot_path):
    for task, message in message_dict.items():
        capture = Capture(model, url, task, message, pcap_path, screenshot_path)
        try:
            capture.capture_traffic(turn)
        finally:
            capture.cleanup()  # 确保每次循环后清理资源


def main():
    # 模型和任务配置
    model_dict = {
        'kimi': 'https://kimi.moonshot.cn/',
        'deepseek': 'https://chat.deepseek.com/',
        'doubao': 'https://www.doubao.com/chat',
        # 'qwen': 'https://chat.qwen.ai/',
        'yuanbao': 'https://yuanbao.tencent.com/chat',
        # 'chatgpt': 'https://chatgpt.com/'
    }
    
    message_dict = {
        'write': 'Please help me write a 100-word essay about safety. Do not do any other things. Answer only in English.',
        'translation': 'Please help me translate "Encrypted traffic analysis is an important method in network supervision" into French. Do not do any other things. Answer only in French.',
        'code': 'Please help me write a piece of Python code to compute the result of 10 factorial. Do not do any other things. Answer only in English.',
        'figure': 'Please help me draw a picture that depicts a little girl in a dress carrying a schoolbag while walking on her way home. Do not do any other things. Answer only in English.',
        'video': 'Please help me create a video that depicts a little girl in a dress carrying a schoolbag while walking on her way home. Do not do any other things. Answer only in English.',
        'audio': 'Please help me create a 5-second piece of audio that is gentle and melodious. Do not do any other things. Answer only in English.',
        'ppt': 'Please help me create a three-page PPT with the theme of encrypted traffic analysis. Do not do any other things. Answer only in English.'
    }
    
    # 创建命令行解析器
    parser = argparse.ArgumentParser(description='LLM流量采集工具')
    parser.add_argument('mode', choices=['single', 'batch_model', 'batch_task'], 
                        help='采集模式: single(单条采集), batch_model(批量模型采集), batch_task(批量任务采集)')
    parser.add_argument('-m', '--model', type=str, 
                        help='模型名称 (single和batch_task模式需要)')
    parser.add_argument('-t', '--task', type=str, 
                        help='任务类型 (single和batch_model模式需要)')
    parser.add_argument('-n', '--turn', type=int, default=1, 
                        help='采集轮数 (默认: 1)')
    parser.add_argument('--models', nargs='+', 
                        help='批量模型采集时指定的模型列表 (可选，默认全部)')
    parser.add_argument('--tasks', nargs='+', 
                        help='批量任务采集时指定的任务列表 (可选，默认全部)')
    parser.add_argument('--pcap_path', type=str, default=workdir + conf.get('capture', 'pcap_path'),
                        help='pcap文件保存路径 (默认: 从config.conf读取)')
    parser.add_argument('--screenshot_path', type=str, default=workdir + conf.get('capture', 'screenshot_path'),
                        help='截图文件保存路径 (默认: 从config.conf读取)')
    
    args = parser.parse_args()
    
    # 模式1: 单条采集
    if args.mode == 'single':
        if not args.model or not args.task:
            parser.error('single模式需要指定 --model 和 --task')
        
        if args.model not in model_dict:
            parser.error(f'不支持的模型: {args.model}，可选: {list(model_dict.keys())}')
        
        if args.task not in message_dict:
            parser.error(f'不支持的任务: {args.task}，可选: {list(message_dict.keys())}')
        
        print(f'[单条采集] 模型: {args.model}, 任务: {args.task}, 轮数: {args.turn}')
        capture = Capture(args.model, model_dict[args.model], args.task, message_dict[args.task], 
                         args.pcap_path, args.screenshot_path)
        try:
            capture.capture_traffic(args.turn)
        finally:
            capture.cleanup()
    
    # 模式2: 批量模型采集
    elif args.mode == 'batch_model':
        if not args.task:
            parser.error('batch_model模式需要指定 --task')
        
        if args.task not in message_dict:
            parser.error(f'不支持的任务: {args.task}，可选: {list(message_dict.keys())}')
        
        # 确定要采集的模型列表
        models_to_capture = model_dict
        if args.models:
            invalid_models = [m for m in args.models if m not in model_dict]
            if invalid_models:
                parser.error(f'不支持的模型: {invalid_models}，可选: {list(model_dict.keys())}')
            models_to_capture = {m: model_dict[m] for m in args.models}
        
        print(f'[批量模型采集] 模型: {list(models_to_capture.keys())}, 任务: {args.task}, 轮数: {args.turn}')
        batch_model_capture(models_to_capture, args.task, message_dict[args.task], args.turn,
                          args.pcap_path, args.screenshot_path)
    
    # 模式3: 批量任务采集
    elif args.mode == 'batch_task':
        if not args.model:
            parser.error('batch_task模式需要指定 --model')
        
        if args.model not in model_dict:
            parser.error(f'不支持的模型: {args.model}，可选: {list(model_dict.keys())}')
        
        # 确定要采集的任务列表
        tasks_to_capture = message_dict
        if args.tasks:
            invalid_tasks = [t for t in args.tasks if t not in message_dict]
            if invalid_tasks:
                parser.error(f'不支持的任务: {invalid_tasks}，可选: {list(message_dict.keys())}')
            tasks_to_capture = {t: message_dict[t] for t in args.tasks}
        
        print(f'[批量任务采集] 模型: {args.model}, 任务: {list(tasks_to_capture.keys())}, 轮数: {args.turn}')
        batch_task_capture(args.model, model_dict[args.model], tasks_to_capture, args.turn,
                          args.pcap_path, args.screenshot_path)


if __name__ == '__main__':
    main()
    """
    python src/capture/capture_traffic.py -h
    python src/capture/capture_traffic.py single -m kimi -t write -n 1 --pcap_path data/traffic/train/
    python src/capture/capture_traffic.py batch_model -t write -n 1 --pcap_path data/traffic/train/
    python src/capture/capture_traffic.py batch_task -m doubao -n 1 --pcap_path data/traffic/train/
    """