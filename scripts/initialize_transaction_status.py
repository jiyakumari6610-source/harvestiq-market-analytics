
from pathlib import Path
import duckdb

# HarvestIQ project directory
ROOT_DIR = Path(__file__).resolve().parent.parent

DB_PATH = ROOT_DIR / "database" / "harvestiq.duckdb"

def add_status_column():

    print("\nHARVESTIQ - STATUS COLUMN SETUP")

    if not DB_PATH.exists():
        print(f"Database not found: {DB_PATH}")
        return

    con = duckdb.connect(str(DB_PATH))

    try:
        # Check whether status column already exists
        columns = con.execute(
            "DESCRIBE raw_transactions"
        ).fetchdf()

        if "status" not in columns["column_name"].tolist():

            con.execute("""
                ALTER TABLE raw_transactions
                ADD COLUMN status VARCHAR DEFAULT ''
            """)

            print("Status column added successfully!")

        else:
            print("Status column already exists.")

        # Verify total and unclassified records
        result = con.execute("""
            SELECT
                COUNT(*) AS total_rows,
                COUNT(*) FILTER (
                    WHERE status IS NULL OR TRIM(status) = ''
                ) AS unclassified_rows
            FROM raw_transactions
        """).fetchdf()

        print("\nSTATUS VERIFICATION")
        print(result.to_string(index=False))

    finally:
        con.close()

if __name__ == "__main__":
    add_status_column()
