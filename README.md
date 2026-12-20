# Nassau Candy: Shipping Route Efficiency

Factory-to-customer shipping route efficiency analysis and Streamlit dashboard for Nassau Candy Distributor (`10,194` shipment rows across the US and Canada; US-focused dashboard view covering `9,994` shipments).

## Dashboard Scope

- **Filters:** Order date range, Region pill toggles, Ship mode pill toggles, State selector, and Lead-time threshold slider.
- **KPIs:** Total shipments, Average lead time, Median lead time, and Delay rate.
- **Tabs:**
  1. **Route Efficiency Overview:** Top 10 fastest routes, Bottom 10 slowest routes, and sortable Route performance leaderboard with CSV export.
  2. **Geographic Shipping Map:** US state choropleth with factory markers, Regional bottlenecks, and State volume vs. average lead time.
  3. **Ship Mode Comparison:** Average lead time by shipping method, lead-time distribution box plots, and ship mode summary table.
  4. **Route Drill-Down:** State KPIs, factory performance into the selected state, order-level shipment timeline, and order table.

## Project Structure

```text
├── .streamlit/
│   └── config.toml
├── data/
│   ├── Nassau_Candy_Distributor.csv
│   └── nassau_clean.csv
├── figures/
│   └── .gitkeep
├── notebooks/
│   ├── 01_cleaning.ipynb
│   └── 02_eda.ipynb
├── utils/
│   ├── __init__.py
│   ├── charts.py
│   ├── data.py
│   ├── metrics.py
│   └── theme.py
├── .gitignore
├── app.py
├── brand.md
├── README.md
└── requirements.txt
```

## Local Setup & Run

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

## Notebooks

Run the data cleaning and exploratory notebooks from `notebooks/`:

- `notebooks/01_cleaning.ipynb` — reads `../data/Nassau_Candy_Distributor.csv` and writes `../data/nassau_clean.csv`
- `notebooks/02_eda.ipynb` — reads `../data/nassau_clean.csv`

## Deploying to Streamlit Community Cloud

1. Push the repository (`app.py`, `requirements.txt`, `.streamlit/config.toml`, `utils/`, `data/Nassau_Candy_Distributor.csv`) to GitHub.
2. In Streamlit Community Cloud, set **Main file path** to `app.py` and select **Python 3.11** (or **3.12**) in Advanced Settings.
3. Deploy. All data paths use `pathlib` relative to the source files.
