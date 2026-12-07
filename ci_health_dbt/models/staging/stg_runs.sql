-- dbt staging model: one row per GitHub Actions run (newest copy across all fetches).

-- This file was sql/staging/staging_runs.sql but has moved into the dbt project & the line below isn't needed (dbt creates the view/table itself):
-- CREATE OR REPLACE TABLE runs AS 
SELECT
    string_split(filename, '/')[-3]  AS repo,
    string_split(filename, '/')[-2]  AS fetched_at,
    r.id                            AS run_id,
    r.path                          AS workflow,
    r.event,
    r.head_branch                   AS branch,
    r.status,
    r.conclusion,
    r.run_attempt,
    r.html_url                      AS url,
    CAST(r.created_at AS TIMESTAMP) AS created_at,
    CAST(r.run_started_at AS TIMESTAMP) AS started_at,
    CAST(r.updated_at AS TIMESTAMP)     AS updated_at,
    -- date_diff('second', start, end) returns the difference between the two times as a whole number of seconds
    date_diff('second',
            CAST(r.run_started_at AS TIMESTAMP),
            CAST(r.updated_at AS TIMESTAMP))      AS duration_s
FROM (
    SELECT unnest(workflow_runs) AS r, filename
    FROM read_json_auto('../data/raw/*/*/page_*.json', filename = true)
)
-- PARTITION BY r.id: put all copies of the same run together. The same run appears once per fetch
-- ORDER BY filename DESC: within each group, sort newest first (works because the folder names start with the date & time)
-- row_number() ... = 1: number them 1, 2, 3... and keep only number 1 (the newest copy)
QUALIFY row_number() OVER (PARTITION BY r.id ORDER BY filename DESC) = 1 
-- removed trailing ; after 1 above when moving this to dbt (which wraps the whole query in its own SQL & ; would break it) 