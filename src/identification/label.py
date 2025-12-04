import os
import csv
import argparse
import time
from traffic_process import Traffic


def single_label_pcap(pcap_file, sni_list):
    """处理单个pcap，返回该文件中所有流的标注结果"""
    print(f'处理文件: {pcap_file}')
    results = []

    # 解析文件名: server_task_timestamp.pcap
    basename = os.path.basename(pcap_file)
    filename = basename.replace('.pcap', '')
    parts = filename.split('_')
    if len(parts) >= 3:
        server = parts[0]
        task = parts[1]
        time_str = '_'.join(parts[2:])
    else:
        print(f'  文件名格式错误: {filename}')
        return results

    try:
        traffic = Traffic(pcap_file, sni_list)
        # 找到具有最长响应序列的流，用于设置 task，其余流 task 为 none
        if traffic.response_sequences:
            max_flow_key = max(
                traffic.response_sequences.keys(),
                key=lambda k: len(traffic.response_sequences[k]),
            )
        else:
            max_flow_key = None

        for flow_key, sequence in traffic.response_sequences.items():
            response_sequence_str = '/'.join(map(str, sequence))
            flow_str = f'{flow_key[0]}:{flow_key[2]}-{flow_key[1]}:{flow_key[3]}'
            current_task = task if flow_key == max_flow_key else 'none'
            print(f'  流: {flow_str}, 服务: {server}, 任务: {current_task}')
            results.append({
                'time': time_str,
                'flow': flow_str,
                'server': server,
                'task': current_task,
                'response_sequence': response_sequence_str,
            })
        if len(results) == 0:
            print('  未标注到符合条件的 LLM 对话流')
    except Exception as e:
        print(f'  处理失败: {e}')
    return results


def batch_label_pcap(pcap_path, sni_list, output_path):
    """批量处理pcap文件并输出到CSV"""
    os.makedirs(output_path, exist_ok=True)

    pcap_files = [f for f in os.listdir(pcap_path) if f.endswith('.pcap')]
    pcap_dirname = os.path.basename(os.path.normpath(pcap_path))
    t_time = time.strftime('%Y_%m_%d_%H_%M')
    output_csv = os.path.join(output_path, f"label_{pcap_dirname}_{t_time}.csv")

    with open(output_csv, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['time', 'flow', 'server', 'task', 'response_sequence'])
        writer.writeheader()
        total_flows = 0

        for pcap_file in pcap_files:
            full_path = os.path.join(pcap_path, pcap_file)
            results = single_label_pcap(full_path, sni_list)
            for item in results:
                writer.writerow(item)
                total_flows += 1

    print(f'\n标注完成，共写入 {total_flows} 条流到 {output_csv}')


def main():
    """命令行入口：支持单个/批量标注pcap"""
    sni_list = [
        'chat.deepseek.com',
        'www.kimi.com',
        'www.doubao.com',
        'yuanbao.tencent.com',
    ]

    parser = argparse.ArgumentParser(description='LLM流量标注工具')
    parser.add_argument('-m', '--mode', choices=['single', 'batch'], help='标注模式: single(单个pcap), batch(目录批量)')
    parser.add_argument('-p', '--pcap', type=str, help='pcap文件路径 (single模式需要)')
    parser.add_argument('--pcap_path', type=str, help='pcap文件目录路径 (batch模式需要)')
    parser.add_argument('--output_path', type=str, help='输出CSV目录路径 (batch模式需要)')

    args = parser.parse_args()

    if args.mode == 'single':
        if not args.pcap:
            parser.error('single模式需要指定 --pcap')
        print('[single 标注模式]')
        single_label_pcap(args.pcap, sni_list)

    elif args.mode == 'batch':
        if not args.pcap_path or not args.output_path:
            parser.error('batch模式需要指定 --pcap_path 和 --output_path')
        print('[batch 标注模式]')
        batch_label_pcap(args.pcap_path, sni_list, args.output_path)


if __name__ == '__main__':
    main()
    """
    python src/identification/label.py -m single -p data/traffic/train/chat.deepseek.com_write_2025_12_04_10_00.pcap
    python src/identification/label.py -m batch --pcap_path data/test/traffic/ki-de-do-yu/ --output_path data/test/ground_truth/
    """