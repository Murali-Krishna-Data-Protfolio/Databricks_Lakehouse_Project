# csv_Files Ingestion To Bronze.py
#
# Dynamically ingests every CSV file under the source_systems volume into
# Unity Catalog bronze tables. One table per CSV file; the table name is
# derived from the file name (e.g. cust_info.csv -> bronze.cust_info).
# Discovery and every read/write run on Spark, so the same script scales
# from a handful of small files to thousands of files and large volumes.
#
# Note: Spark file discovery skips files/folders whose names start with "_" or ".".

import posixpath
import re
from collections import Counter

from pyspark.sql import functions as F

SOURCE_VOLUME = "/Volumes/databricks_lakehouse_project/bronze/source_systems/"
TARGET_CATALOG = "databricks_lakehouse_project"
TARGET_SCHEMA = "bronze"


def strip_scheme(path: str) -> str:
    """Normalize listing paths like 'dbfs:/Volumes/...' to '/Volumes/...'"""
    return re.sub(r"^[A-Za-z]+:", "", path)


def to_table_name(name: str) -> str:
    """Turn a file or folder name into a valid Unity Catalog table name."""
    clean = re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_").lower()
    if not clean:
        raise ValueError(f"Cannot derive a table name from {name!r}")
    return f"t_{clean}" if clean[0].isdigit() else clean


# 1. Discover every CSV file in the volume with a single distributed metadata
#    read (no folder-by-folder listing, so discovery stays fast at any tree size).
files = (
    spark.read.format("binaryFile")
    .option("recursiveFileLookup", "true")
    .load(SOURCE_VOLUME)
    .where(F.lower(F.col("path")).endswith(".csv"))
    .select("path")
)

rows = files.collect()
if not rows:
    raise ValueError(f"No CSV files found under {SOURCE_VOLUME}")

paths = sorted(strip_scheme(row.path) for row in rows)

# 2. Derive a target table for each file. The file name stem becomes the table
#    name; if the same file name ever appears in two different source folders,
#    the parent folder is prefixed to keep the tables distinct.
entries = [
    {
        "path": path,
        "parent": posixpath.basename(posixpath.dirname(path)),
        "stem": posixpath.splitext(posixpath.basename(path))[0],
    }
    for path in paths
]

stem_counts = Counter(e["stem"].lower() for e in entries)

plan = []
for e in entries:
    table = to_table_name(e["stem"])
    if stem_counts[e["stem"].lower()] > 1:
        table = to_table_name(f"{e['parent']}_{e['stem']}")
    plan.append((e["path"], table))

# 3. Ingest: one distributed Spark read + overwrite write per file.
#    Drop a new CSV into the volume and the next run picks it up automatically.
summary = []
for path, table in plan:
    full_name = f"{TARGET_CATALOG}.{TARGET_SCHEMA}.{table}"
    (
        spark.read.format("csv")
        .option("header", "true")
        .option("inferSchema", "true")
        .load(path)
        .write.mode("overwrite")
        .saveAsTable(full_name)
    )
    row_count = spark.table(full_name).count()
    summary.append((table, path, row_count))
    source_file = posixpath.basename(path)
    print(f"Loaded table '{table}' ({row_count} rows) from source file '{source_file}' ({path})")

# 4. Ingestion report: table name, the CSV source file it came from, and row count.
report_df = spark.createDataFrame(
    summary, schema="table STRING, source_file STRING, rows BIGINT"
)
report_df.orderBy("table").show(truncate=False)
