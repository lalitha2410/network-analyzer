"""
analyzer.py
Core analysis module for 5G/LTE network KPI data.
Includes anomaly detection, KPI scoring, and report generation.
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import json
import os


THRESHOLDS = {
    "rsrp_dbm": {"good": -80, "acceptable": -100},
    "sinr_db": {"good": 15, "acceptable": 5},
    "throughput_mbps": {"good": 50, "acceptable": 10},
    "latency_ms": {"good": 20, "acceptable": 50},
    "prb_utilization_pct": {"warning": 80},
    "handover_success_rate_pct": {"good": 95},
    "call_drop_rate_pct": {"warning": 3},
}


def load_data(filepath):
    df = pd.read_csv(filepath, parse_dates=["timestamp"])
    return df


def compute_kpi_summary(df):
    numeric_cols = [
        "rsrp_dbm", "sinr_db", "throughput_mbps",
        "latency_ms", "prb_utilization_pct",
        "handover_success_rate_pct", "call_drop_rate_pct"
    ]
    summary = df[numeric_cols].agg(["mean", "median", "std", "min", "max"]).round(2)
    return summary


def detect_anomalies(df, contamination=0.06):
    features = ["rsrp_dbm", "sinr_db", "throughput_mbps", "latency_ms",
                 "prb_utilization_pct", "handover_success_rate_pct", "call_drop_rate_pct"]

    X = df[features].copy()
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    clf = IsolationForest(contamination=contamination, random_state=42, n_estimators=100)
    clf.fit(X_scaled)
    df = df.copy()
    df["anomaly_score"] = clf.decision_function(X_scaled)
    df["is_anomaly"] = clf.predict(X_scaled) == -1
    return df


def score_site(site_df):
    score = 100
    avg = site_df.mean(numeric_only=True)

    if avg.get("throughput_mbps", 100) < THRESHOLDS["throughput_mbps"]["acceptable"]:
        score -= 25
    elif avg.get("throughput_mbps", 100) < THRESHOLDS["throughput_mbps"]["good"]:
        score -= 10

    if avg.get("latency_ms", 0) > THRESHOLDS["latency_ms"]["acceptable"]:
        score -= 20
    elif avg.get("latency_ms", 0) > THRESHOLDS["latency_ms"]["good"]:
        score -= 8

    if avg.get("call_drop_rate_pct", 0) > THRESHOLDS["call_drop_rate_pct"]["warning"]:
        score -= 15

    if avg.get("prb_utilization_pct", 0) > THRESHOLDS["prb_utilization_pct"]["warning"]:
        score -= 10

    if avg.get("handover_success_rate_pct", 100) < THRESHOLDS["handover_success_rate_pct"]["good"]:
        score -= 10

    return max(0, min(100, round(score, 1)))


def grade(score):
    if score >= 85:
        return "Excellent"
    elif score >= 70:
        return "Good"
    elif score >= 50:
        return "Needs Attention"
    else:
        return "Critical"


def per_site_analysis(df):
    results = {}
    for site in df["site_id"].unique():
        site_df = df[df["site_id"] == site]
        anomalies = int(site_df["is_anomaly"].sum())
        sc = score_site(site_df)
        results[site] = {
            "total_records": len(site_df),
            "anomaly_count": anomalies,
            "anomaly_rate_pct": round(anomalies / len(site_df) * 100, 1),
            "performance_score": sc,
            "grade": grade(sc),
            "avg_throughput_mbps": round(site_df["throughput_mbps"].mean(), 2),
            "avg_latency_ms": round(site_df["latency_ms"].mean(), 2),
            "avg_rsrp_dbm": round(site_df["rsrp_dbm"].mean(), 2),
            "avg_sinr_db": round(site_df["sinr_db"].mean(), 2),
            "avg_call_drop_rate_pct": round(site_df["call_drop_rate_pct"].mean(), 2),
            "avg_handover_success_pct": round(site_df["handover_success_rate_pct"].mean(), 2),
        }
    return results


def technology_breakdown(df):
    result = {}
    for tech in df["technology"].unique():
        tech_df = df[df["technology"] == tech]
        result[tech] = {
            "count": len(tech_df),
            "avg_throughput_mbps": round(tech_df["throughput_mbps"].mean(), 2),
            "avg_latency_ms": round(tech_df["latency_ms"].mean(), 2),
            "avg_sinr_db": round(tech_df["sinr_db"].mean(), 2),
            "anomaly_rate_pct": round(tech_df["is_anomaly"].mean() * 100, 1),
        }
    return result


def run_analysis(data_path, output_dir):
    df = load_data(data_path)
    df = detect_anomalies(df)

    summary = compute_kpi_summary(df)
    sites = per_site_analysis(df)
    tech = technology_breakdown(df)

    total_anomalies = int(df["is_anomaly"].sum())
    overall_score = round(np.mean([v["performance_score"] for v in sites.values()]), 1)

    report = {
        "meta": {
            "total_records": len(df),
            "total_sites": df["site_id"].nunique(),
            "date_range": {
                "start": str(df["timestamp"].min()),
                "end": str(df["timestamp"].max()),
            },
            "total_anomalies_detected": total_anomalies,
            "anomaly_rate_pct": round(total_anomalies / len(df) * 100, 1),
            "overall_network_score": overall_score,
            "overall_grade": grade(overall_score),
        },
        "kpi_summary": summary.to_dict(),
        "site_analysis": sites,
        "technology_breakdown": tech,
        "anomalies": df[df["is_anomaly"] == True][
            ["timestamp", "site_id", "technology",
             "throughput_mbps", "latency_ms", "call_drop_rate_pct", "anomaly_score"]
        ].sort_values("anomaly_score").head(20).to_dict(orient="records"),
    }

    os.makedirs(output_dir, exist_ok=True)
    report_path = os.path.join(output_dir, "analysis_report.json")
    with open(report_path, "w") as f:
        json.dump(report, f, indent=2, default=str)

    anomaly_path = os.path.join(output_dir, "anomalies.csv")
    df[df["is_anomaly"] == True].to_csv(anomaly_path, index=False)

    print(f"Analysis complete. {total_anomalies} anomalies detected across {len(sites)} sites.")
    print(f"Overall network score: {overall_score} ({grade(overall_score)})")
    print(f"Report saved to: {report_path}")

    return report, df


if __name__ == "__main__":
    base = os.path.dirname(os.path.dirname(__file__))
    run_analysis(
        os.path.join(base, "data", "network_kpi.csv"),
        os.path.join(base, "output")
    )
