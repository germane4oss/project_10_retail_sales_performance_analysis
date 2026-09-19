"""Generate synthetic store x category x month sales data for the retail KPI demo.

One row per (store, category, month): 12 stores (3 regions) x 6 categories x
18 months = 1,296 rows under data/store_sales.csv. Seed 42.
"""

import numpy as np
import pandas as pd
from pathlib import Path

SEED = 42
DATA_DIR = Path(__file__).resolve().parent.parent / "data"

REGIONS = {"north": 1.10, "central": 1.00, "south": 0.85}
STORES = [
    ("S01", "north", "Maple Grove"), ("S02", "north", "Harbor Point"),
    ("S03", "north", "Cedar Square"), ("S04", "north", "Lakeside Plaza"),
    ("S05", "central", "Market Street"), ("S06", "central", "Union Depot"),
    ("S07", "central", "Foundry Row"), ("S08", "central", "Granite Bend"),
    ("S09", "south", "Palm Court"), ("S10", "south", "Riverbend"),
    ("S11", "south", "Sunset Arcade"), ("S12", "south", "Bayfront Walk"),
]
CATEGORIES = {
    "grocery":       {"weight": 1.30, "price": 4.2,  "peak": 12},
    "beverages":     {"weight": 0.80, "price": 2.6,  "peak": 7},
    "household":     {"weight": 0.70, "price": 7.5,  "peak": 11},
    "personal_care": {"weight": 0.55, "price": 6.0,  "peak": 1},
    "snacks":        {"weight": 0.65, "price": 2.2,  "peak": 12},
    "electronics":   {"weight": 0.45, "price": 48.0, "peak": 11},
}
MONTHS = pd.period_range("2023-01", "2024-06", freq="M")


def season(month, peak):
    """Cosine seasonality peaking at month `peak` (1-12)."""
    return 1 + 0.25 * np.cos(2 * np.pi * (month - peak) / 12)


def generate_dataset():
    DATA_DIR.mkdir(exist_ok=True)
    rng = np.random.default_rng(SEED)
    rows = []
    store_size = {s: rng.uniform(0.7, 1.4) for s, _, _ in STORES}
    store_growth = {s: rng.normal(0.008, 0.010) for s, _, _ in STORES}
    for store_id, region, store_name in STORES:
        for category, meta in CATEGORIES.items():
            for i, period in enumerate(MONTHS):
                month = period.month
                trend = (1 + store_growth[store_id]) ** i
                promo = int(rng.random() < 0.2)
                promo_lift = 1.25 if promo else 1.0
                units = (450 * store_size[store_id] * REGIONS[region] * meta["weight"]
                         * season(month, meta["peak"]) * trend * promo_lift
                         * rng.lognormal(0, 0.08))
                units = round(float(units))
                price = meta["price"] * rng.uniform(0.95, 1.05)
                revenue = round(units * price, 2)
                orders = max(1, round(units / rng.uniform(3.5, 7.0)))
                returns = round(units * max(0.0, rng.normal(0.015, 0.010)))
                rows.append({
                    "store_id": store_id, "store_name": store_name, "region": region,
                    "category": category, "month": period.strftime("%Y-%m"),
                    "month_index": i + 1, "units_sold": units, "revenue": revenue,
                    "orders": orders, "units_returned": returns, "promo": promo,
                })
    df = pd.DataFrame(rows)
    df.to_csv(DATA_DIR / "store_sales.csv", index=False)
    return df


if __name__ == "__main__":
    df = generate_dataset()
    print(f"wrote store_sales.csv: {len(df)} rows "
          f"({df['store_id'].nunique()} stores x {df['category'].nunique()} categories x "
          f"{df['month'].nunique()} months)")
    print(f"  total revenue: {df['revenue'].sum():,.0f}")
    print(f"  promo rows: {df['promo'].mean():.2%}")
