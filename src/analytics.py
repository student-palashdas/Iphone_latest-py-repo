from __future__ import annotations

import numpy as np
import pandas as pd

try:
    from scipy.optimize import curve_fit
except Exception:
    curve_fit = None


def summarize_kpis(df: pd.DataFrame, model_df: pd.DataFrame) -> dict:
    peak_row = model_df.loc[model_df["Peak_Monthly_Sales"].idxmax()]
    return {
        "total_models": int(model_df["iPhone Model"].nunique()),
        "active_models": int((model_df["Product_Status"] == "Active").sum()),
        "avg_lifetime": float(model_df["Product_Lifetime"].mean()),
        "peak_model": str(peak_row["iPhone Model"]),
        "total_sales": float(df["Monthly Sales"].sum()),
        "avg_market_share": float(df["Market Share"].mean() * 100),
    }


def add_diffusion_segments(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    share = result.groupby("iPhone Model")["Cumulative Sales"].transform(
        lambda series: series / max(series.max(), 1)
    )
    bins = [0, 0.025, 0.16, 0.50, 0.84, 1.01]
    labels = ["Innovators", "Early Adopters", "Early Majority", "Late Majority", "Laggards"]
    result["Diffusion Segment"] = pd.cut(share, bins=bins, labels=labels, include_lowest=True)
    return result


def bass_cumulative(t: np.ndarray, p: float, q: float, market_potential: float) -> np.ndarray:
    t = np.asarray(t, dtype=float)
    exp_term = np.exp(-(p + q) * t)
    return market_potential * (1 - exp_term) / (1 + (q / p) * exp_term)


def fit_bass_model(model_data: pd.DataFrame) -> dict:
    ordered = model_data.sort_values("Months Since Launch")
    t = ordered["Months Since Launch"].to_numpy(dtype=float) + 1
    y = ordered["Cumulative Sales"].to_numpy(dtype=float)
    if len(t) < 8 or y.max() <= 0:
        return {"p": 0.02, "q": 0.38, "market_potential": float(max(y.max(), 1)), "r2": 0.0}

    initial = [0.02, 0.35, y.max() * 1.12]
    bounds = ([0.0005, 0.02, y.max() * 0.85], [0.12, 1.0, y.max() * 2.5])
    try:
        if curve_fit is None:
            raise RuntimeError("SciPy is not installed")
        params, _ = curve_fit(bass_cumulative, t, y, p0=initial, bounds=bounds, maxfev=20000)
    except Exception:
        params = initial

    prediction = bass_cumulative(t, *params)
    ss_res = np.sum((y - prediction) ** 2)
    ss_tot = np.sum((y - y.mean()) ** 2)
    r2 = 1 - ss_res / ss_tot if ss_tot else 0
    return {
        "p": float(params[0]),
        "q": float(params[1]),
        "market_potential": float(params[2]),
        "r2": float(r2),
    }


def logistic_curve(t: np.ndarray, capacity: float, growth_rate: float, midpoint: float) -> np.ndarray:
    return capacity / (1 + np.exp(-growth_rate * (t - midpoint)))


def fit_logistic_growth(model_data: pd.DataFrame) -> dict:
    ordered = model_data.sort_values("Months Since Launch")
    t = ordered["Months Since Launch"].to_numpy(dtype=float)
    y = ordered["Cumulative Sales"].to_numpy(dtype=float)
    if len(t) < 8 or y.max() <= 0:
        return {
            "capacity": float(max(y.max(), 1)),
            "growth_rate": 0.12,
            "midpoint": float(np.median(t) if len(t) else 12),
            "peak_growth_month": 0,
        }

    initial = [y.max() * 1.08, 0.12, np.median(t)]
    bounds = ([y.max() * 0.8, 0.01, 1], [y.max() * 3, 0.8, max(t.max() * 1.5, 2)])
    try:
        if curve_fit is None:
            raise RuntimeError("SciPy is not installed")
        params, _ = curve_fit(logistic_curve, t, y, p0=initial, bounds=bounds, maxfev=20000)
    except Exception:
        params = initial

    peak_growth_month = int(round(params[2]))
    return {
        "capacity": float(params[0]),
        "growth_rate": float(params[1]),
        "midpoint": float(params[2]),
        "peak_growth_month": peak_growth_month,
    }


def survival_curve(model_df: pd.DataFrame) -> pd.DataFrame:
    durations = model_df["Product_Lifetime"].astype(float).to_numpy()
    events = model_df["Discontinued_Event"].astype(int).to_numpy()
    try:
        from lifelines import KaplanMeierFitter

        kmf = KaplanMeierFitter()
        kmf.fit(durations, event_observed=events, label="Product Survival Probability")
        survival = kmf.survival_function_.reset_index()
        survival.columns = ["Month", "Survival Probability"]
        return survival
    except Exception:
        timeline = np.sort(np.unique(durations))
        probability = 1.0
        rows = [{"Month": 0.0, "Survival Probability": 1.0}]
        for month in timeline:
            at_risk = (durations >= month).sum()
            observed = ((durations == month) & (events == 1)).sum()
            if at_risk:
                probability *= 1 - observed / at_risk
            rows.append({"Month": float(month), "Survival Probability": float(probability)})
        return pd.DataFrame(rows)


def add_performance_score(model_df: pd.DataFrame) -> pd.DataFrame:
    scored = model_df.copy()
    features = scored[["Total_Sales", "Peak_Monthly_Sales", "Avg_Market_Share", "Avg_Adoption_Rate"]]
    try:
        from sklearn.preprocessing import MinMaxScaler

        scaled = MinMaxScaler().fit_transform(features)
    except Exception:
        min_values = features.min()
        ranges = (features.max() - min_values).replace(0, 1)
        scaled = ((features - min_values) / ranges).to_numpy()

    weights = np.array([0.40, 0.25, 0.20, 0.15])
    scored["Performance_Score"] = np.round((scaled @ weights) * 100, 2)
    return scored


def performance_tables(model_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    scored = add_performance_score(model_df)
    best = scored.sort_values(["Performance_Score", "Total_Sales"], ascending=False).head(5)
    worst = scored.sort_values(["Performance_Score", "Total_Sales"], ascending=True).head(5)
    return best, worst


def replacement_recommendation(model_df: pd.DataFrame) -> dict:
    discontinued = model_df[model_df["Discontinued_Event"] == 1]
    mature_lifetime = discontinued["Product_Lifetime"].median()
    if np.isnan(mature_lifetime):
        mature_lifetime = model_df["Product_Lifetime"].median()
    active = model_df[model_df["Product_Status"] == "Active"].copy()
    active["Recommended Replacement Month"] = np.ceil(active["Product_Lifetime"] * 0.82).astype(int)
    active["Action"] = np.where(
        active["Product_Lifetime"] >= mature_lifetime * 0.75,
        "Prepare next-generation replacement",
        "Continue portfolio support",
    )
    return {
        "median_lifetime": float(mature_lifetime),
        "active_recommendations": active[
            ["iPhone Model", "Product_Lifetime", "Recommended Replacement Month", "Action"]
        ],
    }


def numeric_correlation(df: pd.DataFrame) -> pd.DataFrame:
    columns = [
        "Monthly Sales",
        "Cumulative Sales",
        "Market Share",
        "Adoption Rate",
        "Product Lifetime",
        "Months Since Launch",
        "Sales Growth %",
    ]
    return df[columns].corr()
