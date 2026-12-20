import csv
import hashlib
from pathlib import Path
import duckdb
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
LOG_PATH = BASE_DIR / "logs" / "load_log.csv"
DB_PATH = BASE_DIR / "harvestiq_raw.duckdb"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def count_data_rows(path: Path) -> int:
    ext = path.suffix.lower()
    if ext == ".csv":
        with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
            reader = csv.reader(f)
            header = next(reader, None)
            if header is None:
                return 0
            return sum(1 for row in reader if any(cell.strip() for cell in row))
    if ext in {".xlsx", ".xls"}:
        excel = pd.ExcelFile(path)
        total = 0
        for sheet in excel.sheet_names:
            df = excel.parse(sheet)
            total += len(df.dropna(how="all"))
        return total
    raise ValueError(f"Unsupported file type: {path.name}")


def main() -> None:
    files = sorted(
        [p for p in RAW_DIR.iterdir() if p.is_file() and p.suffix.lower() in {".csv", ".xlsx", ".xls"}]
    )
    if not files:
        print(f"No CSV/Excel files found in {RAW_DIR}")
        return

    con = duckdb.connect(str(DB_PATH))
    rows_out = []

    for idx, f in enumerate(files, start=1):
        before_hash = sha256_file(f)
        file_rows = count_data_rows(f)

        table_name = f"raw_month_{idx:02d}"
        if f.suffix.lower() == ".csv":
            con.execute(
                f"CREATE OR REPLACE TABLE {table_name} AS SELECT * FROM read_csv_auto(?, header=true, all_varchar=true)",
                [str(f)],
            )
        else:
            df = pd.read_excel(f, dtype=str)
            con.register("temp_df", df)
            con.execute(f"CREATE OR REPLACE TABLE {table_name} AS SELECT * FROM temp_df")
            con.unregister("temp_df")

        loaded_rows = con.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
        set_aside_rows = 0
        diff = file_rows - (loaded_rows + set_aside_rows)

        after_hash = sha256_file(f)
        checksum_match = before_hash == after_hash

        rows_out.append(
            {
                "file_name": f.name,
                "raw_table": table_name,
                "file_rows_excl_header": file_rows,
                "loaded_rows": loaded_rows,
                "set_aside_rows": set_aside_rows,
                "diff": diff,
                "sha256_before": before_hash,
                "sha256_after": after_hash,
                "checksum_match": checksum_match,
            }
        )

    con.close()

    log_df = pd.DataFrame(rows_out)
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    log_df.to_csv(LOG_PATH, index=False)
    print(f"Saved {LOG_PATH} with {len(log_df)} files.")
    print(log_df[["file_name", "file_rows_excl_header", "loaded_rows", "diff", "checksum_match"]])


if __name__ == "__main__":
    main()