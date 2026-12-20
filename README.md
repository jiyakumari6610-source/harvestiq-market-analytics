
# HarvestIQ Phase 1: Data Foundation and Market Analytics

End-to-end grain market data pipeline, validation framework, and executive analytics dashboard built for **Bansal and Sons Commission Agents** (Khanna Mandi, Punjab).

## Project Overview
HarvestIQ standardizes monthly mandi transaction records, enforces data quality and privacy rules, reconciles agency sales against Government MSP and daily Khanna market prices, and delivers executive insights for commission and payment tracking.

## Key Business Rules
- **Price Benchmarking:** Common paddy and wheat sold to agencies are checked against seasonal Government MSP notifications; basmati transactions are benchmarked against daily Khanna market prices.
- **Commission Structure:** Standard 2.5% agency commission on agency sales.
- **Moisture Limits:** Agencies enforce a maximum moisture threshold of 17% for paddy and 12% for wheat.
- **Unit & Privacy Standards:** All quantities are standardized to **Quintals (Qtl)**, and farmer/party identities are masked using `PARTY_CODE` with zero PII in processed tables or logs.

## Tech Stack
- **Language:** Python 3.11+
- **Data Processing & Validation:** Polars, Pandera
- **Analytical Engine:** DuckDB
- **Dashboard:** Streamlit, Plotly

## Setup & How to Run
1. Clone the repository:
   git clone https://github.com/jiyakumari6610-source/harvestiq-market-analytics.git
   cd harvestiq-market-analytics

2. Create and activate a virtual environment:
   python -m venv .venv
   .venv\Scripts\activate

3. Install dependencies:
   python -m pip install -r requirements.txt

4. Run the Streamlit dashboard:
   streamlit run app.py

## Team & Ownership (Team No 1)
- **Data Loading & DuckDB Storage:** Srinivas Gudupu
- **Data Validation & Quality Rules:** Harshith S
- **Market & MSP Analytics:** Dharshan J V
- **Executive Dashboard & Repository Setup:** Jiya Kumari

