# Databricks notebook source
# *****************************************************************************************
# Delta Lake Tables Demo (Databricks notebook exported as .py)
# - Each key Delta operation is placed in its own cell, separated by `# COMMAND ----------`
# - Uses one sample Delta table: delta_demo.customers_delta
# - Covers: CREATE, DESCRIBE, DESCRIBE DETAIL, SHOW TBLPROPERTIES, SHOW CREATE TABLE,
#           ALTER (ADD COLUMN, SET TBLPROPERTIES), INSERT, UPDATE, DELETE,
#           MERGE INTO, DESCRIBE HISTORY, Time Travel (VERSION/TIMESTAMP), RESTORE,
#           OPTIMIZE (with optional ZORDER), VACUUM, CLONE (shallow/deep), RENAME, DROP
# - SQL cells use `%sql` and inline `--` comments; Python cells use `#` comments.
# *****************************************************************************************

# COMMAND ----------

# MAGIC %md
# MAGIC hello

# COMMAND ----------

# MAGIC %%sql
# MAGIC --Switch current schema 
# MAGIC use catalog kuldbwr;
# MAGIC use schema default;
# MAGIC SELECT current_catalog(), current_schema()

# COMMAND ----------

# MAGIC %%sql
# MAGIC -- Remove the table if a prior run created it
# MAGIC DROP TABLE IF EXISTS customers_delta;

# COMMAND ----------

# MAGIC %%sql
# MAGIC -- Create a Delta table with initial columns and data using CTAS
# MAGIC CREATE TABLE customers_delta
# MAGIC USING DELTA AS
# MAGIC SELECT
# MAGIC   customer_id,
# MAGIC   name,
# MAGIC   segment,
# MAGIC   current_timestamp() AS created_at
# MAGIC FROM (
# MAGIC   SELECT * FROM VALUES
# MAGIC     (1,  'Alice', 'Standard'),
# MAGIC     (2,  'Bob',   'Premium'),
# MAGIC     (3,  'Carol', 'Standard'),
# MAGIC     (4,  'David', 'Premium'),
# MAGIC     (5,  'Emma',  'Standard'),
# MAGIC     (6,  'Frank', 'Premium'),
# MAGIC     (7,  'Grace', 'Standard'),
# MAGIC     (8,  'Henry', 'Premium'),
# MAGIC     (9,  'Irene', 'Standard'),
# MAGIC     (10, 'Jack',  'Premium')
# MAGIC ) AS v(customer_id, name, segment);

# COMMAND ----------

# MAGIC %%sql
# MAGIC -- Simple data peek
# MAGIC SELECT * FROM customers_delta ORDER BY customer_id;

# COMMAND ----------

# MAGIC %%sql
# MAGIC -- Column definitions and basic info
# MAGIC DESCRIBE TABLE customers_delta;

# COMMAND ----------

# MAGIC %%sql
# MAGIC -- Delta table metadata (storage path, size, file count, properties, etc.)
# MAGIC DESCRIBE DETAIL customers_delta;

# COMMAND ----------

# MAGIC %%sql
# MAGIC -- View table properties
# MAGIC SHOW TBLPROPERTIES customers_delta;

# COMMAND ----------

# MAGIC %%sql
# MAGIC -- DDL representing this table definition
# MAGIC SHOW CREATE TABLE customers_delta;

# COMMAND ----------

# MAGIC %%sql
# MAGIC -- Add a nullable email column
# MAGIC ALTER TABLE customers_delta
# MAGIC ADD COLUMNS (email STRING);

# COMMAND ----------

# MAGIC %%sql
# MAGIC -- Set some illustrative properties (appendOnly false allows updates/deletes/merges)
# MAGIC ALTER TABLE customers_delta
# MAGIC SET TBLPROPERTIES (
# MAGIC   'delta.appendOnly' = 'false',
# MAGIC   'demo.note' = 'Delta table for feature demo'
# MAGIC );

# COMMAND ----------

# MAGIC %%sql
# MAGIC -- Insert additional rows to create newer table versions
# MAGIC INSERT INTO customers_delta (customer_id, name, segment, created_at, email)
# MAGIC VALUES
# MAGIC   (11, 'Kim',  'Premium',  current_timestamp(), 'kim@example.com'),
# MAGIC   (12, 'Leo',  'Standard', current_timestamp(), 'leo@example.com');

# COMMAND ----------

# MAGIC %%sql
# MAGIC -- Promote certain customers to Premium
# MAGIC UPDATE customers_delta
# MAGIC SET segment = 'Premium'
# MAGIC WHERE customer_id IN (1, 3, 5);

# COMMAND ----------

# MAGIC %%sql
# MAGIC -- Remove a specific customer (for demo)
# MAGIC DELETE FROM customers_delta
# MAGIC WHERE customer_id = 10;

# COMMAND ----------

# MAGIC
# MAGIC %%sql
# MAGIC -- Transaction history (each write creates a new version)
# MAGIC DESCRIBE HISTORY customers_delta;

# COMMAND ----------

# MAGIC %%sql
# MAGIC -- Replace the version as needed after inspecting DESCRIBE HISTORY
# MAGIC SELECT * FROM customers_delta VERSION AS OF 2 ORDER BY customer_id;

# COMMAND ----------

# MAGIC %%sql
# MAGIC -- Use an actual timestamp value observed in DESCRIBE HISTORY, e.g. '2026-03-01T12:00:00Z'
# MAGIC SELECT * FROM customers_delta TIMESTAMP AS OF '2026-03-01T13:35:20.733+00:00' ORDER BY customer_id;

# COMMAND ----------

