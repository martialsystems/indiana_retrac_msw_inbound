# Indiana MSW inbound last year vs mileage-plus-population

For municipal solid waste received at Indiana facilities, does last year’s same-origin, same-quarter inbound mix beat a mileage-plus-population split of this facility’s observed quarterly MSW total on held-out 2024?

Two answers, plus what the tons are. Last year wins the cell-by-cell assignment: last-year RMSE 3,151.5 vs bar 7,845.3 on 2,572 cells. Last year loses the facility-quarter totals (RMSE 8,844.8 vs 0.0). The bar is handed this year’s gate total. The top 10 facilities took 41.2% of 2024 MSW inbound. This object is MSW, not Restricted Waste Site Type I. Do not average the first two. Do not omit the third. Locked `e02bbec`. Parent [`indiana_retrac_last_year`](https://github.com/martialsystems/indiana_retrac_last_year) `5800fc3` stays pooled outbound (6,504.7 vs 16,633.0 on 4,370). Outbound MSW [`indiana_retrac_msw_only`](https://github.com/martialsystems/indiana_retrac_msw_only) `19ac5fa` stays outbound (3,151.5 vs 10,144.3 on 2,572). Gibson [`indiana_retrac_gibson_origin`](https://github.com/martialsystems/indiana_retrac_gibson_origin) `c89de5b` stays pooled Gibson-origin. Stay off `indiana_wx_pages`. Fixture skill does not rescue live.

On the 2,572 facility-origin-quarter cells where last year exists, last-year RMSE is 3,151.5 tons against mileage-plus-population 7,845.3. MAE is 853.9 against 2,913.4. Cell-level is the relationship question. Facility-quarter RMSE 8,844.8 against 0.0 is not a counter-finding: the bar is scaled to this year’s gate total. Origin population does not cancel. Confirmation 2025 last-year RMSE 2,145.4 against 7,747.4 does not reopen the page.

Science lock: public IDEM waste-received XLSX 2021 through 2025 (`e4a8ece1b09c…`), Municipal Solid Waste column only. Facility set F is 108 train-era MSW receivers, same construction as `19ac5fa`. Origin set I is 92 train-era MSW origins. 79 facilities sit on IndianaMap coordinates; 37 use the host-county centroid.

Holdout n=3,318 cells (2024 Q1 through Q4). Train: 2021 Q1 through 2023 Q4. Confirmation 2025 is out of train and out of I. 31,965 out-of-state source rows dropped. 12,064 Indiana-origin source rows had zero MSW.

![Figure 1. Holdout scatter](logs/in_live/scatter.png)

Figure 1. Holdout inbound MSW tons. Last year RMSE 3,151.5 vs mileage-plus-population 7,845.3. Tons of error, not a landfill siting.

![Figure 2. Two-answer RMSE](logs/in_live/rmse_bars.png)

Figure 2. Two answers. Do not average. Panel A: cell assignment RMSE, last year 3,151.5 vs mileage-plus-population 7,845.3. Panel B: facility-quarter total RMSE, last year 8,844.8 vs bar 0.0.

## Live skill (held-out quarters)

Locked from `logs/in_live/stage_c_report.json`. RMSE in tons.

| Universe | Last year RMSE | Bar RMSE | n |
|----------|---------------:|---------:|--:|
| Intersection cells (last year present) | 3,151.5 | 7,845.3 | 2,572 |
| All reported holdout MSW cells | | 7,005.5 | 3,318 |
| Facility-quarter totals | 8,844.8 | 0.0 | 390 |

### Largest inbound hosts (2024 MSW tons)

| ID | Facility | GIS type | 2024 MSW tons | Last year | Bar | n |
|----|----------|----------|--------------:|----------:|----:|--:|
| 49-01 | South Side Landfill | Municipal Solid Waste Landfill | 663,640 | 7,335 | 14,418 | 33 |
| 32-02 | Twin Bridges Landfill | Municipal Solid Waste Landfill | 559,420 | 9,161 | 12,784 | 44 |
| 12-03 | Walnut Creek Landfill | Municipal Solid Waste Landfill | 446,339 | 3,704 | 22,206 | 33 |
| 73-01 | Caldwell Landfill | Municipal Solid Waste Landfill | 421,370 | 1,955 | 10,942 | 72 |
| 02-02 | National Serv-All Landfill | Municipal Solid Waste Landfill | 418,351 | 1,685 | 17,717 | 36 |
| 71-02 | Prairie View Recycling and Disposal Facility | Municipal Solid Waste Landfill | 414,349 | 8,849 | 15,424 | 44 |
| 91-04 | Liberty Landfill | Municipal Solid Waste Landfill | 397,569 | 2,041 | 15,303 | 50 |
| 68-01 | Randolph Farms Landfill | Municipal Solid Waste Landfill | 387,566 | 1,331 | 11,952 | 52 |
| 56-05 | Newton County Landfill | Municipal Solid Waste Landfill | 378,703 | 3,877 | 32,153 | 20 |
| 49-13 | INDIANAPOLIS RESOURCE RECOVERY FACILITY | Solid Waste Incinerator > = 10 Tons/Day | 346,354 | 2,679 | 1,719 | 53 |

The top 10 took 41.2% of 2024 MSW inbound. They are MSW landfills and one incinerator, not Restricted Waste Site Type I. At 49-13 the bar beats last year (1,719 vs 2,679). That is a residual, not a fifth contestant.

Miles are great-circle, not a truck path. Some plants sit on host-county centroids. Out-of-state origins dropped.

## Stage 0

One synthetic plant, two train origins, planted last-year inbound persistence, plus a 2024-only origin the bar must not absorb. Fixture skill does not rescue live.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=src:. python3 scripts/run_fixture.py logs/stage0_fixture
.venv/bin/python -m pytest tests -q
PYTHONPATH=src:. python3 scripts/run_live.py logs/in_live data/raw
```

Empty IDEM XLSX, unmatched origin county, missing facility coordinates, missing CRS, or wrong XLSX SHA stops (`run_live.py` exit 2). Two figures max. Do not overwrite `logs/in_live`.

| File | Role |
|------|------|
| [METHODOLOGY.md](METHODOLOGY.md) | Locked contract |
| [AGENTS.md](AGENTS.md) | Agent rules |
| [CHECKLIST.md](CHECKLIST.md) | Operator list |
| `src/inbound/` | MSW inbound join, pop/miles bar, last year, host table, figures |
| `inboundforge/` | GraphForge pin |

Research index: https://gist.github.com/martialsystems/66b896b0a4a0b8cba2b478aef64312f3
