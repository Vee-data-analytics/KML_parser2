# Charcoal & Agricultural Production Analytics Dashboard

An end-to-end Plotly Dash application for analysing sales, production, and land-use data sourced from Google Sheets or a local Excel workbook.

## Features

- Interactive KPI cards, time-series, stacked bar, and pie visualisations
- Rich filtering: date range, province, producer, product type, full-text search
- Configurable auto-refresh and manual refresh controls
- Caching layer (in-memory or Redis) for large datasets
- CSV export of filtered datasets
- Modular structure for components and callbacks

## Quick Start

### 1. Clone and install

```bash
git clone <repo-url>
cd dash-charcoal-analytics
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure environment

Copy the template and update values:

```bash
cp env.example .env
```

Key variables:

```
DATA_SOURCE=local  # or google_sheets
EXCEL_FILE_PATH="assets/data to transfer.xlsx"
GOOGLE_SHEET_ID=your_sheet_id
GOOGLE_CREDENTIALS_PATH=credentials/google_sheets_credentials.json
SHEET_NAMES=Matatiele old cohort,limpopo,nw mp,Nedbank
```

> **Tip:** A synthetic sample dataset is available in `tests/fixtures/sample_data.csv`. Convert or copy it to your Google Sheet or Excel workbook to explore the dashboard immediately.

### 3. Provide data

- **Local Excel:** Place the workbook as `assets/data to transfer.xlsx`. Each sheet should match the expected columns across the four cohorts.
- **Google Sheets:** Share the sheet with your service-account email (from the credentials JSON) and ensure the sheet contains the same column structure.

### 4. Run the app

```bash
python app.py
```

Visit `http://localhost:8050`.

## Data Validation Rules

- Rows missing a valid `Datestart` are excluded.
- Numerical columns are coerced to floats (invalid values become `0.0`).
- Text is trimmed and normalised (province names are title-cased).
- Derived metrics (e.g., `CharcoalPerKiln`, `CharcoalAvgPrice`) are calculated automatically.

## Project Structure

```
dash-charcoal-analytics/
├── app.py
├── assets/
├── callbacks/
├── components/
├── config/
├── data/
├── tests/
├── utils/
└── requirements.txt
```

See `project_structure.txt` for a detailed breakdown of each module.

## Testing

Basic tests are provided under `tests/`. Run them with:

```bash
pytest
```

## Deployment

- **Gunicorn:** `gunicorn app:server -b 0.0.0.0:8050 --workers 4`
- **Caching:** Set `CACHE_TYPE=RedisCache` and configure `REDIS_URL`.
- **Environment:** Toggle `DEBUG` to `False` for production deployments.

## Support

- Ensure Google Sheets API access for service accounts.
- Verify environment variables if data fails to load.
- For performance issues, enable Redis caching or narrow filter ranges.

