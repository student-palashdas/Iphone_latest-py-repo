from __future__ import annotations

import pandas as pd

from .config import DATA_PATH


DATE_COLUMNS = ["Launch Date", "Date", "End Date"]


def load_dataset(path=DATA_PATH) -> pd.DataFrame:
    """Load the generated dataset and normalize common analytical fields."""
    df = pd.read_csv(path)
    for column in DATE_COLUMNS:
        if column in df.columns:
            df[column] = pd.to_datetime(df[column])

    df["Month Name"] = df["Date"].dt.strftime("%b")
    df["Quarter"] = df["Date"].dt.to_period("Q").astype(str)
    df["Adoption %"] = df["Adoption Rate"] * 100
    df["Market Share %"] = df["Market Share"] * 100
    df["Sales Growth %"] = (
        df.sort_values(["iPhone Model", "Date"])
        .groupby("iPhone Model")["Monthly Sales"]
        .pct_change()
        .replace([float("inf"), -float("inf")], 0)
        .fillna(0)
        * 100
    )
    return df


def model_level_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """Return one row per iPhone model for survival and ranking views."""
    summary = (
        df.sort_values("Date")
        .groupby("iPhone Model")
        .agg(
            Launch_Date=("Launch Date", "first"),
            End_Date=("End Date", "first"),
            Segment=("Segment", "first"),
            Price_Tier=("Price Tier", "first"),
            Is_Flagship=("Is Flagship", "first"),
            Product_Status=("Product Status", "first"),
            Product_Lifetime=("Product Lifetime", "first"),
            Discontinued_Event=("Discontinued Event", "first"),
            Total_Sales=("Monthly Sales", "sum"),
            Peak_Monthly_Sales=("Monthly Sales", "max"),
            Avg_Market_Share=("Market Share", "mean"),
            Avg_Adoption_Rate=("Adoption Rate", "mean"),
            Last_Cumulative_Sales=("Cumulative Sales", "max"),
        )
        .reset_index()
    )
    return summary
