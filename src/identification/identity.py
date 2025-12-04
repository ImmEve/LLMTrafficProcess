import os
import csv
import argparse
import time
from traffic_process import Traffic


def single_identity_pcap(pcap_file, sni2server):
    """识别单个 pcap 中的 LLM 对话流"""
    print(f'处理文件: {pcap_file}')
    sni_list = list(sni2server.keys())
    results = []

    try:
        traffic = Traffic(pcap_file, sni_list)
        for flow_key, seq in traffic.response_sequences.items():
            # 响应序列长度需大于 5
            if len(seq) > 5:
                flow_str = f'{flow_key[0]}:{flow_key[2]}-{flow_key[1]}:{flow_key[3]}'
                seq_str = '/'.join(map(str, seq))
                sni = traffic.flow2sni[flow_key]
                server = sni2server[sni]
                print(f'  流: {flow_str}, 服务: {server}')
                results.append({
                    'flow': flow_str,
                    'server': server,
                    'response_sequence': seq_str,
                })
        if len(results) == 0:
            print('  未识别到符合条件的 LLM 对话流')
    except Exception as e:
        print(f'  识别失败: {e}')
    return results


def batch_identity_pcap(pcap_path, output_path, sni2server):
    """批量识别目录下的 pcap，将识别结果写入 CSV"""
    os.makedirs(output_path, exist_ok=True)

    pcap_files = [f for f in os.listdir(pcap_path) if f.endswith('.pcap')]
    pcap_dirname = os.path.basename(os.path.normpath(pcap_path))
    t_time = time.strftime('%Y_%m_%d_%H_%M')
    output_csv = os.path.join(output_path, f"identity_{pcap_dirname}_{t_time}.csv")

    with open(output_csv, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['flow', 'server', 'response_sequence'])
        writer.writeheader()
        total_flows = 0

        for pcap_file in pcap_files:
            full_path = os.path.join(pcap_path, pcap_file)
            results = single_identity_pcap(full_path, sni2server)
            for item in results:
                writer.writerow(item)
                total_flows += 1

    print(f'\n识别完成，共写入 {total_flows} 条流到 {output_csv}')


def main():
    """命令行入口：LLM 流量识别"""
    sni2server = {
        'chat.deepseek.com': 'deepseek',
        'www.kimi.com': 'kimi',
        'www.doubao.com': 'doubao',
        'yuanbao.tencent.com': 'yuanbao',
    }

    parser = argparse.ArgumentParser(description='LLM 流量识别工具')
    parser.add_argument('-m', '--mode', choices=['single', 'batch'], help='识别模式: single(单个pcap), batch(目录批量)')
    parser.add_argument('-p', '--pcap', type=str, help='pcap文件路径 (single模式需要)')
    parser.add_argument('--pcap_path', type=str, help='pcap文件目录路径 (batch模式需要)')
    parser.add_argument('--output_path', type=str, help='批量模式下的输出CSV文件路径 (batch模式需要)')

    args = parser.parse_args()

    if args.mode == 'single':
        if not args.pcap:
            parser.error('single模式需要指定 --pcap')
        print('[single 识别模式]')
        single_identity_pcap(args.pcap, sni2server)
    elif args.mode == 'batch':
        if not args.pcap_path or not args.output_path:
            parser.error('batch模式需要指定 --pcap_path 和 --output_path')
        print('[batch 识别模式]')
        batch_identity_pcap(args.pcap_path, args.output_path, sni2server)


if __name__ == '__main__':
    main()
    """
    python src/identification/identity.py -m single -p data/traffic/train/chat.deepseek.com_write_2025_12_04_10_00.pcap
    python src/identification/identity.py -m batch --pcap_path data/test/traffic/ki-de-do-yu/ --output_path data/test/result/
    """
