"""
app.py
Flask web server for the 5G Network KPI Analyzer dashboard.
"""

import os
import json
from flask import Flask, render_template, jsonify
import pandas as pd
import sys

sys.path.insert(0, os.path.dirname(__file__))
from src.analyzer import run_analysis, load_data, detect_anomalies

BASE = os.path.dirname(__file__)
DATA_PATH = os.path.join(BASE, "data", "network_kpi.csv")
OUTPUT_DIR = os.path.join(BASE, "output")

app = Flask(__name__)


def ensure_data():
    if not os.path.exists(DATA_PATH):
        os.makedirs(os.path.join(BASE, "data"), exist_ok=True)
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "generate_data",
            os.path.join(BASE, "src", "generate_data.py")
        )
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/report")
def get_report():
    ensure_data()
    report, _ = run_analysis(DATA_PATH, OUTPUT_DIR)
    return jsonify(report)


@app.route("/api/timeseries")
def get_timeseries():
    ensure_data()
    df = load_data(DATA_PATH)
    df = detect_anomalies(df)
    df["timestamp"] = df["timestamp"].astype(str)
    ts = df[["timestamp", "site_id", "technology",
              "throughput_mbps", "latency_ms", "rsrp_dbm",
              "sinr_db", "call_drop_rate_pct", "is_anomaly"]].to_dict(orient="records")
    return jsonify(ts)


if __name__ == "__main__":
    ensure_data()
    app.run(debug=True, port=5000)
