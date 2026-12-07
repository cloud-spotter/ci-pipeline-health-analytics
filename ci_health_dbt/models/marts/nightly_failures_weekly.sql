-- Weekly runs and failures for the nightly workflow.
-- Built by dbt from stg_runs: see README, "Running it".

SELECT
    --date_trunc('week', created_at) rounds each date down to the Monday of its week, so grouping by it gives one row per week.
    -- A nightly workflow runs about 7 times a week, so failures is out of roughly 7.
    date_trunc('week', created_at)                   AS week,
    count(*)                                         AS runs,
    count(*) FILTER (WHERE conclusion = 'failure')   AS failures
FROM {{ ref('stg_runs') }}
WHERE workflow = '.github/workflows/nightly.yml'
  AND status = 'completed'
GROUP BY week
ORDER BY week