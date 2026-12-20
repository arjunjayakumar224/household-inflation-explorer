# Understanding Inflation Through Household Spending Patterns

EPPS 4317 Final Project - Arjun Jayakumar & Claudia Puebla

## Purpose
The official CPI measures inflation for an average household, but individual households spend differently. This program uses BLS prices for seven spending categories with each income group's spending shares to estimate the inflation rate each group actually faces, the scope being U.S. regions and a local case (Dallas-Fort Worth). Users can also enter their own monthly budget to get a personal rate.

Household inflation = sum of (spending share x category inflation)

Each group is compared to "All households" calculated the same way.

## Users
Students, analysts, and policymakers comparing inflation across income groups and regions, and individuals who want to estimate their own inflation rate.

## Environment
- **Programs needed:** Python 3.14 (Miniforge), JupyterLab, macOS
- **Packages:** pandas, requests, beautifulsoup4, openpyxl, matplotlib, plotly, PyQt6, PyQt6-WebEngine

Install:
    pip install pandas requests beautifulsoup4 openpyxl matplotlib plotly PyQt6 PyQt6-WebEngine

Run (from the project folder):
    python app.py

The app uses the saved data in the data folder, so no API keys are needed. The notebooks folder shows how the data was downloaded and processed.

## API Keys
To re-download the data, get free keys from [BLS](https://data.bls.gov/registrationEngine/) and [FRED](https://fred.stlouisfed.org/docs/api/api_key.html) and paste them into notebook 01 where it says YOUR_BLS_KEY and YOUR_FRED_KEY.

## Data Notes
- Data through September 2026. October 2025 is missing (government shutdown).
- BLS stopped publishing DFW utilities after Dec 2024; the South's rate is used from 2025.

## References
- [BLS Consumer Price Index API](https://www.bls.gov/developers/)
- [BLS Consumer Expenditure Surveys (2025, by income group)](https://www.bls.gov/cex/tables/calendar-year/mean-item-share-average-standard-error.htm)
- [FRED API (CPIAUCSL, MICH)](https://fred.stlouisfed.org/docs/api/fred/)
- Documentation: pandas, requests, Beautiful Soup, matplotlib, plotly, PyQt6

## Credits
Team project for EPPS 4317 with Claudia Puebla. I built the data pipeline and inflation analysis, and co-built the PyQt app.
