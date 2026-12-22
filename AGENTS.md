# Agent notes: indiana_retrac_msw_inbound

Public GitHub. MITNC-1.0. Question: For municipal solid waste received at Indiana facilities, does last year’s same-origin, same-quarter inbound mix beat a mileage-plus-population split of this facility’s observed quarterly MSW total on held-out 2024?

Live lock `e02bbec`. Do not restamp `5800fc3`, `c89de5b`, or `19ac5fa`. Do not open this inside Gibson or inside `indiana_retrac_msw_only`. Do not clone Elkhart, Marion, or Lake. Do not score pooled types. `indiana_research_console` stays empty. Stay off Site / `indiana_wx_pages`.

Origin population does not cancel. Facility universe is train-era MSW receivers. Origin set I is train-era MSW origins. Confirmation 2025 is out of I. Empty XLSX, unmatched county, missing coordinates, missing CRS, or wrong XLSX SHA: `run_live.py` exit 2. Stage 0 before live. Two figures. Do not overwrite `logs/in_live` after the first clean live write.

Measured quantities at or above 1,000 take thousands separators. Identifiers do not.

Inbound-host is this git. Do not start a fifth contestant. A landfill vs transfer-station split of figure 2 is a residual table, not a new model.

Readable lock is this README. Index gist `66b896b0` lists Re-TRAC. Lane gist `1b6d686320adea674727af588e77bf80`.

`inboundforge/` is the GraphForge pin. It refuses: Stage 0 missing before live; two answers averaged; README missing the three-sentence lock; restamp of `5800fc3` or `19ac5fa`; overwrite of frozen `logs/in_live`; claim bans.

## Verify

`python3 ~/agent_laws_verify_before_done/vbd_gate.py check --app-root . --claim-done`
