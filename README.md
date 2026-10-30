# TTC Delay Dashboard

Where, when and why do TTC subway delays happen?

**Live dashboard:** https://danieldemoz.github.io/interactive-transit-dashboard/
**Status:** built from real public data. Every number traces back to City of Toronto Open Data.

Part of a Toronto transit series: [ttc-predict](https://github.com/DanielDemoz/ttc-predict) | [TTC-Line1-Optimization](https://github.com/DanielDemoz/TTC-Line1-Optimization) | [toronto-transit-sentiment-nlp](https://github.com/DanielDemoz/toronto-transit-sentiment-nlp) | [interactive-transit-dashboard](https://github.com/DanielDemoz/interactive-transit-dashboard)

## What it shows

47,063 subway delay incidents on Lines 1, 2 and 4, from 2025-01-01 to 2026-09-30. Filter by line to see:

- incidents and delay minutes, and the share of incidents over 5 minutes,
- the monthly trend,
- the 10 causes with the most delay minutes, and totals by cause type,
- the busiest stations for incidents, and incidents by hour of day.

## Findings

- 12.7% of incidents lasted more than 5 minutes. 65% were logged with no delay at all.
- More incidents were logged per month in 2026 than in 2025, but a smaller share of them were long.
- "Disorderly Patron" caused the most delay minutes (12,396). Medical and track-level incidents are rarer but much more often long.
- Bloor-Yonge logged the most incidents of any station (3,199).

## Responsible AI, following the Reliable AI Adoption Framework

1. **Business problem:** give planners one honest view of where and why subway delays happen, using only published data.
2. **Data readiness:** 47,915 records from City of Toronto Open Data, Open Government Licence – Toronto. No personal information. 852 records tagged with combined lines are left out so each incident counts once.
3. **Governance and risk:** medical and security causes involve people. They are shown only as incident types, never as individual records.
4. **Technology and tools:** `scripts/build_data.py` aggregates the records into `docs/data.json`. The page draws every chart from that file.
5. **People and adoption:** plain labels and notes explain what each chart can and cannot show. Ridership and on-time performance are not in this data, so they are not shown.
6. **Outcomes and monitoring:** re-run the script when the City publishes new months, and check whether logging practice has changed before reading a trend.

## How to run

```bash
pip install pandas pytest
python scripts/build_data.py     # rebuilds docs/data.json
pytest -q
python -m http.server -d docs     # open http://localhost:8000
```

## Project history

The earlier version was a Dash app and a static page. The static page drew its charts from randomly generated numbers, and the app expected data files that were not in the repository. It was rebuilt in October 2026 on the real TTC delay records.

## Data

`data/ttc_delays_2025_2026.csv` is a cleaned extract of [TTC Subway Delay Data](https://open.toronto.ca/dataset/ttc-subway-delay-data/), City of Toronto Open Data, used under the Open Government Licence – Toronto.

## Tech stack

Python, pandas, Plotly.js, vanilla JavaScript, GitHub Pages.
