# HarvestIQ Phase 1 Design Document
## Tech Stack

- Python 3.11+ for the data pipeline
- Polars for loading and cleaning transaction data
- Pandera for validation checks
- DuckDB for analytical SQL queries
- Streamlit for the dashboard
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

## Measures

- Sales Amount — Multiply the quantity sold by the selling price per unit. Use matching units.
- Agency Commission — Preserve `COMMISSION` as the amount recorded in the source file. For eligible government agency sales, calculate expected commission as 2.5% of the agency sales amount. Compare the recorded and expected amounts when both are available. Flag missing or mismatched values for review and retain the original value.
- Price Difference — Subtract the reference price from the actual selling price, using the same unit for both.
  - Common paddy and wheat sold to government agencies — Use the official seasonal MSP.
  - Basmati — Use the Khanna market price for the matching variety on the sale date.
- Earnings and Payment Delay — Confirm which expenses to include in earnings and which dates to use for payment delay.

## Checks

- Required fields — Flag missing or invalid sale dates, crop names, quantities, and selling prices.
- Duplicates and test records — Set them aside and record the reason for each row.
- Quantity units — Use quintals (Qtl) as the standard quantity unit. One quintal equals 100 kg. Convert records marked `Bags` only after the client confirms the weight per bag. Express rates in rupees per quintal for price comparisons.
- Agency moisture — Flag common paddy above 17% and wheat above 12%. Record missing moisture separately.
- Reference prices — Flag sales with no matching seasonal MSP or daily Khanna market price. Leave the price difference blank until a match is available.
- Row counts — Account for every source row as loaded, loaded with a recorded correction, or set aside with a reason.

### Observations from the December 2025 sample

- Quantity units — The file contains `Qtl` and `Bags`. Confirm the weight per bag before converting bag quantities to quintals.
- Repeated transaction numbers — Some `TXN_NO` values repeat. Review the matching rows before deciding whether they are duplicates.
- Missing values — Some rows have blank `PAY_DATE` or `MOISTURE` values. Record missing values and check when each field is required.

## Open Questions

- Bag weight — How many kilograms are in one bag? Does the weight vary by crop or variety?
- Earnings comparison — Should we compare commission income or net earnings after expenses? If we use net earnings, which expenses should we include?
- Payment delay — Which date starts the payment-delay calculation, and what does a blank `PAY_DATE` mean?
