"""
generate_data.py
Generates synthetic 5G/LTE network KPI data for analysis and testing.
"""

import pandas as pd
import numpy as np
import os

np.random.seed(42)

N = 500
timestamps = pd.date_range(start="2024-01-01", periods=N, freq="h")

sites = ["SITE_HYD_001", "SITE_HYD_002", "SITE_BLR_001", "SITE_BLR_002", "SITE_MUM_001"]
technologies = ["4G", "5G"]

data = {
    "timestamp": np.random.choice(timestamps, N),
    "site_id": np.random.choice(sites, N),
    "technology": np.random.choice(technologies, N, p=[0.4, 0.6]),
    "rsrp_dbm": np.random.normal(-85, 15, N).round(2),          # Reference Signal Received Power
    "sinr_db": np.random.normal(12, 6, N).round(2),             # Signal to Interference + Noise Ratio
    "throughput_mbps": np.random.exponential(80, N).round(2),   # Downlink throughput
    "latency_ms": np.random.exponential(15, N).round(2),        # Network latency
    "prb_utilization_pct": np.random.uniform(10, 95, N).round(2), # Physical Resource Block utilization
    "handover_success_rate_pct": np.random.uniform(85, 100, N).round(2),
    "call_drop_rate_pct": np.random.uniform(0, 5, N).round(2),
}

df = pd.DataFrame(data)

# Inject anomalies
anomaly_idx = np.random.choice(N, 30, replace=False)
df.loc[anomaly_idx[:10], "throughput_mbps"] = np.random.uniform(0, 5, 10)
df.loc[anomaly_idx[10:20], "latency_ms"] = np.random.uniform(150, 300, 10)
df.loc[anomaly_idx[20:], "call_drop_rate_pct"] = np.random.uniform(10, 20, 10)

df = df.sort_values("timestamp").reset_index(drop=True)

out_path = os.path.join(os.path.dirname(__file__), "..", "data", "network_kpi.csv")
df.to_csv(out_path, index=False)
print(f"Dataset generated: {len(df)} records saved to {out_path}")

if __name__ == "__main__":
    pass
