"""Aggregate TTC subway delay records into docs/data.json for the dashboard.

Run from the repo root:  python scripts/build_data.py
"""
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
LINES = {"YU": "Line 1", "BD": "Line 2", "SHP": "Line 4"}

raw = pd.read_csv(ROOT / "data" / "ttc_delays_2025_2026.csv", parse_dates=["date"])
desc = json.loads((ROOT / "data" / "code_descriptions.json").read_text())
d = raw[raw.line.isin(LINES)].copy()
dropped_other_lines = int(len(raw) - len(d))


def norm_station(s):
    s = str(s).upper().replace(".", "")
    s = re.split(r"\s*\(|\s+-\s+|\s+TO\s+|\s+PLAT", s)[0]
    s = s.replace(" STATION", "").strip()
    s = re.sub(r"\s+(BD|YUS|YU)$", "", s)
    s = {"VAUGHAN MC": "VMC", "VAUGHAN METRO CENTRE": "VMC", "SHEPPARD": "SHEPPARD-YONGE",
         "SHEPPARD YONGE": "SHEPPARD-YONGE", "YONGE": "BLOOR-YONGE", "BLOOR": "BLOOR-YONGE",
         "YONGE-BLOOR": "BLOOR-YONGE", "NORTH YORK CTR": "NORTH YORK CENTRE",
         "SCARBOROUGH CTR": "SCARBOROUGH CENTRE", "PIONEER VILLAGE STATIO": "PIONEER VILLAGE",
         "YORK UNIVERSITY STATIO": "YORK UNIVERSITY", "QUEEN": "TMU"}.get(s, s)
    if re.search(r"SUBWAY|^LINE|YARD|CARHOUSE|CAR HOUSE|DIVISION|CONTROL|WIDE|CLOSURE", s):
        s = "OTHER / BETWEEN STATIONS"
    return s


d["station"] = d.station.map(norm_station)
d["month"] = d.date.dt.strftime("%Y-%m")
d["long"] = d.mindelay > 5
d["group"] = d.code.str[0].map({"E": "Equipment", "M": "Customer and miscellaneous", "P": "Plant and infrastructure",
                                 "S": "Security", "T": "Operations"}).fillna("Other")


def summarize(x):
    months = sorted(x.month.unique())
    m = x.groupby("month").agg(n=("mindelay", "size"), long=("long", "mean"), minutes=("mindelay", "sum"))
    h = x.groupby("hour").agg(n=("mindelay", "size"), long=("long", "mean"))
    c = (x.groupby("code").agg(n=("mindelay", "size"), minutes=("mindelay", "sum"), long=("long", "mean"))
         .sort_values("minutes", ascending=False).head(10))
    s = (x[x.station != "OTHER / BETWEEN STATIONS"].groupby("station")
         .agg(n=("mindelay", "size"), minutes=("mindelay", "sum")).sort_values("n", ascending=False).head(10))
    g = x.groupby("group").agg(n=("mindelay", "size"), minutes=("mindelay", "sum")).sort_values("minutes", ascending=False)
    with_delay = x[x.mindelay > 0].mindelay
    return {
        "kpi": {
            "incidents": int(len(x)),
            "minutes": int(x.mindelay.sum()),
            "long_share": round(float(x.long.mean()), 4),
            "zero_share": round(float((x.mindelay == 0).mean()), 4),
            "median_when_delayed": float(with_delay.median()) if len(with_delay) else 0,
        },
        "months": months,
        "monthly": {k: [round(float(v), 4) for v in m.reindex(months)[k].fillna(0)] for k in ["n", "long", "minutes"]},
        "hourly": {"hour": [int(i) for i in h.index], "n": [int(v) for v in h.n], "long": [round(float(v), 4) for v in h.long]},
        "causes": [{"code": k, "label": desc.get(k, k), "n": int(r.n), "minutes": int(r.minutes), "long": round(float(r.long), 3)}
                   for k, r in c.iterrows()],
        "groups": [{"group": k, "n": int(r.n), "minutes": int(r.minutes)} for k, r in g.iterrows()],
        "stations": [{"station": k.title().replace("Vmc", "VMC").replace("Tmu", "TMU"), "n": int(r.n), "minutes": int(r.minutes)}
                     for k, r in s.iterrows()],
    }


out = {
    "source": "TTC Subway Delay Data, City of Toronto Open Data",
    "period": [d.date.min().strftime("%Y-%m-%d"), d.date.max().strftime("%Y-%m-%d")],
    "rows_total": int(len(raw)),
    "rows_other_lines": dropped_other_lines,
    "views": {"all": summarize(d), **{k: summarize(d[d.line == k]) for k in LINES}},
}
(ROOT / "docs").mkdir(exist_ok=True)
(ROOT / "docs" / "data.json").write_text(json.dumps(out, indent=1))
print(json.dumps({k: v["kpi"] for k, v in out["views"].items()}, indent=1), out["rows_other_lines"])
