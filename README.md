# Databricks Lakehouse Project

An analytics engineering portfolio project building a layered data platform in Databricks. The current implementation covers CSV ingestion into Bronze Delta tables; the Silver, Gold, and reporting layers are planned work.

## Current implementation

The Bronze notebook at [`Bike_Lakehouse_2026/Bronze Layer/Bronze.ipynb`](Bike_Lakehouse_2026/Bronze%20Layer/Bronze.ipynb):

- Reads customer, product, and sales detail CSV files with Apache Spark.
- Writes the data to Databricks tables in the `databricks_lakehouse_project.bronze` schema.
- Includes SQL queries to inspect the resulting Bronze tables.

The notebook uses Databricks Volumes for its source paths. Replace those paths with locations in your workspace before running it. The table writes use overwrite mode.

## Architecture direction

```text
CSV source files
      |
      v
Bronze: landed source data
      |
      v
Silver: validated and standardized data (planned)
      |
      v
Gold: analytics-ready models (planned)
      |
      v
BI and reporting (planned)
```

Only the Bronze ingestion work is currently represented in the repository. Silver and Gold models, automated quality tests, orchestration, and BI outputs have not yet been added.

## Skills demonstrated

- Databricks notebooks and Apache Spark
- PySpark CSV ingestion
- Delta table writes
- Databricks SQL for table inspection
- Layered lakehouse design

## Repository layout

```text
Bike_Lakehouse_2026/
└── Bronze Layer/
    └── Bronze.ipynb
README.md
```

## Next steps

1. Parameterize the source locations and document workspace setup.
2. Add schema and data quality checks for the Bronze tables.
3. Build Silver transformations and document their business rules.
4. Add Gold dimensional models for analytics use cases.
5. Include reproducible validation and execution evidence.

## Data and credentials

Do not commit production data, personal information, workspace tokens, or credentials. Use synthetic or public sample data when sharing examples.
