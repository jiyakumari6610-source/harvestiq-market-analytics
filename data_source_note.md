# Data Source Note

## 1. Primary Data Source
- Primary public market source: Agmarknet (https://agmarknet.gov.in/)
- Additional public data source: data.gov.in (https://www.data.gov.in/)
- Exact Agmarknet download URL: Pending verification
- Agmarknet download date: Pending verification

## 2. Official MSP Notifications
- Common paddy (Kharif 2025-26, Rs 2,369/Qtl): https://desagri.gov.in/wp-content/uploads/2025/06/MSP-Notification-KMS-2025-26-English.pdf
- Common paddy (Kharif 2026-27, Rs 2,441/Qtl): https://desagri.gov.in/wp-content/uploads/2026/05/Kharif-2026-27-Hindi-Notification-website.pdf
- Wheat (Rabi 2026-27, Rs 2,585/Qtl): https://desagri.gov.in/wp-content/uploads/2025/10/English-Notification_Website.pdf
- Wheat (Rabi 2025-26, Rs 2,425/Qtl - conditional): https://www.pib.gov.in/PressReleasePage.aspx?PRID=2065310
- MSP notification dates: 2 June 2025, 16 May 2026, 8 October 2025

## 3. Markets and Commodities
- Market: Khanna APMC, Punjab
- District: Ludhiana
- Commodity in Week 3 dataset: Paddy (Basmati) (Code: 414), Variety 1121, Grade Range-1
- Other planned commodities: Common paddy and Wheat
- Exact 12-month coverage: Pending verification

## 4. Week 3 Dataset Information
- File: `agmarknet_paddy_basmati_ludhiana.csv`
- Repository path: `data/raw/agmarknet_paddy_basmati_ludhiana.csv`
- Records: 16 data rows
- Columns: 11
- Format: CSV
- Date range covered: 02/12/2025 to 08/01/2026 (Dec 2025–Jan 2026 only; remaining months pending)

## 5. Data Quality and Validation
- Missing values: 0
- Duplicate records: 0
- Invalid dates: 0
- Invalid prices: 0
- Date validation: PASS
- Price validation: PASS
- Overall validation status: PASS

## 6. Missing Days (within 02/12/2025 – 08/01/2026)
- Dec 2025 missing: 04, 05, 06, 10, 12, 13, 14, 20, 21, 23, 24, 27, 28, 29, 30, 31
- Jan 2026 missing (01–08 Jan): 01, 02, 03, 04, 05, 06
- Note: Full 12-month missing-day check is pending until the remaining months are added.

## 7. SHA-256 Checksum
- Raw Agmarknet file (`data/raw/agmarknet_paddy_basmati_ludhiana.csv`): `E5AD1C6DB4BCBB740DFCEB34D897692B90C879A1179B40C2D7566C68F4217781F`
- Before-cleaning checksum: Pending verification
- After-cleaning checksum: Pending verification
- No manual edits to public raw data.

## 8. Pending Evidence
- Exact original Agmarknet download URL
- Actual download date
- Full 12-month coverage and remaining commodities (Common paddy, Wheat)
- Full 12-month missing-day verification
- Cleaned dataset and its before/after SHA-256 checksum verification

## 9. Purpose
The dataset supports agricultural market price analysis and monitoring for HarvestIQ.
