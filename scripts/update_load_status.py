
import duckdb

DB_PATH = "database/harvestiq.duckdb"

con = duckdb.connect(DB_PATH)

# Add a reason column for any records set aside later.
columns = [
    row[0]
    for row in con.execute("DESCRIBE raw_transactions").fetchall()
]

if "status_reason" not in columns:
    con.execute(
        "ALTER TABLE raw_transactions ADD COLUMN status_reason VARCHAR"
    )

# Mark currently unclassified records as loaded.
con.execute("""
    UPDATE raw_transactions
    SET status = 'loaded'
    WHERE status IS NULL OR TRIM(status) = ''
""")

# Verify status counts.
print("\nLOAD STATUS VERIFICATION")
print(con.execute("""
    SELECT status, COUNT(*) AS records
    FROM raw_transactions
    GROUP BY status
    ORDER BY status
""").fetchdf().to_string(index=False))

print("\nTOTAL ROWS:",
      con.execute("SELECT COUNT(*) FROM raw_transactions").fetchone()[0])

print("UNCLASSIFIED ROWS:",
      con.execute("""
          SELECT COUNT(*) FROM raw_transactions
          WHERE status IS NULL OR TRIM(status) = ''
      """).fetchone()[0])

con.close()
print("\nSTATUS UPDATE COMPLETED.")
