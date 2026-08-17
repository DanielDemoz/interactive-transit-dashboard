# Interactive Transit Analytics Dashboard

Interactive Dash/Plotly dashboard for exploring TTC performance metrics, ridership patterns, and delay analytics.

> **Topic:** `toronto-transit` — Toronto Transit Commission (TTC) analytics series.

Part of a Toronto transit analytics series: [ttc-predict](https://github.com/DanielDemoz/ttc-predict) | [TTC-Line1-Optimization](https://github.com/DanielDemoz/TTC-Line1-Optimization) | [toronto-transit-sentiment-nlp](https://github.com/DanielDemoz/toronto-transit-sentiment-nlp) | [interactive-transit-dashboard](https://github.com/DanielDemoz/interactive-transit-dashboard)

## Problem

Stakeholders need a single view of transit KPIs—on-time performance, delays, ridership trends, and route comparisons—without switching between static reports.

## Approach

Built a modular Dash application with separate layouts for performance, ridership, route comparison, and monitoring views. Used reusable KPI cards, filter components, and callback-driven charts backed by sample TTC delay and ridership CSVs plus route GeoJSON.

## Results

- Multi-tab dashboard covering performance, ridership, route comparison, predictive insights, and simulated real-time monitoring
- KPI modules for OTP, average delay, service reliability, capacity utilization, and farebox recovery
- Static GitHub Pages demo for non-technical presentation; full interactive app via `app.py`

## Tech stack

Python, Dash, Plotly Express, Dash Bootstrap Components, pandas, NumPy, Flask (via Dash)

## How to run

```bash
git clone https://github.com/DanielDemoz/interactive-transit-dashboard.git
cd interactive-transit-dashboard
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:8050/

## Screenshot / demo

**Static demo:** https://danieldemoz.github.io/interactive-transit-dashboard/

Screenshots in `screenshots/`: `performance_dashboard.png`, `ridership_dashboard.png`, `realtime_monitor.png`.
