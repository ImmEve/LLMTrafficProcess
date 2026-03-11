# LLM 流量处理工具

用于 LLM 流量采集、标注、识别和评估的工具集。

## 目录结构

```
src/
├── capture/
│   ├── capture_traffic.py   # 自动化采集流量，控制浏览器并调用 tshark 抓包
│   └── web_driver.py        # Selenium WebDriver 封装
└── identification/
    ├── traffic_process.py   # pcap 解析，提取 TCP 流特征
    ├── label.py             # 流量标注，输出 ground truth CSV
    ├── identity.py          # 流量识别，输出识别结果 CSV
    └── evaluate.py          # 评估识别结果，计算 Precision / Recall / F1
```
