# LLM 流量处理工具

本项目提供了一套用于 LLM（大语言模型）流量标注、识别和评估的工具集。

## 工具说明

### 1. label.py - 流量标注工具

用于对 pcap 流量文件进行标注，提取 LLM 对话流信息。

**使用方式：**

#### 单个文件标注模式
```bash
python src/identification/label.py -m single -p <pcap文件路径>
```

**示例：**
```bash
python src/identification/label.py -m single -p data/traffic/train/chat.deepseek.com_write_2025_12_04_10_00.pcap
```

#### 批量标注模式
```bash
python src/identification/label.py -m batch --pcap_path <pcap目录路径> --output_path <输出CSV目录路径>
```

**示例：**
```bash
python src/identification/label.py -m batch --pcap_path data/test/traffic/ki-de-do-yu/ --output_path data/test/ground_truth/
```

**参数说明：**
- `-m, --mode`: 标注模式，可选 `single`（单个pcap）或 `batch`（目录批量）
- `-p, --pcap`: pcap文件路径（single模式需要）
- `--pcap_path`: pcap文件目录路径（batch模式需要）
- `--output_path`: 输出CSV目录路径（batch模式需要）

**输出：**
- single 模式：在控制台输出标注结果
- batch 模式：生成 CSV 文件，文件名为 `label_<目录名>.csv`，包含字段：`time`, `flow`, `server`, `task`, `response_sequence`

---

### 2. identity.py - 流量识别工具

用于识别 pcap 流量文件中的 LLM 对话流。

**使用方式：**

#### 单个文件识别模式
```bash
python src/identification/identity.py -m single -p <pcap文件路径>
```

**示例：**
```bash
python src/identification/identity.py -m single -p data/traffic/train/chat.deepseek.com_write_2025_12_04_10_00.pcap
```

#### 批量识别模式
```bash
python src/identification/identity.py -m batch --pcap_path <pcap目录路径> --output_path <输出CSV目录路径>
```

**示例：**
```bash
python src/identification/identity.py -m batch --pcap_path data/test/traffic/ki-de-do-yu/ --output_path data/test/result/
```

**参数说明：**
- `-m, --mode`: 识别模式，可选 `single`（单个pcap）或 `batch`（目录批量）
- `-p, --pcap`: pcap文件路径（single模式需要）
- `--pcap_path`: pcap文件目录路径（batch模式需要）
- `--output_path`: 输出CSV目录路径（batch模式需要）

**输出：**
- single 模式：在控制台输出识别结果
- batch 模式：生成 CSV 文件，文件名为 `identity_<目录名>.csv`，包含字段：`flow`, `server`, `response_sequence`

---

### 3. evaluate.py - 评估工具

用于评估识别结果的准确率，计算 Precision、Recall 和 F1 分数。

**使用方式：**
```bash
python src/identification/evaluate.py -g <ground_truth_CSV路径> -p <预测结果CSV路径>
```

**示例：**
```bash
python src/identification/evaluate.py --gt_path data/test/ground_truth/label_ki-de-do-yu.csv --pred_path data/test/result/identity_ki-de-do-yu.csv
```

**参数说明：**
- `-g, --gt_path`: ground truth 标注 CSV 文件路径（必需）
- `-p, --pred_path`: 识别结果 CSV 文件路径（必需）

**输出：**
在控制台输出评估结果，包括：
- GT 正例数
- 预测数
- Precision（精确率）
- Recall（召回率）
- F1 分数

**评估逻辑：**
- 正例：ground truth 中 `task != 'none'` 的 `(flow, server)` 对
- 预测：识别结果 CSV 中的 `(flow, server)` 对

