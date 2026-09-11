# Methodology: MSW inbound last year vs mileage-plus-population

Question: For municipal solid waste received at Indiana facilities, does last year’s same-origin, same-quarter inbound mix beat a mileage-plus-population split of this facility’s observed quarterly MSW total on held-out 2024?

This file is the contract. If a later run disagrees with it, the run is wrong.

## Label

Rows: receiving facility × Indiana origin county × calendar quarter.

Lead tons: the Municipal Solid Waste column only. Out-of-state origins are dropped. Zero-MSW cells are omitted.

Parent `5800fc3` stays pooled outbound. Gibson `c89de5b` stays pooled Gibson-origin. Outbound MSW `19ac5fa` stays outbound. This tree does not restamp them.

## Stream

Public IDEM quarterly waste-received XLSX, SHA-256 `e4a8ece1b09c478498b9d55454b1700fbc2856ae2c30280d2e532777a94f2023`. Not a live Re-TRAC login.

Facility coordinates: IndianaMap name match, else host-county centroid from ID prefix `XX-YY`. CRS EPSG:4326. Missing CRS sidecar stops.

Origin population: 2020 Census `ESTIMATESBASE2020`, frozen.

## Contestant

Last year, same quarter: `last_jiq = MSW tons_{j,i,q-4}`. Same facility, same origin, four quarters earlier.

A holdout cell is scored against last year only when last year is also present.

## Bar

For each facility-quarter with observed MSW total `T_jq`, split across train-era Indiana origin counties I with weights

`w_ij = pop_i / (miles_ij + ε)` with `ε = 1` mile.

`hat_ijq = T_jq * w_ij / sum_{k in I} w_kj`.

`miles_ij`: great-circle miles from origin centroid to facility point or centroid.

Origin set I: Indiana counties that shipped MSW in train (2021 Q1 through 2023 Q4). Frozen. A 2024-only origin county gets bar mass 0.

Facility universe F: Indiana facilities that received Indiana-origin MSW in train. Same construction as outbound MSW lock `19ac5fa` (J = 108 there). Holdout cannot add a destination or an origin to the bar.

Origin population stays in the weights. It does not cancel. Marion should steal bar mass from small neighbors.

The bar is scaled to `T_jq`, so facility-quarter-total bar RMSE is 0 by construction.

## Split

| Block | Quarters | Role |
|-------|----------|------|
| Train | 2021 Q1 through 2023 Q4 | Origin set I and facility set F. Not a fit. |
| Holdout | 2024 Q1 through 2024 Q4 | Product. Last year is 2023. |
| Confirmation | 2025 Q1 through 2025 Q4 | Out of train and out of I. Reopen only if 2025 reverses the holdout cell sign. |

## How to keep score

Three results. Do not average the first two. Do not bury the third.

1. Cell assignment. Holdout RMSE on facility-origin-quarter cells where last year exists.
2. Facility-quarter totals. Last year can miss this year’s gate tons. The bar cannot.
3. What the tons are. Share of 2024 MSW inbound at the top 10 facilities. This object is MSW, not Restricted Waste Site Type I.

## Figures

1. Holdout scatter. Full scale plus zoom if one plant dominates. One file.
2. Two-answer RMSE bars. Panel A: cell assignment. Panel B: facility-quarter totals. Caption: two answers; do not average.

Two figures max.

## Residual

Great-circle miles, not a truck path. Some plants sit on host-county centroids. Out-of-state origins dropped.

## Fixture

One plant, two train origins, planted last-year inbound persistence, plus a 2024-only origin the bar must not absorb. Fixture skill does not rescue live.
