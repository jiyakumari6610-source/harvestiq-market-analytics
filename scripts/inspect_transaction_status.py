
import duckdb

DB_PATH = "database/harvestiq.duckdb"

con = duckdb.connect(DB_PATH, read_only=True)

try:
    print("\n--- TABLE SCHEMA ---")
    schema = con.execute(
        "DESCRIBE raw_transactions"
    ).fetchdf()
    print(schema.to_string(index=False))

    columns = schema["column_name"].tolist()

    if "status" in columns:
        print("\n--- STATUS COUNTS ---")
        counts = con.execute("""
            SELECT
                COALESCE(NULLIF(TRIM(status), ''), 'UNCLASSIFIED') AS status,
                COUNT(*) AS records
            FROM raw_transactions
            GROUP BY 1
            ORDER BY 1
        """).fetchdf()
        print(counts.to_string(index=False))
    else:
        print("\nSTATUS COLUMN DOES NOT EXIST YET.")

    total = con.execute(
        "SELECT COUNT(*) FROM raw_transactions"
    ).fetchone()[0]

    print(f"\nTOTAL RAW RECORDS: {total}")

finally:
    con.close()
