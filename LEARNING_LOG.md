# Learning log

Short notes on what I learned while building this project, in the order I learned it.

---

## 2026-12-06: Setting up the dbt project (`ci_health_dbt`)

**What dbt is:** a framework for the transform step of a data pipeline. I write plain
`SELECT` statements (one per file, called *models*), and dbt turns each into a table or
view in the database, works out the order from `{{ ref() }}` links, and runs data tests.
It doesn't fetch data; my Python does that. Together this is **ELT**: extract (Python
fetches from the GitHub API), load (raw JSON saved to `data/raw/`), transform (dbt).

**Setup:** `uv add dbt-duckdb`, then `uv run dbt init ci_health_dbt`.

**Key files:**
- `dbt_project.yml`: names the project, says where models, tests and macros live, and
  sets defaults per folder (staging and marts are both built as tables).
- `profiles.yml`: connection details, i.e. which DuckDB file (`../data/ci.duckdb`). I keep it
  in the project folder rather than `~/.dbt/`, using `export DBT_PROFILES_DIR=.`
- `models/`: the SQL models. `models/staging/` for cleaning, `models/marts/` for analysis.
- `.gitignore`: ignores `target/` (compiled SQL and run results, regenerated each run),
  `logs/`, `dbt_packages/`, `*.duckdb` and `.user.yml` (an anonymous usage-stats ID).

**Removed:** the example models and the `example:` config block from `dbt init`.

**Side lesson (git):** `uv init` copied my personal email into `pyproject.toml`, and my
commits used it too. Fixed by setting git to GitHub's noreply address and turning on
"Block command line pushes that expose my email". Gotcha: `git config user.email --global "..."`
(flag after the key) saved the text `--global` as my email. The flag goes first:
`git config --global user.email "..."`.

---

## 2026-12-07: Moving the SQL into dbt and adding data tests

**What changed:** copied `staging_runs.sql` to `models/staging/stg_runs.sql` and the three
analysis queries to `models/marts/`. Edits needed for dbt:
- removed `CREATE OR REPLACE TABLE runs AS` (dbt creates the table itself);
- removed trailing semicolons (dbt wraps my query in its own SQL);
- `FROM runs` became `FROM {{ ref('stg_runs') }}`, so dbt knows the build order;
- raw-data path became `../data/raw/...`, and I switched from `split_part(filename, '/', 3)`
  (counts from the start) to `string_split(filename, '/')[-3]` (counts from the end), so
  the extra folder doesn't break it.

**Staging vs marts:** staging gets raw data into a clean, standard shape, one row per run
(flatten, deduplicate, cast types, derive a few fields), with no metrics. Marts ("data marts")
are the final tables that answer questions. `stg_` is dbt's naming convention for staging
models, so the layer is visible in the database too.

**Data tests** (`models/staging/schema.yml`): `unique` and `not_null` on `run_id`;
`accepted_values` on `conclusion`; and `not_null` on `conclusion` where `status = 'completed'`.
These are dbt's built-in *generic tests*: each becomes a query looking for rows that break the
rule, and zero rows means pass. `dbt build` runs them straight after `stg_runs` and before the
marts, so a failing test stops bad data flowing downstream (a quality gate, like tests in CI).

**Gotchas:**
- `schema.yml` must be inside `models/`. Mine was in a stray `models/` at the repo root, so
  dbt said "Found 4 models" with no tests. `dbt ls --resource-type test` is a quick check.
- `accepted_values` ignores nulls, hence the separate `not_null` test for completed runs.
- A **view** re-runs its SQL every time it's queried, including the relative path to the raw
  files, so it broke when queried from a different folder. A **table** stores the results.
  Staging is now a table.
- Defining metrics: "failure rate" needs a denominator. Mine is all completed runs, including
  cancelled and skipped, which can understate failures. Check the values first:
  `SELECT conclusion, count(*) FROM stg_runs GROUP BY 1;`

**Other things the build output taught me:** `threads: 4` lets dbt build independent models at
the same time (the three marts ran in parallel after `stg_runs`). The *manifest*
(`target/manifest.json`) is dbt's map of the project; after the first full parse, dbt only
re-reads changed files ("partial parsing").

**Result:** all models and tests pass (4 models, 4 tests). All 1,181 runs are completed and have a
conclusion.