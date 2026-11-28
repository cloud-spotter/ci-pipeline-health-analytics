# Findings: duckdb/dbt-duckdb

**Data**: 1,181 GitHub Actions runs (late Dec 2025 – 26 Nov 2026), combined from three fetches.

## Data quality and coverage

_**Data coverage**_: GitHub's run history is a rolling window. Runs from late Dec 2025 to early Jan 2026 that were in the 25 Nov fetch had aged out by 26 Nov. Staging keeps the newest copy of every run seen across all fetches (1,181 runs), so the dataset reaches slightly further back than any single fetch. ❗️Note: The first and last weeks are partial.

_**Log retention**_: Logs for the Feb–Apr nightly failures had expired by Nov 2026, so root-cause analysis relied on run metadata, the workflow config and PR history rather than logs.

## Observations

![Failure rate by workflow](../docs/images/failure_rate_by_workflow.png)

_**Failure rates**_: `main.yml` (PR and push CI) failed 16.7% of 467 runs and `nightly.yml` 12.8% of 328 runs. CodeQL scanning was 1.4%, and Dependabot and release runs had no failures (release had only 3 runs, so that 0% means little).

_**Reruns**_: 17.8% of `main.yml` runs were re-run, a possible sign of flaky tests. No failed nightly run was ever re-run; failures were left for the next night's run.

![Nightly failures per week](../docs/images/nightly_failures_per_week.png)

_**Nightly failure cluster**_: `nightly.yml` runs every night (7 runs in every full week, none missed). Failures clustered from early Feb to early Apr 2026, peaking at 7/7 in the week of 23 Mar, then stopped completely from the week of 13 Apr. A sustained run of failures followed by a clean stop points to a persistent break that was fixed, not random flakiness.

_**Root cause (well supported)**_: `nightly.yml` tests against DuckDB's nightly builds. Tests that depend on extensions (httpfs, then DuckLake) failed when those extensions hadn't yet been published for the nightly build. The maintainers fixed this in two stages: [PR #714 (2 Apr)](https://github.com/duckdb/dbt-duckdb/pull/714) skipped httpfs-dependent tests, and [PR #718 (10 Apr)](https://github.com/duckdb/dbt-duckdb/pull/718) skipped DuckLake tests. Failures stopped from the week of 13 Apr. The logs had expired, so this is inferred from the PR descriptions, the workflow config and the failure timeline.
- Recommendation: skip tests that depend on unpublished extensions automatically, so nightly failures point to real DuckDB regressions rather than packaging timing.

_**Open question**_: a smaller cluster in early Aug 2026 (3/7 failures in two consecutive weeks) hasn't been investigated yet.