# Bike Lakehouse 2026

A Databricks Unity Catalog lakehouse project that ingests bike and customer data from CRM and ERP CSV sources, cleans it through Silver tables, and publishes a validated Gold star schema for analytical reporting.

The implementation uses Databricks notebooks, Apache Spark, PySpark, SQL, and Delta tables under the `databricks_lakehouse_project` catalog.

## Architecture

```text
CRM / ERP CSV files
        |
        v
Unity Catalog Volume
        |
        v
Bronze: raw ingested data
        |
        v
Silver: standardized, typed, and validated data
        |
        v
Gold: customer and product dimensions + sales fact
        |
        v
Star-schema validation and analytical queries
```

## Data flow

| Layer | Purpose | Main outputs |
|---|---|---|
| Bronze | Ingest source CSV files into Unity Catalog without business transformations | `cust_info`, `prd_info`, `sales_details`, `cust_az12`, `loc_a101`, `px_cat_g1v2` |
| Silver | Trim strings, normalize codes and names, correct invalid values, convert dates, and run data-quality checks | `customer_information`, `customer_demographics`, `customer_location`, `product_information`, `product_category`, `sales_details` |
| Gold | Join and model the cleaned data as a star schema | `dim_customers`, `dim_products`, `fact_sales` |

## Bronze layer

The [`Bronze.ipynb`](Bike_Lakehouse_2026/Madellion_Aritecture_Development/Bronze_StageLayer/Bronze.ipynb) notebook reads CRM and ERP CSV files from a Databricks Volume and writes them to the `databricks_lakehouse_project.bronze` schema.

The reusable [`csv_Files Ingestion To Bronze.py`](Bike_Lakehouse_2026/Madellion_Aritecture_Development/Bronze_StageLayer/csv_Files%20Ingestion%20To%20Bronze.py) script discovers CSV files recursively under `/Volumes/databricks_lakehouse_project/bronze/source_systems/`, derives a normalized Unity Catalog table name from each file name, and overwrites one Bronze table per file.

## Silver layer

The Silver notebooks transform the source-specific CRM and ERP tables into consistent, analyst-friendly datasets:

- CRM customer information: trim strings, normalize gender and marital status, assign friendly column names, and replace placeholders.
- CRM product information: trim strings, retain current product records, expand product-line codes, and standardize column names.
- CRM sales details: trim strings, repair invalid sales values, and convert `YYYYMMDD` fields to dates.
- ERP customer demographics: standardize gender, remove customer-ID prefixes, and replace impossible future birthdates with `NULL`.
- ERP customer location: standardize country names and remove customer-ID prefixes.
- ERP product category: trim strings and assign friendly column names.

The Silver layer also includes:

- [`Silver_Quality_Transformations.ipynb`](Bike_Lakehouse_2026/Madellion_Aritecture_Development/Silver/Silver_Quality_Transformations.ipynb), which deduplicates `customer_information` and converts known placeholder text to `NULL`.
- [`Silver_quality_metrics_and_cleanup_report.ipynb`](Bike_Lakehouse_2026/Madellion_Aritecture_Development/Silver/Silver_quality_metrics_and_cleanup_report.ipynb), which provides reusable null-rate and distinct-count profiling for Silver tables.

## Gold layer

The Gold notebooks publish the analytical star schema:

- [`gold_customers_Information.ipynb`](Bike_Lakehouse_2026/Madellion_Aritecture_Development/Gold/gold_customers_Information.ipynb) builds `gold.dim_customers` from CRM customer details and ERP demographics/location data.
- [`gold_dim_products.ipynb`](Bike_Lakehouse_2026/Madellion_Aritecture_Development/Gold/gold_dim_products.ipynb) builds `gold.dim_products` from full Bronze product history and Silver product categories.
- [`gold_fact_sales.ipynb`](Bike_Lakehouse_2026/Madellion_Aritecture_Development/Gold/gold_fact_sales.ipynb) builds `gold.fact_sales` by resolving customer and product keys and preserving order-line measures.
- [`gold_star_schema_validation.ipynb`](Bike_Lakehouse_2026/Madellion_Aritecture_Development/Gold/gold_star_schema_validation.ipynb) checks row counts, duplicate dimension keys, orphan foreign keys, full fact coverage, and a sample sales-by-category query.

The documented validation targets are:

| Check | Expected |
|---|---:|
| `dim_customers` rows | 18,488 |
| `dim_products` rows | 295 |
| `fact_sales` rows | 60,398 |
| Duplicate customer keys | 0 |
| Duplicate product keys | 0 |
| Orphan customer foreign keys | 0 |
| Orphan product foreign keys | 0 |

## Repository layout

```text
Bike_Lakehouse_2026/
└── Madellion_Aritecture_Development/
    ├── Bronze_StageLayer/
    │   ├── Bronze.ipynb
    │   └── csv_Files Ingestion To Bronze.py
    ├── Silver/
    │   ├── Silver_crm_cust_info.ipynb
    │   ├── Silver_crm_prd_info.ipynb
    │   ├── Silver_crm_sales_details.ipynb
    │   ├── Silver_erp_cust_demographics_cleaning.ipynb
    │   ├── Silver_erp_loc_a101.ipynb
    │   ├── Silver_erp_px_cat_g1v2.ipynb
    │   ├── Silver_Quality_Transformations.ipynb
    │   └── Silver_quality_metrics_and_cleanup_report.ipynb
    └── Gold/
        ├── gold_customers_Information.ipynb
        ├── gold_dim_products.ipynb
        ├── gold_fact_sales.ipynb
        └── gold_star_schema_validation.ipynb
README.md
```

## Running the project

1. Create the `databricks_lakehouse_project` catalog and `bronze`, `silver`, and `gold` schemas.
2. Upload the CRM and ERP source CSV files to the Bronze source Volume.
3. Run the Bronze ingestion notebook or the reusable ingestion script.
4. Run the Silver notebooks in any order once all required Bronze tables exist.
5. Run the Silver quality transformation notebook after the base Silver tables are built.
6. Run the Gold dimension notebooks, then `gold_fact_sales`.
7. Run `gold_star_schema_validation` and confirm every check reports `OK`.

## Skills demonstrated

- Databricks Unity Catalog and managed tables
- Databricks Volumes and recursive CSV discovery
- Apache Spark and PySpark transformations
- Delta table overwrite and repair patterns
- CRM and ERP data integration
- Data trimming, normalization, deduplication, and date repair
- Data-quality profiling and star-schema validation
- Medallion architecture: Bronze, Silver, and Gold

## Data and credentials

Do not commit production data, personal information, workspace tokens, or credentials. Use public or synthetic sample data for portfolio examples.
