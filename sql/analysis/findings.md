# Findings: duckdb/dbt-duckdb
## Data quality and coverage
_Data coverage_: GitHub's run history is a rolling window; runs from late Dec 2025 to early Jan 2026 present in the 25 Nov fetch had aged out by 26 Nov. Staging keeps the newest copy of every run seen across all fetches (1,181 runs), so the dataset extends slightly beyond any single fetch.

## Observations
Nightly failures (to investigate): In the 26 Nov fetch (1,171 runs), nightly.yml failed 42 of 325 runs (~13%), compared with 76 of 462 (~16%) for main.yml (which also had 60 cancelled runs). Nightly runs are triggered on a schedule rather than by code changes, so their failures may come from outside the repo, such as changes in upstream dependencies. Next: check whether nightly failures cluster on particular dates, and read the logs for a few failed runs to find the cause.