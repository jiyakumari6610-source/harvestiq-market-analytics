"""Build the quantity and party-code projection for one approved CSV."""

import argparse
import csv
import json
import re
import subprocess
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path


SOURCE_FIELDS = {"QTY", "UNIT", "PARTY_CODE", "PARTY_NAME", "MOBILE", "VILLAGE"}
CLEAN_FIELDS = ("source_row", "party_code", "quantity_qtl", "quantity_unit")
CODE_PATTERN = re.compile(r"[FGP][0-9]{1,12}")


def normalize_quantity(value, unit):
    quantity = Decimal(value.strip())
    if not quantity.is_finite() or quantity <= 0:
        raise ValueError("invalid_quantity")
    if unit == "qtl":
        return quantity
    if unit == "bags":
        return quantity / 2
    raise ValueError("unsupported_unit")


def clean_sample(source):
    clean, exceptions = [], []
    private_values = set()
    repo_private_values = set()
    units = Counter()

    with source.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not SOURCE_FIELDS.issubset(reader.fieldnames or []):
            raise ValueError("required_columns_missing")

        for row_number, row in enumerate(reader, start=1):
            for field in ("PARTY_NAME", "MOBILE", "VILLAGE"):
                value = (row.get(field) or "").strip().casefold()
                if len(value) >= 3:
                    private_values.add(value)
                    # These two literals already appear in public project documentation.
                    if (field, value) not in {("PARTY_NAME", "test"), ("VILLAGE", "khanna")}:
                        repo_private_values.add(value)

            unit = (row.get("UNIT") or "").strip().casefold()
            code = (row.get("PARTY_CODE") or "").strip().upper()
            if None in row or any(value is None for value in row.values()):
                reason = "malformed_row"
            elif not CODE_PATTERN.fullmatch(code):
                reason = "missing_or_invalid_party_code"
            else:
                try:
                    quantity = normalize_quantity(row["QTY"], unit)
                except InvalidOperation:
                    reason = "invalid_quantity"
                except ValueError as error:
                    reason = str(error)
                else:
                    clean.append((row_number, code, format(quantity, "f"), "Qtl"))
                    units[unit] += 1
                    continue
            exceptions.append((row_number, reason))
    return clean, exceptions, units, private_values, repo_private_values


def write_csv(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(fields)
        writer.writerows(rows)


def audit_privacy(paths, private_values):
    hits = 0
    patterns = [re.compile(r"(?<!\w)" + re.escape(value) + r"(?!\w)")
                for value in private_values]
    for path in paths:
        contents = path.read_text(encoding="utf-8", errors="replace").casefold()
        if any(pattern.search(contents) for pattern in patterns):
            hits += 1
    return hits


def repo_files():
    repo = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        ["git", "-C", str(repo), "ls-files", "--cached", "--exclude-standard", "-z"],
        capture_output=True,
        check=True,
    )
    return [repo / name for name in result.stdout.decode("utf-8").split("\0") if name]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="One approved monthly CSV")
    parser.add_argument("--audit-repo", action="store_true")
    args = parser.parse_args()

    repo = Path(__file__).resolve().parents[1]
    output = repo / "data" / "processed" / "quantity_privacy"
    if args.source.resolve().is_relative_to(output):
        parser.error("The source must be outside the output directory.")
    try:
        clean, exceptions, units, private_values, repo_private_values = clean_sample(args.source)
        output.mkdir(parents=True, exist_ok=True)
        clean_path = output / "quantities.csv"
        exceptions_path = output / "exceptions.csv"
        write_csv(clean_path, CLEAN_FIELDS, clean)
        write_csv(exceptions_path, ("source_row", "reason"), exceptions)
        tracked = repo_files() if args.audit_repo else []
        hits = audit_privacy([clean_path, exceptions_path], private_values)
        hits += audit_privacy(tracked, repo_private_values)
    except (OSError, ValueError, csv.Error, subprocess.SubprocessError):
        parser.exit(1, "Sample processing or privacy audit failed. Check local input and permissions.\n")

    print(json.dumps({
        "source_rows": len(clean) + len(exceptions),
        "loaded_unchanged_qtl": units["qtl"],
        "loaded_converted_bags": units["bags"],
        "set_aside": len(exceptions),
        "set_aside_by_reason": dict(Counter(reason for _, reason in exceptions)),
        "output_units": sorted({row[3] for row in clean}),
        "tracked_files_scanned": len(tracked),
        "files_with_private_value_matches": hits,
    }, indent=2))
    return 1 if hits else 0


if __name__ == "__main__":
    raise SystemExit(main())
