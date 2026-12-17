# HarvestIQ Phase 1 Design Document
## Tech Stack

- Python 3.11+ for the data pipeline
- Polars for loading and cleaning transaction data
- Pandera for validation checks
- DuckDB for analytical SQL queries
- Streamlit for the dashboard
## Architecture

1. Ingest the monthly transaction exports with Python and Polars. Parse dates and amounts, map categories, standardise quantities, and validate the records with Pandera.
2. Write validated data to Parquet. Build the transaction, reference and data-quality tables with documented DuckDB SQL.
3. Use the DuckDB tables to calculate business measures and power Streamlit filters, charts and tables.
4. Plan schema validation, SQL tests and business-rule tests. Use GitHub Actions to run the tests and Docker to reproduce the pipeline and dashboard on a test server.

Implementation beyond the first data sample is paused pending written client approval.

## Data Flow

- Input files — 12 monthly transaction files, official seasonal MSP notifications, and daily Khanna market prices.
- Cleaning steps — Standardise dates, crop names, and quantity units. Record corrections and set aside duplicate or test rows with a reason.
- Output tables — Cleaned sales transactions, seasonal MSP, daily Khanna market prices, and a list of data quality issues.

## Tables
- Transactions — Stores purchase and sale records. The December 2025 CSV includes transaction number (`TXN_NO`), date (`TXN_DATE`), type (`TYPE`), variety (`VARIETY`), quantity and unit (`QTY`, `UNIT`), rate and amount (`RATE`, `AMOUNT`), payment date (`PAY_DATE`), moisture (`MOISTURE`), and commission (`COMMISSION`). Use `PARTY_CODE` in reports and keep party names and mobile numbers out of outputs, logs, and the repository.
- MSP — Stores official seasonal support prices by crop and applicable grade.
- Khanna Market Prices — Stores daily market prices by date, commodity, and variety.
- Data Quality Issues — Records the source file, row number, issue found, and action taken.

The proposed columns are based on the December 2025 sample. We will check the remaining monthly files for differences.

## Public Data Sources

- Seasonal minimum support prices (MSP) — Use official Government of India MSP notifications for the applicable marketing season, crop and grade. Record the notification link, season and download date.
- Daily Khanna market prices — Use the daily price and arrivals data from [Agmarknet](https://agmarknet.gov.in/) or the corresponding variety-wise dataset on [data.gov.in](https://www.data.gov.in/). Filter by market, date, commodity and variety. Record the source link, download date, coverage and missing dates. Preserve source extracts as received.

## Measures

- Sales Amount — Multiply the quantity sold by the selling price per unit. Use matching units.
- Agency Commission — Preserve `COMMISSION` as the amount recorded in the source file. For eligible government agency sales, calculate expected commission as 2.5% of the agency sales amount. Compare the recorded and expected amounts when both are available. Flag missing or mismatched values for review and retain the original value.
- Price Difference — Subtract the reference price from the actual selling price, using the same unit for both.
  - Common paddy and wheat sold to government agencies — Use the official seasonal MSP.
  - Basmati — Use the Khanna market price for the matching variety on the sale date.
- Earnings comparison — Compare commission earned by sales channel. Exclude expenses from this comparison as a working assumption. Label recorded and estimated commission separately. Preserve missing recorded commission as unknown. Estimate agency commission only for eligible sales.
- Payment delay — Count calendar days from the sale date to `PAY_DATE` when both dates are valid. A blank `PAY_DATE` means the payment date is unavailable in the file. Leave the delay blank and flag `lifting delay` remarks separately.

## Checks

- Required fields — Flag missing or invalid sale dates, crop names, quantities, and selling prices.
- Duplicates and test records — Retain one copy of each exact duplicate and set aside extra copies and confirmed test records with a reason. Keep rows with a repeated `TXN_NO` but differing fields and flag them for review.
- Sale classification — Map `Agency` to government agency and `Private sale` to private. Flag generic `Sale` rows as unclassified when the channel cannot be established. Keep them in the transaction table and outside channel-specific totals.
- Quantity units — Use quintals (Qtl) as the standard quantity unit. One quintal equals 100 kg. Use 50 kg per bag for wheat and provisionally for other crops, as recorded in the decision log. Divide the number of bags by two to convert to quintals. Express rates in rupees per quintal for price comparisons.
- Agency moisture — Flag common paddy above 17% and wheat above 12%. Record missing moisture separately.
- Reference prices — Flag sales with no matching seasonal MSP or daily Khanna market price. Leave the price difference blank until a match is available.
- Row counts — Account for every source row as loaded, loaded with a recorded correction, or set aside with a reason.

## Row Accounting

- Identify each input row by source file and original row number. Assign one outcome: loaded unchanged, loaded with a correction, or set aside. Record the correction or reason in the validation log.
- Reconcile each monthly file and the overall totals. The source row count must equal the sum of those three outcomes. Flag any mismatch before publishing the affected totals.
- Reconcile reference joins as well. A matched reference must contribute at most one row per transaction. Report ambiguous or missing matches separately.

### Observations from the December 2025 sample

- Quantity units — The file contains `Qtl` and `Bags`. Apply the bag weights documented in the decision log.
- Repeated transaction numbers — Some `TXN_NO` values repeat. Review the matching rows before deciding whether they are duplicates.
- Missing values — Some rows have blank `PAY_DATE` or `MOISTURE` values. Record missing values and check when each field is required.

## Risks and Mitigations

- Missing or ambiguous reference prices — Flag the transaction and leave the price difference blank until the applicable reference is available. Report coverage alongside comparisons.
- Unclear sale type or conflicting transaction number — Retain the records for review and keep unclassified sales outside channel-specific totals. Retain one copy of an exact duplicate and log the extra rows.
- Provisional bag weight — Document the 50 kg assumption for crops other than wheat. Recalculate affected quantities if a crop-specific weight is confirmed.
- Missing payment or commission records — Keep missing values visible. Label any eligible agency commission estimate separately from recorded commission.

## Decision Log

Basis for the decisions below is the client reply dated 15 December 2026 and the December 2025 sample review. The design is pending client approval.

- **Bag weight (confirmed for wheat, provisional for other crops).** Wheat bags weigh 50 kg. Use 50 kg per bag for other crops as a client-directed assumption until crop-specific weights are available.
- **Commission (comparison confirmed, expenses provisional).** Compare commission earned and assume no expense deductions in this measure. December agency and private sale rows have blank recorded commission. Preserve those blanks and report any agency amount calculated using the 2.5% rule separately as an estimate. Keep private commission unknown when the source amount is missing.
- **Payment delays (client-directed working rule).** Start at the sale date and flag lifting delays separately. A blank payment date only establishes that the date is missing from the file.
- **Sale classification (sample-based decision).** The `G` party-code prefix appears in both explicit agency sales and private sales. The two rows labelled `Sale` therefore remain unclassified based on the available evidence. Recheck classification when reviewing the remaining files.
- **Duplicate handling (sample-based decision).** Two repeated-number pairs contain identical rows. Retain one row per pair. A third pair has differing fields, so retain both rows and flag the repeated number for review. Keep the reason and source row reference in the validation log.
