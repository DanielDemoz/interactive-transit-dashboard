import json
from pathlib import Path

D = json.loads((Path(__file__).resolve().parents[1] / "docs" / "data.json").read_text())


def test_lines_add_up_to_all():
    v = D["views"]
    assert sum(v[k]["kpi"]["incidents"] for k in ("YU", "BD", "SHP")) == v["all"]["kpi"]["incidents"]


def test_monthly_counts_match_total():
    for v in D["views"].values():
        assert sum(v["monthly"]["n"]) == v["kpi"]["incidents"]


def test_no_simulated_values():
    assert D["source"].startswith("TTC Subway Delay Data")
    assert D["rows_total"] == D["views"]["all"]["kpi"]["incidents"] + D["rows_other_lines"]
