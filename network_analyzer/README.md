# 5G Network KPI Analyzer

A Python-based network performance monitoring and anomaly detection tool for 5G/LTE networks. Built to simulate real-world Network Design and Optimisation (NDO) workflows used in telecom operations.

## Overview

This tool ingests network KPI data from cell sites, runs anomaly detection using Isolation Forest, computes per-site performance scores, and presents results through a web dashboard.

## Features

- Synthetic 5G/LTE KPI dataset generation (RSRP, SINR, throughput, latency, PRB utilisation, call drop rate, handover success rate)
- Anomaly detection using Isolation Forest (scikit-learn)
- Per-site performance scoring and grading system
- 4G vs 5G technology comparison
- JSON report and CSV export
- Web dashboard built with Flask and Chart.js

## KPIs Monitored

| KPI | Description |
|-----|-------------|
| RSRP (dBm) | Reference Signal Received Power |
| SINR (dB) | Signal to Interference and Noise Ratio |
| Throughput (Mbps) | Downlink data throughput |
| Latency (ms) | Round-trip network latency |
| PRB Utilisation (%) | Physical Resource Block usage |
| Handover Success Rate (%) | Successful handover percentage |
| Call Drop Rate (%) | Percentage of dropped calls |

## Setup

```bash
pip install -r requirements.txt
python src/generate_data.py
python app.py
```

Open `http://localhost:5000` in your browser.

## Project Structure

```
network_analyzer/
├── app.py                  # Flask web server
├── requirements.txt
├── src/
│   ├── generate_data.py    # Synthetic dataset generator
│   └── analyzer.py         # Core analysis and anomaly detection
├── templates/
│   └── index.html          # Dashboard UI
├── static/
│   ├── css/style.css
│   └── js/main.js
├── data/
│   └── network_kpi.csv     # Generated after running generate_data.py
└── output/
    ├── analysis_report.json
    └── anomalies.csv
```

## Technical Details

- Anomaly detection: Isolation Forest with 6% contamination rate
- Performance scoring: rule-based KPI threshold evaluation (0-100 scale)
- Grading: Excellent (85+), Good (70+), Needs Attention (50+), Critical (<50)
