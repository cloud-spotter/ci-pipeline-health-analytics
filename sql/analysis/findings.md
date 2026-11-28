# Findings: duckdb/dbt-duckdb
## Data quality and coverage
_Data coverage_: GitHub's run history is a rolling window; runs from late Dec 2025 to early Jan 2026 present in the 25 Nov fetch had aged out by 26 Nov. Staging keeps the newest copy of every run seen across all fetches (1,181 runs), so the dataset extends slightly beyond any single fetch.

_Log retention_: Logs for the Feb–Apr nightly failures had expired by Nov 2026, so root-cause analysis has to rely on run metadata, workflow config, PR history and job/step data rather than logs.

## Observations
_**Nightly failures (to investigate)**_: In the 26 Nov fetch (1,171 runs), `nightly.yml` failed 42 of 325 runs (~13%), compared with 76 of 462 (~16%) for main.yml (which also had 60 cancelled runs). Nightly runs are triggered on a schedule rather than by code changes, so their failures may come from outside the repo, such as changes in upstream dependencies. 
- Next: check whether nightly failures cluster on particular dates, and read the logs for a few failed runs to find the cause.

  
_**Root cause (well supported)**_: `nightly.yml` tests against DuckDB nightly builds. Tests depending on extensions (httpfs, then DuckLake) failed when those extensions weren't yet published for the nightly build. Maintainers fixed this in two stages: PR [#714 (2 Apr)](https://github.com/duckdb/dbt-duckdb/pull/714) skipped httpfs-dependent tests; PR [#718 (10 Apr)](https://github.com/duckdb/dbt-duckdb/pull/718) skipped DuckLake tests. Failures stopped from the week of 13 Apr. Logs had expired, so the cause is inferred from PR descriptions, the workflow config and the failure timeline. 
- Recommendation: skip tests that depend on unpublished extensions automatically, so nightly failures point to real DuckDB regressions rather than packaging timing.