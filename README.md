# Project 10 - Sales Performance Analysis for a Regional Retailer

Store-level **KPI dashboard** built with pandas/NumPy: store league table,
category mix, promo effectiveness, seasonality index, and the 80/20
revenue-contribution view - with the seasonality trap called out.

Retail project from the MIT Professional Education
"Applied AI and Data Science Program".

## What this project answers

1. Which stores and categories actually carry the revenue?
2. How effective are promotions per category?
3. When is a "growth" number real momentum and when is it just the calendar?

## Assumptions

- No real POS extract was available, so `data/store_sales.csv` is
  **synthetic demo data** (12 stores x 6 categories x 18 months = 1,296
  rows, seed 42).
- No cost/margin data: stores are ranked by revenue, not profit - a real
  dashboard needs margin to rank honestly.
- Promo assignment in the demo is random, so promo lift is unbiased; real
  promo targeting biases naive lift estimates.

## Folder structure

```
project_10_retail_sales_performance_analysis/
├── README.md
├── requirements.txt
├── src/
│   ├── main.py              # runs the full analysis + saves the dashboard
│   ├── generate_data.py     # recreates the synthetic datasource
│   └── sales_analysis.py    # KPI tables, seasonality, Pareto, charts
├── data/
│   ├── store_sales.csv
│   └── DATA_DOCUMENTATION.md
├── notebook/
│   └── retail_sales_performance_analysis.ipynb
└── outputs/                 # dashboard charts created by main.py
```

## Install prerequisites

From this folder:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run the Python program

```bash
python src/main.py
```

Console output prints the store KPI league table, the category KPI table,
and the Pareto observation - each with an interpretation note. Five charts
are saved into `outputs/`: `monthly_region_trend.png`,
`category_mix_by_store.png`, `promo_lift_by_category.png`,
`seasonality_index.png`, `pareto_contribution.png`.

## Run the notebook

```bash
jupyter notebook notebook/retail_sales_performance_analysis.ipynb
```

## Optional: recreate the data

```bash
python src/generate_data.py
```

## Key observations (what the output means)

- **Size, not momentum, sets the league table**: Cedar Square (north) leads
  at $506,962 and Palm Court (south) trails at $227,454 - store size drives
  the ranking.
- **The seasonality trap**: Harbor Point looks like it grew +29% "H2 vs H1"
  - but H2 contains the Nov-Dec peak. Year-over-year (Jan-Jun 2024 vs
  Jan-Jun 2023) is the honest momentum read: Sunset Arcade +32.5%, Harbor
  Point +27.2%, while **Riverbend is actually flat-to-down (-0.5%)** despite
  a positive half-over-half comparison.
- **Revenue mix is price-driven**: electronics is **54.5% of revenue from
  ~10% of units**, while grocery anchors traffic (155,831 units). Unit-based
  and revenue-based category rankings tell different stories - both belong
  on the dashboard.
- **Promo response differs by category**: household +30.9% lift versus
  electronics +20.4% - promo budget should follow elasticity, not category
  size.
- **80/20 concentration**: 33 of 72 store-category combos generate 80% of
  revenue - the dashboard's job is to make managers watch those 33 cells.
- Return rate is stable (~1.2-1.6% of units) and AOV ~42-45 across stores:
  the store differences are scale and mix, not service quality.

## Improvements / next steps

- Add gross margin per category and rank stores by profit, not revenue.
- Use same-store YoY as the standard KPI and ban half-over-half comparisons.
- Holiday/event flags to decompose the seasonality index beyond cosine.
- Alert rules: flag any store-category combo whose YoY turns negative.
- Move the notebook tables into an interactive dashboard (Plotly/Dash) for
  the store ops team.
