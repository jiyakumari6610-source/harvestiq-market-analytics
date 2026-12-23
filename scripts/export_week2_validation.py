
import duckdb
import os

DB_PATH = "database/harvestiq.duckdb"
OUTPUT_DIR = "logs"

os.makedirs(OUTPUT_DIR, exist_ok=True)

con = duckdb.connect(DB_PATH, read_only=True)

status = con.execute("""
    SELECT status, COUNT(*) AS records
    FROM raw_transactions
    GROUP BY status
    ORDER BY status
""").fetchdf()

source = con.execute("""
    SELECT SOURCE_FILE, status, COUNT(*) AS records
    FROM raw_transactions
    GROUP BY SOURCE_FILE, status
    ORDER BY SOURCE_FILE
""").fetchdf()

status.to_csv(
    f"{OUTPUT_DIR}/week2_status_summary.csv",
    index=False
)

source.to_csv(
    f"{OUTPUT_DIR}/week2_source_file_summary.csv",
    index=False
)

total = con.execute(
    "SELECT COUNT(*) FROM raw_transactions"
).fetchone()[0]

print("WEEK 2 VALIDATION EVIDENCE EXPORTED")
print("Total raw records:", total)
print("Status summary:", f"{OUTPUT_DIR}/week2_status_summary.csv")
print("Source summary:", f"{OUTPUT_DIR}/week2_source_file_summary.csv")

con.close()
