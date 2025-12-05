import csv
import argparse
import os
from typing import Tuple, Set


def _load_ground_truth(path: str) -> Set[Tuple[str, str]]:
    """
    读取 ground truth 标注文件，返回正样本集合：
    {(flow, server), ...}，其中 task != 'none' 视为正例。
    """
    positives = set()
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            task = row.get('task', '').strip()
            if task and task.lower() != 'none':
                flow = row['flow'].strip()
                server = row['server'].strip()
                positives.add((flow, server))
    return positives


def _load_predictions(path: str) -> Set[Tuple[str, str]]:
    """
    读取识别结果文件，返回预测集合：
    {(flow, server), ...}
    """
    preds = set()
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            flow = row['flow'].strip()
            server = row['server'].strip()
            preds.add((flow, server))
    return preds


def evaluate(gt_path: str, pred_path: str) -> Tuple[float, float, float]:
    """
    计算 Precision / Recall / F1：
    - 正例：ground truth 中 task != 'none' 的 (flow, server)
    - 预测：识别结果 CSV 中的 (flow, server)
    """
    gt_positives = _load_ground_truth(gt_path)
    preds = _load_predictions(pred_path)

    tp_set = preds & gt_positives
    fp_set = preds - gt_positives
    fn_set = gt_positives - preds

    tp = len(tp_set)
    fp = len(fp_set)
    fn = len(fn_set)

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (
        2 * precision * recall / (precision + recall)
        if (precision + recall) > 0
        else 0.0
    )

    print('=== 评估结果 ===')
    print(f'GT 正例数: {len(gt_positives)}')
    print(f'预测数:   {len(preds)}')
    print(f'Precision: {precision:.4f}')
    print(f'Recall:    {recall:.4f}')
    print(f'F1:        {f1:.4f}')

    return precision, recall, f1


def main():
    parser = argparse.ArgumentParser(description='LLM 流量识别评估工具')
    parser.add_argument('-g', '--gt_path', type=str, required=True, help='ground truth 标注 CSV 路径')
    parser.add_argument('-p', '--pred_path', type=str, required=True, help='识别结果 CSV 路径')

    args = parser.parse_args()

    if not os.path.exists(args.gt_path):
        raise FileNotFoundError(f'ground truth 文件不存在: {args.gt_path}')
    if not os.path.exists(args.pred_path):
        raise FileNotFoundError(f'预测结果文件不存在: {args.pred_path}')

    evaluate(args.gt_path, args.pred_path)


if __name__ == '__main__':
    main()
    """
    python src/identification/evaluate.py --gt_path data/test/ground_truth/label_ki-de-do-yu.csv --pred_path data/test/result/identity_ki-de-do-yu.csv
    """
