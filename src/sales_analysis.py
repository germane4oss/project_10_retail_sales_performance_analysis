"""Store-level KPI analysis for the regional retail demo (pandas/NumPy only)."""

import numpy as np
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
OUTPUT_DIR = DATA_DIR.parent / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)


def load_data():
    df = pd.read_csv(DATA_DIR / "store_sales.csv")
    df["month"] = pd.to_datetime(df["month"])
    return df


def store_kpis(df):
    g = df.groupby(["store_id", "store_name", "region"], as_index=False)
    kpi = g.agg(revenue=("revenue", "sum"), units=("units_sold", "sum"),
                orders=("orders", "sum"), returns=("units_returned", "sum"))
    kpi["avg_order_value"] = kpi["revenue"] / kpi["orders"]
    kpi["return_rate"] = kpi["returns"] / kpi["units"]
    first_half = df[df["month_index"] <= 9].groupby("store_id")["revenue"].sum()
    second_half = df[df["month_index"] > 9].groupby("store_id")["revenue"].sum()
    kpi["h2_vs_h1_growth"] = kpi["store_id"].map(second_half / first_half - 1)
    yoy = (df[df["month_index"] > 12].groupby("store_id")["revenue"].sum() /
           df[df["month_index"] <= 6].groupby("store_id")["revenue"].sum() - 1)
    kpi["yoy_growth"] = kpi["store_id"].map(yoy)
    return kpi.sort_values("revenue", ascending=False)


def category_kpis(df):
    g = df.groupby("category", as_index=False)
    cat = g.agg(revenue=("revenue", "sum"), units=("units_sold", "sum"))
    cat["revenue_share"] = cat["revenue"] / cat["revenue"].sum()
    promo = df[df["promo"] == 1].groupby("category")["units_sold"].mean()
    base = df[df["promo"] == 0].groupby("category")["units_sold"].mean()
    cat["promo_lift_pct"] = cat["category"].map(promo / base - 1) * 100
    return cat.sort_values("revenue", ascending=False)


def monthly_region_trend(df):
    return df.groupby([df["month"], "region"])["revenue"].sum().unstack()


def seasonality_index(df):
    cat_month = df.groupby(["category", df["month"].dt.month])["units_sold"].mean()
    cat_mean = df.groupby("category")["units_sold"].mean()
    return (cat_month / cat_mean).unstack()


def pareto_contribution(df, share=0.8):
    combo = (df.groupby(["store_id", "category"])["revenue"].sum()
             .sort_values(ascending=False))
    cum = combo.cumsum() / combo.sum()
    n = int((cum < share).sum()) + 1
    return combo, cum, n


def run_pipeline():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    print("=" * 70)
    print("RETAIL SALES PERFORMANCE ANALYSIS - loading data")
    print("=" * 70)
    df = load_data()
    print(f"  rows: {len(df)} (12 stores x 6 categories x 18 months)")
    print(f"  period: {df['month'].min().date()} to {df['month'].max().date()}")
    print(f"  total revenue: {df['revenue'].sum():,.0f}\n")

    kpi = store_kpis(df)
    print("Store KPI table (sorted by revenue):")
    print(kpi.assign(avg_order_value=kpi["avg_order_value"].round(2),
                    return_rate=kpi["return_rate"].round(4),
                    h2_vs_h1_growth=kpi["h2_vs_h1_growth"].round(4),
                    yoy_growth=kpi["yoy_growth"].round(4)).to_string(index=False))
    top, bottom = kpi.iloc[0], kpi.iloc[-1]
    print(f"Observation: {top['store_name']} ({top['region']}) leads with "
          f"{top['revenue']:,.0f}; {bottom['store_name']} ({bottom['region']}) trails at "
          f"{bottom['revenue']:,.0f}. Caution: H2-vs-H1 'growth' is confounded by "
          "seasonality - H2 contains the Nov-Dec peak - so it must not be read as "
          "underlying store momentum.\n")

    cat = category_kpis(df)
    print("Category KPI table:")
    print(cat.assign(revenue_share=cat["revenue_share"].round(3),
                     promo_lift_pct=cat["promo_lift_pct"].round(1)).to_string(index=False))
    unit_share = df[df["category"] == "electronics"]["units_sold"].sum() / df["units_sold"].sum()
    print(f"Observation: electronics drives {cat.iloc[0]['revenue_share']:.0%} of revenue "
          f"from {unit_share:.0%} of units - revenue KPIs are price-mix driven while "
          "grocery anchors the traffic; household responds strongest to promo.\n")

    trend = monthly_region_trend(df)
    season_idx = seasonality_index(df)
    combo, cum, n80 = pareto_contribution(df)
    print(f"Observation: {n80} of {len(combo)} store-category combos generate 80% "
          "of revenue - the 80/20 concentration is where management attention pays.\n")

    plt.figure(figsize=(9, 4))
    for region in trend.columns:
        plt.plot(trend.index, trend[region], label=region)
    plt.ylabel("monthly revenue"); plt.legend()
    plt.title("Monthly revenue by region")
    plt.tight_layout(); plt.savefig(OUTPUT_DIR / "monthly_region_trend.png"); plt.close()

    mix = df.groupby(["store_id", "category"])["revenue"].sum().unstack()
    mix = mix.loc[kpi["store_id"]]
    plt.figure(figsize=(9, 4))
    mix.plot.bar(stacked=True, ax=plt.gca(), cmap="tab20")
    plt.ylabel("revenue"); plt.xlabel("store (ordered by total revenue)")
    plt.title("Category mix by store")
    plt.legend(fontsize=7)
    plt.tight_layout(); plt.savefig(OUTPUT_DIR / "category_mix_by_store.png"); plt.close()

    plt.figure(figsize=(7, 4))
    plt.bar(cat["category"], cat["promo_lift_pct"], color="firebrick")
    plt.ylabel("promo lift on units (%)"); plt.title("Promo effectiveness by category")
    plt.tight_layout(); plt.savefig(OUTPUT_DIR / "promo_lift_by_category.png"); plt.close()

    plt.figure(figsize=(8, 4))
    im = plt.imshow(season_idx.values, cmap="RdYlGn", aspect="auto", vmin=0.7, vmax=1.3)
    plt.xticks(range(12), range(1, 13))
    plt.yticks(range(len(season_idx)), season_idx.index)
    plt.colorbar(im, label="units index vs category average")
    plt.xlabel("month"); plt.ylabel("category")
    plt.title("Seasonality index by category")
    plt.tight_layout(); plt.savefig(OUTPUT_DIR / "seasonality_index.png"); plt.close()

    plt.figure(figsize=(6, 3.5))
    plt.plot(range(1, len(combo) + 1), cum.values, marker="", color="navy")
    plt.axhline(0.8, color="gray", ls="--")
    plt.axvline(n80, color="firebrick", ls="--")
    plt.xlabel("store-category combos ranked by revenue"); plt.ylabel("cumulative revenue share")
    plt.title(f"80% of revenue from {n80} of {len(combo)} combos")
    plt.tight_layout(); plt.savefig(OUTPUT_DIR / "pareto_contribution.png"); plt.close()

    print("charts written to outputs/")
    return kpi, cat


if __name__ == "__main__":
    run_pipeline()
