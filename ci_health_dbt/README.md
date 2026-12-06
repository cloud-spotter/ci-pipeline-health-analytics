# ci_health_dbt

The SQL transformation layer for this project, managed with dbt.
It turns the raw GitHub Actions JSON (fetched by `src/ci_health/github_api.py`)
into a cleaned staging table and analysis tables in DuckDB, and runs data
tests (unique, not null, accepted values) so the analytics data is
checked the same way the code is.

dbt models and data tests for the CI pipeline health analysis.

Run from this folder:  
    `export DBT_PROFILES_DIR=.`   
    `uv run dbt build`  


### Docs and resources:
- Learn more about dbt [in the docs](https://docs.getdbt.com/docs/introduction)
- Check out [Discourse](https://discourse.getdbt.com/) for commonly asked questions and answers
- Join the [chat](https://community.getdbt.com/) on Slack for live discussions and support
- Check out [the blog](https://blog.getdbt.com/) for the latest news on dbt's development and best practices
