
import duckdb

DB_PATH = "database/harvestiq.duckdb"
SQL_PATH = "scripts/transaction_status_validation.sql"

with open(SQL_PATH, "r", encoding="utf-8") as file:
    query = file.read()

con = duckdb.connect(DB_PATH, read_only=True)

print("TRANSACTION STATUS VALIDATION")
print(con.execute(query).fetchdf().to_string(index=False))

con.close()