# MAGIC %%sql
# MAGIC -- Restore to a prior version; verify via a subsequent SELECT
# MAGIC RESTORE TABLE customers_delta TO VERSION AS OF 1;

# COMMAND ----------

# MAGIC %%sql
# MAGIC --Cell: OPTIMIZE (file compaction) with optional ZORDER
# MAGIC -- Purpose: Compact many small files into fewer larger ones; ZORDER improves locality for predicates
# MAGIC -- OPTIMIZE compacts files. ZORDER is optional but helps data skipping for the listed columns
# MAGIC OPTIMIZE customers_delta
# MAGIC ZORDER BY (segment);

# COMMAND ----------

# MAGIC %sql
# MAGIC --Cell: VACUUM (file cleanup)
# MAGIC --Purpose: Remove old, unreferenced data files beyond the retention period to free storage
# MAGIC
# MAGIC -- Default retention is often 7 days. Adjust RETAIN only if you understand Time Travel impact.
# MAGIC -- NOTE: Lowering retention may require disabling the safety check at session/workspace level.
# MAGIC VACUUM customers_delta RETAIN 168 HOURS;  -- 7 days

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Cell: (Idempotent) Drop shallow clone table if it exists
# MAGIC -- Purpose: Prepare for creating a fresh shallow clone
# MAGIC
# MAGIC -- Clean up any prior shallow clone
# MAGIC DROP TABLE IF EXISTS customers_delta_shallow_clone;

# COMMAND ----------

# MAGIC %sql
# MAGIC --Cell: CLONE - Shallow Clone
# MAGIC -- Purpose: Fast metadata-only clone referencing the same underlying data files
# MAGIC
# MAGIC -- Shallow clone shares data files at the time of cloning
# MAGIC CREATE TABLE customers_delta_shallow_clone
# MAGIC SHALLOW CLONE customers_delta;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Cell: (Idempotent) Drop deep clone table if it exists
# MAGIC -- Purpose: Prepare for creating a fresh deep clone
# MAGIC -- Clean up any prior deep clone
# MAGIC DROP TABLE IF EXISTS customers_delta_deep_clone;

# COMMAND ----------

# MAGIC %sql
# MAGIC --Cell: CLONE - Deep Clone
# MAGIC --Purpose: Full physical copy of data files at the clone point-in-time
# MAGIC
# MAGIC -- Deep clone copies the files for independent storage
# MAGIC CREATE TABLE customers_delta_deep_clone
# MAGIC DEEP CLONE customers_delta;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Cell: DESCRIBE DETAIL (shallow clone)
# MAGIC -- Purpose: Inspect metadata of the shallow clone
# MAGIC
# MAGIC -- Note the relation to the source table and storage path
# MAGIC DESCRIBE DETAIL customers_delta_shallow_clone;

# COMMAND ----------

# MAGIC %sql
# MAGIC --Cell: DESCRIBE DETAIL (deep clone)
# MAGIC --Purpose: Inspect metadata of the deep clone
# MAGIC -- Deep clone has its own set of copied data files
# MAGIC DESCRIBE DETAIL customers_delta_deep_clone;

# COMMAND ----------

# MAGIC %sql
# MAGIC --Cell: RENAME TABLE
# MAGIC --Purpose: Rename the original table (useful to demonstrate object renames)
# MAGIC
# MAGIC -- Rename the original table; downstream references should use the new name
# MAGIC ALTER TABLE customers_delta RENAME TO customers_delta_renamed;

# COMMAND ----------

# MAGIC %sql
# MAGIC --Cell: DROP TABLE (cleanup shallow clone)
# MAGIC --Purpose: Remove shallow clone created for the demo
# MAGIC
# MAGIC -- Drop shallow clone
# MAGIC DROP TABLE IF EXISTS customers_delta_shallow_clone;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Cell: DROP TABLE (cleanup deep clone)
# MAGIC --Purpose: Remove deep clone created for the demo
# MAGIC
# MAGIC -- Drop deep clone
# MAGIC DROP TABLE IF EXISTS customers_delta_deep_clone;

# COMMAND ----------

# MAGIC %sql
# MAGIC --Cell: DROP TABLE (cleanup original/renamed)
# MAGIC --Purpose: Remove the main demo table to leave the environment clean
# MAGIC
# MAGIC -- Drop the renamed original table to complete cleanup
# MAGIC DROP TABLE IF EXISTS customers_delta_renamed;

# COMMAND ----------


#Cell: (Optional) Programmatic metadata via DeltaTable API (Python)
# Purpose: Show how to inspect Delta metadata using the DeltaTable API
#Note: This cell is optional; comment out if not needed.
from delta.tables import DeltaTable
from pyspark.sql import functions as F

# Recreate the table quickly if it no longer exists (optional guard for this cell)
spark.sql("CREATE DATABASE IF NOT EXISTS delta_demo")
spark.sql("USE delta_demo")

table_name = "delta_demo.customers_delta"

# If the main table was dropped, recreate a tiny one so this cell can run (optional)
if not spark._jsparkSession.catalog().tableExists("delta_demo", "customers_delta"):
    spark.sql("CREATE TABLE customers_delta USING DELTA AS SELECT 1 AS customer_id, 'Temp' AS name, 'Standard' AS segment, current_timestamp() AS created_at, NULL AS email")

# Load DeltaTable handle and inspect
dt = DeltaTable.forName(spark, table_name)
print("
DeltaTable detail (Python API):")
print(spark.sql(f"DESCRIBE DETAIL {table_name}").limit(1).collect()[0].asDict())

print("
Transaction history (top 10 rows):")
spark.sql(f"DESCRIBE HISTORY {table_name}").orderBy(F.col("version").desc()).show(10, truncate=False)
