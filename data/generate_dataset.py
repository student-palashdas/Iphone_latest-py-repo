from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


OUTPUT_PATH = Path(__file__).resolve().parent / "iphone_lifecycle_synthetic.csv"
OBSERVATION_END = pd.Timestamp("2026-05-01")
RANDOM_SEED = 42


MODEL_SPECS = [
    ("iPhone 6", "2014-09-19", "Flagship", "Premium", 120, 58, 0.14, 18),
    ("iPhone 6 Plus", "2014-09-19", "Flagship", "Premium", 72, 55, 0.13, 19),
    ("iPhone 6s", "2015-09-25", "Flagship", "Premium", 92, 54, 0.13, 17),
    ("iPhone SE (1st Gen)", "2016-03-31", "Budget", "Value", 32, 52, 0.10, 20),
    ("iPhone 7", "2016-09-16", "Flagship", "Premium", 96, 56, 0.12, 18),
    ("iPhone 8", "2017-09-22", "Mainstream", "Mid", 72, 50, 0.12, 16),
    ("iPhone X", "2017-11-03", "Flagship", "Ultra Premium", 82, 48, 0.15, 15),
    ("iPhone XR", "2018-10-26", "Mainstream", "Mid", 104, 60, 0.11, 21),
    ("iPhone XS", "2018-09-21", "Flagship", "Premium", 64, 45, 0.13, 15),
    ("iPhone 11", "2019-09-20", "Mainstream", "Mid", 112, 62, 0.10, 21),
    ("iPhone SE (2nd Gen)", "2020-04-24", "Budget", "Value", 42, 45, 0.10, 16),
    ("iPhone 12", "2020-10-23", "Flagship", "Premium", 118, 58, 0.12, 18),
    ("iPhone 13", "2021-09-24", "Flagship", "Premium", 128, 56, 0.11, 20),
    ("iPhone SE (3rd Gen)", "2022-03-18", "Budget", "Value", 36, 48, 0.09, 17),
    ("iPhone 14", "2022-09-16", "Flagship", "Premium", 96, 48, 0.11, 17),
    ("iPhone 15", "2023-09-22", "Flagship", "Premium", 118, 44, 0.12, 16),
    ("iPhone 16", "2024-09-20", "Flagship", "Premium", 132, 42, 0.13, 15),
]


def stage_for_month(month_index: int, lifetime: int) -> str:
    ratio = month_index / max(lifetime, 1)
    if ratio <= 0.18:
        return "Introduction"
    if ratio <= 0.47:
        return "Growth"
    if ratio <= 0.76:
        return "Maturity"
    return "Decline"


def create_model_series(
    model: str,
    launch_date: str,
    segment: str,
    price_tier: str,
    market_potential: float,
    planned_lifetime: int,
    growth_rate: float,
    midpoint: int,
    rng: np.random.Generator,
) -> pd.DataFrame:
    launch = pd.Timestamp(launch_date)
    active = launch + pd.DateOffset(months=planned_lifetime) > OBSERVATION_END
    end_date = OBSERVATION_END if active else launch + pd.DateOffset(months=planned_lifetime)
    dates = pd.date_range(launch, end_date, freq="MS")

    if dates[0].month != launch.month:
        dates = dates.insert(0, pd.Timestamp(launch.year, launch.month, 1))

    months = np.arange(len(dates))
    logistic = market_potential / (1 + np.exp(-growth_rate * (months - midpoint)))
    monthly_sales = np.diff(np.insert(logistic, 0, 0))

    seasonal_multiplier = 1 + 0.18 * np.sin(2 * np.pi * (months + 2) / 12)
    launch_boost = 1 + 0.35 * np.exp(-months / 5)
    decline_drag = np.where(months > planned_lifetime * 0.72, 1 - 0.018 * (months - planned_lifetime * 0.72), 1)
    noise = rng.normal(1.0, 0.07, size=len(months))

    monthly_sales = monthly_sales * seasonal_multiplier * launch_boost * decline_drag * noise
    monthly_sales = np.clip(monthly_sales, 0.05, None)

    cumulative_sales = np.cumsum(monthly_sales)
    adoption_rate = cumulative_sales / max(market_potential, cumulative_sales.max())
    adoption_rate = np.clip(adoption_rate, 0, 1)

    product_lifetime = len(dates)
    rows = []
    for idx, date in enumerate(dates):
        rows.append(
            {
                "iPhone Model": model,
                "Segment": segment,
                "Price Tier": price_tier,
                "Launch Date": launch.date().isoformat(),
                "Date": date.date().isoformat(),
                "Month": int(date.month),
                "Year": int(date.year),
                "Months Since Launch": int(idx),
                "Monthly Sales": round(float(monthly_sales[idx]), 3),
                "Cumulative Sales": round(float(cumulative_sales[idx]), 3),
                "Market Share": 0.0,
                "Adoption Rate": round(float(adoption_rate[idx]), 4),
                "Product Status": "Active" if active else "Discontinued",
                "Product Lifetime": int(product_lifetime),
                "Lifecycle Stage": stage_for_month(idx, max(planned_lifetime, product_lifetime)),
                "Is Flagship": segment == "Flagship",
                "Discontinued Event": 0 if active else 1,
                "End Date": end_date.date().isoformat(),
            }
        )
    return pd.DataFrame(rows)


def generate_dataset() -> pd.DataFrame:
    rng = np.random.default_rng(RANDOM_SEED)
    frames = [create_model_series(*spec, rng=rng) for spec in MODEL_SPECS]
    df = pd.concat(frames, ignore_index=True)

    monthly_total = df.groupby("Date")["Monthly Sales"].transform("sum")
    df["Market Share"] = (df["Monthly Sales"] / monthly_total).replace([np.inf, -np.inf], 0).fillna(0)
    df["Market Share"] = df["Market Share"].round(4)

    ordered_columns = [
        "iPhone Model",
        "Segment",
        "Price Tier",
        "Launch Date",
        "Date",
        "Month",
        "Year",
        "Months Since Launch",
        "Monthly Sales",
        "Cumulative Sales",
        "Market Share",
        "Adoption Rate",
        "Product Status",
        "Product Lifetime",
        "Lifecycle Stage",
        "Is Flagship",
        "Discontinued Event",
        "End Date",
    ]
    return df[ordered_columns].sort_values(["Date", "iPhone Model"]).reset_index(drop=True)


if __name__ == "__main__":
    dataset = generate_dataset()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    dataset.to_csv(OUTPUT_PATH, index=False)
    print(f"Generated {len(dataset):,} rows at {OUTPUT_PATH}")
