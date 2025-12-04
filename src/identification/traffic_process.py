import socket
import os
import csv
import argparse
import time
from scapy.all import rdpcap, IP, TCP, Raw


class Traffic:
    def __init__(self, pcap, sni_list):
        self.pcap = pcap
        self.sni_list = sni_list
        self.sni_byte_list = [sni.encode('utf-8') for sni in sni_list]
        self.get_llm_flow()
        self.get_packet_seqence()

    def get_llm_flow(self):
        """提取所有符合SNI条件的流"""
        packets = rdpcap(self.pcap)
        self.flows = {}

        for packet in packets:
            if IP in packet and TCP in packet:
                ip = packet[IP]
                tcp = packet[TCP]
                src_ip = ip.src
                dst_ip = ip.dst
                src_port = tcp.sport
                dst_port = tcp.dport

                # 构建流的两个方向标识
                flow_forward = (src_ip, dst_ip, src_port, dst_port)
                flow_reverse = (dst_ip, src_ip, dst_port, src_port)

                # 检查是否属于已匹配的流
                if flow_forward in self.flows.keys():
                    self.flows[flow_forward].append(packet)
                elif flow_reverse in self.flows.keys():
                    self.flows[flow_reverse].append(packet)
                else:
                    # 检查443端口的包
                    if tcp.dport == 443 and Raw in packet:
                        try:
                            raw_data = bytes(packet[Raw].load)
                            for sni_bytes in self.sni_byte_list:
                                if sni_bytes in raw_data:
                                    # 将流的两个方向都添加到集合中
                                    self.flows[flow_forward] = [packet]
                                    break
                        except:
                            pass

    def get_packet_seqence(self):
        """提取有payload的响应包大小序列"""
        self.response_sequences = {flow: [] for flow in self.flows.keys()}

        for flow_key, packets in self.flows.items():
            local_ip = flow_key[0]
            for packet in packets:
                if IP in packet and TCP in packet:
                    ip = packet[IP]
                    src_ip = ip.src
                    if src_ip != local_ip and Raw in packet:
                        packet_size = len(packet)
                        if 100 < packet_size < 1000:
                            self.response_sequences[flow_key].append(packet_size)


def process_single_pcap(pcap_file, sni_list):
    """处理单个pcap文件并打印结果"""
    print(f'处理文件: {pcap_file}')

    try:
        # 处理流量
        traffic = Traffic(pcap_file, sni_list)

        # 打印响应包大小序列
        for flow_key, sequence in traffic.response_sequences.items():
            response_sequence_str = '/'.join(map(str, sequence))
            print(f'流: {flow_key}, 响应包大小序列: {response_sequence_str}')

    except Exception as e:
        print(f'处理失败: {e}')


def batch_traffic_process(pcap_path, sni_list, output_path):
    """批量处理pcap文件并输出到CSV"""
    # 如果输出路径不存在，则创建
    os.makedirs(output_path, exist_ok=True)
    
    # 获取所有pcap文件
    pcap_files = [f for f in os.listdir(pcap_path) if f.endswith('.pcap')]
    pcap_dirname = os.path.basename(os.path.normpath(pcap_path))
    t_time = time.strftime('%Y_%m_%d_%H_%M')
    output_csv = os.path.join(output_path, f"{pcap_dirname}_{t_time}.csv")
    success_count = 0

    # 打开CSV文件，流式写入
    with open(output_csv, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['time', 'server', 'task', 'flow', 'response_sequence'])
        writer.writeheader()

        for pcap_file in pcap_files:
            pcap_full_path = os.path.join(pcap_path, pcap_file)
            print(f'处理文件: {pcap_file}')

            try:
                # 解析文件名: model_task_timestamp.pcap
                filename_parts = pcap_file.replace('.pcap', '').split('_')
                if len(filename_parts) >= 3:
                    server = filename_parts[0]
                    task = filename_parts[1]
                    # 提取时间戳部分（去掉前面的模型和任务）
                    time_str = '_'.join(filename_parts[2:])
                else:
                    print(f'  警告: 文件名格式不符合预期，跳过')
                    continue

                # 处理流量
                traffic = Traffic(pcap_full_path, sni_list)

                # 找到具有最长响应序列的流
                if traffic.response_sequences:
                    max_flow_key = max(traffic.response_sequences.keys(), 
                                      key=lambda k: len(traffic.response_sequences[k]))
                else:
                    max_flow_key = None

                # 为每个流写入一行
                for flow_key, sequence in traffic.response_sequences.items():
                    # 将响应包大小序列转换为用/分隔的字符串
                    response_sequence_str = '/'.join(map(str, sequence))
                    # 将flow_key转换为字符串格式: (src_ip,dst_ip,src_port,dst_port)
                    flow_str = f"{flow_key[0]}:{flow_key[2]}-{flow_key[1]}:{flow_key[3]}"
                    
                    # 只有最长响应序列的流的task为文件名中的task，其他的task为'none'
                    current_task = task if flow_key == max_flow_key else 'none'
                    
                    # 立即写入CSV
                    writer.writerow({'time': time_str, 'server': server, 'task': current_task, 'flow': flow_str, 'response_sequence': response_sequence_str})
                    f.flush()  # 立即刷新到磁盘

                success_count += 1
                total_packets = sum(len(seq) for seq in traffic.response_sequences.values())
                print(f'  时间: {time_str}, 服务器: {server}, 任务: {task}, 流数: {len(traffic.response_sequences)}, 响应包数: {total_packets}')

            except Exception as e:
                print(f'  处理失败: {e}')

    print(f'\n结果已保存到: {output_csv}')
    print(f'共处理 {success_count} 个文件')


def main():
    """主函数：命令行接口"""
    # SNI列表配置
    sni_list = ['chat.deepseek.com', 'www.kimi.com', 'www.doubao.com', 'yuanbao.tencent.com']

    # 创建命令行解析器
    parser = argparse.ArgumentParser(description='LLM流量处理工具')
    parser.add_argument('mode', choices=['single', 'batch'], help='处理模式: single(单个处理), batch(批量处理)')
    parser.add_argument('-p', '--pcap', type=str, help='pcap文件路径 (single模式需要)')
    parser.add_argument('--pcap_path', type=str, help='pcap文件目录路径 (batch模式需要)')
    parser.add_argument('--output_path', type=str, help='输出CSV文件路径 (batch模式需要)')

    args = parser.parse_args()

    # 模式1: 单个处理
    if args.mode == 'single':
        if not args.pcap:
            parser.error('single模式需要指定 --pcap')

        print(f'[单个处理模式]')
        process_single_pcap(args.pcap, sni_list)

    # 模式2: 批量处理
    elif args.mode == 'batch':
        if not args.pcap_path or not args.output_path:
            parser.error('batch模式需要指定 --pcap_path 和 --output_path')

        print(f'[批量处理模式]')
        batch_traffic_process(args.pcap_path, sni_list, args.output_path)


if __name__ == '__main__':
    main()
    """
    python src/identification/traffic_process.py single --pcap data/traffic/deepseek_write.pcap
    python src/identification/traffic_process.py batch --pcap_path data/traffic/train/ --output_path data/dataset/
    """