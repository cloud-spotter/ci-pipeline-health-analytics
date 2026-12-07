# CI pipeline health analytics

I work with CI/CD platforms daily and wanted to look at pipelines as data, to derive insights from. This small personal project pulls GitHub Actions run history for a public repository, loads it into DuckDB and asks some simple questions about how healthy the pipelines are.

So far I've used it on [duckdb/dbt-duckdb](https://github.com/duckdb/dbt-duckdb), which has a busy CI setup and about 1,200 runs of history.

## What I found

![Failure rate by workflow](docs/images/failure_rate_by_workflow.png)

![Nightly failures per week](docs/images/nightly_failures_per_week.png)

- The main CI workflow fails about 17% of the time, and about 18% of its runs get re-run, which hints at some flaky tests.
- The nightly workflow had a two-month run of failures from February to April 2026, failing every single night one week in March. I traced it to tests that needed DuckDB extensions which hadn't yet been published for DuckDB's nightly builds. The maintainers fixed it in two PRs in early April, and the failures stopped straight away.
- The original logs had expired by the time I looked, so I worked the cause out from the timeline, the workflow config and the PR history.

More detail, including caveats, in [analysis/findings.md](analysis/findings.md). The charts are also on [Tableau Public](https://public.tableau.com/authoring/CIpipelinehealthdbt-duckdb/Nightlyfailuresperweek).

## How it works

1. **Fetch** (Python): calls the GitHub REST API for workflow runs, follows pagination, and saves every page unchanged as JSON under `data/raw/<repo>/<timestamp>/`. Each fetch checks it got the number of runs GitHub says exist and that there are no duplicate run IDs.
2. **Stage** (SQL, DuckDB): `sql/staging/staging_runs.sql` gets the raw API data into a clean, standard shape ready for analysis, with one row per workflow run. It reads every saved fetch with a glob pattern, flattens the nested run records into a `runs` table and keeps the newest copy of each run across all fetches, since the same run appears in every overlapping fetch and its status can change between them. It also converts timestamps and adds a few derived fields (repo, fetch time, duration). No metrics are calculated here (that happens in the analysis queries).
3. **Analyse** (SQL): small queries in `sql/analysis/` for failure rates, rerun rates and weekly nightly failures.
4. **Visualise** (Tableau Public): results exported to CSV and charted.

## Running it

You'll need [uv](https://docs.astral.sh/uv/), the [DuckDB CLI](https://duckdb.org/) and a GitHub personal access token (read-only access to public repositories is enough).

```bash
export GITHUB_CI_HEALTH_TOKEN=github_pat_...
uv run python src/ci_health/github_api.py      # fetch runs into data/raw/

duckdb data/ci.duckdb
.read sql/staging/staging_runs.sql              # build the runs table
.read sql/analysis/failure_rate_by_workflow.sql
```

## Things I've learnt so far

- GitHub only keeps run history for a limited time and it deletes the logs even sooner. By the time I looked into the February–April failures, the runs were still listed but their logs had gone. Saving raw snapshots means I keep runs GitHub has since dropped, but the logs for older failures had already gone.
- A run's `name` is often a PR title, so grouping by it gives hundreds of rows. Grouping by the workflow file path gives the real workflows.
- Comparing counts across weeks only works when each week has the same number of runs; otherwise, use rates.

## Next steps

- A proper command-line entry point (`ci-health fetch --repo ...`)
- Fetch job and step data, to see which step fails, not just which run
- Try it on a larger repo, such as llama.cpp, and compare
- Look into the smaller cluster of nightly failures in August 2026