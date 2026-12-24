# HarvestIQ Phase 1 Design Document

**Standard quantity unit: quintal (Qtl).** The approved December 2025 CSV contains `Qtl` and `Bags`. Keep `Qtl` quantities unchanged. Convert one wheat bag to 0.5 Qtl using the confirmed 50 kg weight. For other crops in the sample, use the separate 50 kg assumption in the Decision Log. Flag unsupported units for review. The inventories for the remaining files are outside the approved sample.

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

The client approved the design for the first data slice. Work on the remaining data stays paused until the client confirms in writing that the team can proceed.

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

- Seasonal minimum support prices (MSP) — Match each eligible sale to the applicable marketing season, crop and grade. Use the notifications below, issued by the Department of Agriculture & Farmers Welfare, Ministry of Agriculture and Farmers Welfare, Government of India. Record the source URL and download date. Flag uncertain season or grade matches for review before applying a rate.

| Crop | Marketing season | MSP (₹/quintal) | Notification and date |
| --- | --- | ---: | --- |
| Common paddy | Kharif 2025–26 | 2,369 | [No. 6-1/2025-MSP.ES](https://desagri.gov.in/wp-content/uploads/2025/06/MSP-Notification-KMS-2025-26-English.pdf), 2 June 2025 |
| Common paddy | Kharif 2026–27 | 2,441 | [F. No. 6-1/2025.MSP.ES.](https://desagri.gov.in/wp-content/uploads/2026/05/Kharif-2026-27-Hindi-Notification-website.pdf), 16 May 2026 |
| Wheat | Rabi 2026–27 | 2,585 | [F. No. 6-2/2025-MSP-ES](https://desagri.gov.in/wp-content/uploads/2025/10/English-Notification_Website.pdf), 8 October 2025 |

If a wheat record is confirmed to belong to Rabi 2025–26, the [official announcement](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2065310) lists ₹2,425 per quintal. The [procurement circular copy](https://www.scribd.com/document/852127088/ACTION-PLAN) cites Department OM No. 6-2/2024-MSP-ES dated 23 October 2024. Verify the original memorandum before adding that season to the production reference table.
- Daily Khanna market prices — Use the daily price and arrivals data from [Agmarknet](https://agmarknet.gov.in/) or the corresponding variety-wise dataset on [data.gov.in](https://www.data.gov.in/). Filter by market, date, commodity and variety. Record the source link, download date, coverage and missing dates. Preserve source extracts as received.

## Measures

- Sales Amount — Multiply the quantity sold by the selling price per unit. Use matching units.
- Agency Commission — Preserve `COMMISSION` as the amount recorded in the source file. For an eligible government agency sale in the commission “Yes” case, calculate expected commission as the sale amount × 0.025 (2.5%). Compare the recorded and expected amounts when both are available. Flag missing or mismatched values for review and retain the original value.
- Price Difference — Subtract the reference price from the actual selling price, using the same unit for both.
  - Common paddy and wheat sold to government agencies — Use the official seasonal MSP.
  - Basmati — Use the Khanna market price for the matching variety on the sale date.
- Earnings comparison — Compare commission earned by sales channel. Exclude expenses from this comparison as a working assumption. Label recorded and estimated commission separately. Preserve missing recorded commission as unknown. Estimate agency commission only for eligible sales.
- Payment delay — Count calendar days from the sale date to `PAY_DATE` when both dates are valid. A blank `PAY_DATE` means the payment date is unavailable in the file. Leave the day count blank if `PAY_DATE` is unavailable. Flag lifting-delay records as `lifting delay` and count from the sale date when a payment date exists. The source files do not contain the agency payment due date.

## Checks

- Required fields — Flag missing or invalid sale dates, crop names, quantities, and selling prices.
- Duplicates and test records — Retain one copy of each exact duplicate and set aside extra copies and confirmed test records with a reason. Keep rows with a repeated `TXN_NO` but differing fields and flag them for review.
- Sale classification — Map `Agency` to government agency and `Private sale` to private. Flag generic `Sale` rows as unclassified when the channel cannot be established. Keep them in the transaction table and outside channel-specific totals.
- Wheat varieties — Group HD-3086 and PBW-826 as Common wheat and retain the source variety.
- Quantity units — Use quintals (Qtl) as the standard quantity unit. One quintal equals 100 kg. For wheat, use the confirmed weight of 50 kg per bag (0.5 Qtl per bag) in the cleaned Transactions table and all downstream calculations. Apply the separate non-wheat bag assumption documented in the decision log only to other crops. Express rates in rupees per quintal for price comparisons.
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
- Non-wheat bag weights — Document the 50 kg assumption for crops other than wheat. Recalculate affected quantities if a crop-specific weight is confirmed.
- Missing payment or commission records — Keep missing values visible. Label any eligible agency commission estimate separately from recorded commission.

## Decision Log

The decisions below reflect the client replies dated 15 and 18 December 2026 and the December 2025 sample review. 

**Client approval — 18 December 2026, 2:48 PM IST.** Ankit Bansal approved the HarvestIQ design for the first data slice. Record any new assumption in this decision log and notify Ankit before changing an MSP figure or rule.

### Week 2 Validation Scope — 20 December 2026

Ankit confirmed that quantity conversion and farmer identifier checks are approved for the December 2025 sample only. The December checks are documented in [PR #3](https://github.com/jiyakumari6610-source/harvestiq-market-analytics/pull/3). Written approval is required before applying either check to the other 11 monthly files.

Whether either check needs a change for the remaining months is still unverified. The list of differences for those months is pending. After written approval, record each observed difference by month, including any new units or conversion rules and any changes in farmer code formats, missing fields or privacy handling. Record whether each difference requires a rule change.

### January Farmer Sheet — Approved 22 December 2026

**Approval:** Ankit Bansal accepted the daily farmer sheet for the January release on 22 December 2026 at 12:43 PM IST. This approval covers the farmer sheet and its release trade-off. The scope of approval for the remaining monthly files is recorded separately under Week 2 Validation Scope.

- **Ankit — daily farmer sheet.** Add one staff-generated printout per lot. The approved farmer-sheet change leaves the existing shop screen as it is. The same printout includes the farmer code, original lot quantity, measured moisture, applicable MSP, and the dated Khanna basmati price. Flag missing same-day prices and label any earlier quote with its date.
- **Moisture adjustment and rounding.** For an above-limit lot, the indicative quantity in Qtl equals original quantity × (100 − measured moisture %) ÷ (100 − applicable moisture limit %). Round the final result half up to two decimal places in Qtl. Keep the original quantity for lots at or below the limit. Apply the existing agency limits of 17% for paddy and 12% for wheat.
- **Worked example.** An agency wheat lot of 10.00 Qtl at 14% moisture against a 12% limit has an indicative quantity of 10.00 × 86 ÷ 88 = 9.77 Qtl after rounding.
- **Manual review.** Route above-limit lots and lots without a defined limit to manual review. For an above-limit lot, staff see the original quantity, measured moisture, applicable limit, and indicative quantity labelled “For review only”. The farmer printout shows the original quantity, review status, and final payable quantity marked “Pending staff review”. Where the applicable limit is unknown, the indicative quantity is unavailable.
- **Estimated effort and January trade-off.** Allow 3–4 person-days for the printable layout, source and rule checks, and validation. The 3–4 person-day estimate assumes approved input data. Defer the planned Streamlit dashboard charts to the next release, as approved. Keep the commission table, filters, and core validation in January scope.

### Summary Page — Ramesh’s Decision Pending, 22 December 2026

- **Dashboard.** Ankit confirmed at 12:51 PM IST that market comparisons stay on the dashboard. The planned dashboard charts are scheduled for the next release.
- **Options shared with Ramesh.** Option A shows commission only. Option B shows commission alongside the Khanna basmati price and applicable MSP. The notes explain how basmati sales compare with the Khanna quote on the sale date and how eligible common paddy or wheat agency sales compare with the official support price for the crop and season.
- **Decision owner and status.** Keep the existing summary page until Ramesh Bansal confirms his choice. Record his selected option and decision date once received.
- **January planning assumption.** The approval and 3–4 person-day estimate cover the daily farmer printout. Any additional January work for the summary page requires its own estimate and approval.

### Confirmed Rules Applied Across Tables and Calculations

- **Wheat bag weight.** Apply the confirmed 50 kg per bag (0.5 Qtl per bag) when building the cleaned Transactions table. Use the converted quantity in validation, quantity totals, sales calculations, and price and MSP comparisons that require standard units.
- **Common wheat grouping.** Map HD-3086 and PBW-826 to Common wheat in the Transactions table and retain the original variety. Use the common group for wheat MSP matching, wheat validation, and grouped reporting.
- **Agency commission.** For an eligible agency sale with commission marked “Yes”, calculate expected commission as the eligible sale amount × 2.5%. Use this same rule in the expected-commission measure, validation checks, and summaries. Preserve recorded `COMMISSION` separately.
- **Lifting delays.** Store the `lifting delay` flag with the transaction. Use the sale date as the start for the day count in calculations and reports. Compute `PAY_DATE − sale date` in calendar days when both dates are valid, and retain the flag with an unknown day count when the payment date is missing.

### Remaining Assumptions and Data-Handling Decisions
- **Other crop bag weights (working assumption).** Use 50 kg per bag for other crops as directed on 15 December, pending crop-specific weights.
- **Commission (comparison confirmed, expenses provisional).** Compare commission earned and assume no expense deductions in this measure. December agency and private sale rows have blank recorded commission. Preserve those blanks and report any agency amount calculated using the 2.5% rule separately as an estimate. Keep private commission unknown when the source amount is missing.
- **MSP season and grade.** Apply a rate only when the marketing season and applicable grade can be established. Flag unresolved matches and exclude them from the MSP difference measure until resolved. The Rabi 2025–26 wheat reference is conditional and is outside the active rate table pending verification of its original memorandum.
- **Public market price matching.** Match the exact market, sale date, commodity and variety. Flag missing or ambiguous matches and leave price differences unknown. Record source coverage and gaps.
- **Missing values.** Leave missing `PAY_DATE` and missing recorded commission as unknown. Keep the lifting flag independent of the day count and report estimated eligible agency commission separately.
- **Sale classification (sample-based decision).** The `G` party-code prefix appears in both explicit agency sales and private sales. The two rows labelled `Sale` therefore remain unclassified based on the available evidence. Recheck classification when reviewing the remaining files.
- **Duplicate handling (sample-based decision).** Two repeated-number pairs contain identical rows. Retain one row per pair. A third pair has differing fields, so retain both rows and flag the repeated number for review. Keep the reason and source row reference in the validation log.
