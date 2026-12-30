# Week 2 quantity and privacy checks

## Run on the approved December sample

Run these commands from the repository root. Keep the original CSV in an ignored local directory.

```powershell
python src/normalize_quantity_privacy.py data/raw/BANSAL_book_2025_12.csv --audit-repo
python -m unittest discover -s tests -v
```

The command writes a quantity and party-code projection and an exception list under `data/processed/quantity_privacy/`. Both are ignored by Git. The projection can be joined back to the December loader output by original source row. Duplicate and test-row disposition remains with the team's validation checks.

The projection retains validated source party codes so the same code remains consistent across rows. A missing or invalid code sends the row to the exception list for review. The output schema excludes names, phone numbers, villages and free-text remarks. Exception records contain only the source row number and a reason code. Neither file contains the raw input.

## Approved sample results

| Check | Result |
| --- | --- |
| Input rows | 44 |
| Rows already in quintals | 31 |
| Bag quantities converted to quintals | 12 |
| Rows set aside for a missing party code | 1 |
| Output quantity units | Qtl only |
| Privacy search | 0 matching files in generated outputs and tracked repository text at the time of testing |
| Automated test | Passed |

The privacy search compares output and repository text against names, phone numbers and villages from the approved sample. The repository scan treats `Khanna` as a public market locality and `test` as a documented test marker. Both values remain in the strict scan of generated outputs. The scan covers the current working tree, including tracked logs.

The client approved the first data slice. The remaining monthly files require written clearance before this validation is extended to them.
