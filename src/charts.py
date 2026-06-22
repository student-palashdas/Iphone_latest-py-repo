from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from .analytics import bass_cumulative, logistic_curve
from .config import COLORWAY, DIFFUSION_COLORS, STAGE_COLORS


PLOT_TEMPLATE = "plotly_dark"


def apply_layout(fig: go.Figure, height: int = 430) -> go.Figure:
    fig.update_layout(
        template=PLOT_TEMPLATE,
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(15,23,42,0.56)",
        margin=dict(l=10, r=10, t=48, b=20),
        colorway=COLORWAY,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        font=dict(color="#e5e7eb"),
    )
    fig.update_xaxes(gridcolor="rgba(148,163,184,0.16)", zeroline=False)
    fig.update_yaxes(gridcolor="rgba(148,163,184,0.16)", zeroline=False)
    return fig


def life_cycle_curve(df: pd.DataFrame, selected_model: str) -> go.Figure:
    model_data = df[df["iPhone Model"] == selected_model].sort_values("Months Since Launch")
    fig = px.line(
        model_data,
        x="Months Since Launch",
        y="Monthly Sales",
        color="Lifecycle Stage",
        color_discrete_map=STAGE_COLORS,
        markers=True,
        title=f"Interactive Product Life Cycle Curve - {selected_model}",
        hover_data=["Date", "Cumulative Sales", "Market Share %", "Adoption %"],
    )
    peak = model_data.loc[model_data["Monthly Sales"].idxmax()]
    fig.add_vline(
        x=peak["Months Since Launch"],
        line_dash="dash",
        line_color="#f8fafc",
        annotation_text="Peak sales",
        annotation_position="top",
    )
    fig.update_yaxes(title="Monthly Sales (Million Units)")
    return apply_layout(fig)


def stage_distribution(df: pd.DataFrame) -> go.Figure:
    stage_sales = (
        df.groupby("Lifecycle Stage", as_index=False)["Monthly Sales"]
        .sum()
        .sort_values("Monthly Sales", ascending=False)
    )
    fig = px.bar(
        stage_sales,
        x="Lifecycle Stage",
        y="Monthly Sales",
        color="Lifecycle Stage",
        color_discrete_map=STAGE_COLORS,
        title="Sales Contribution by Product Life Cycle Stage",
    )
    return apply_layout(fig, 390)


def adoption_curve(df: pd.DataFrame, selected_models: list[str]) -> go.Figure:
    filtered = df[df["iPhone Model"].isin(selected_models)]
    fig = px.line(
        filtered,
        x="Months Since Launch",
        y="Adoption %",
        color="iPhone Model",
        title="Model-wise Adoption Curve",
        hover_data=["Diffusion Segment", "Monthly Sales", "Cumulative Sales"],
    )
    fig.update_yaxes(title="Adoption Rate (%)")
    return apply_layout(fig)


def diffusion_segment_bar(df: pd.DataFrame) -> go.Figure:
    segment_sales = df.groupby("Diffusion Segment", observed=False, as_index=False)["Monthly Sales"].sum()
    fig = px.bar(
        segment_sales,
        x="Diffusion Segment",
        y="Monthly Sales",
        color="Diffusion Segment",
        color_discrete_map=DIFFUSION_COLORS,
        title="Sales Distribution Across Diffusion Adopter Groups",
    )
    return apply_layout(fig, 390)


def bass_model_plot(model_data: pd.DataFrame, params: dict) -> go.Figure:
    ordered = model_data.sort_values("Months Since Launch")
    observed_t = ordered["Months Since Launch"].to_numpy(dtype=float) + 1
    future_t = np.arange(1, max(int(observed_t.max()) + 18, 24))
    predicted = bass_cumulative(
        future_t,
        params["p"],
        params["q"],
        params["market_potential"],
    )
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=observed_t,
            y=ordered["Cumulative Sales"],
            mode="lines+markers",
            name="Observed cumulative sales",
            line=dict(color="#2dd4bf"),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=future_t,
            y=predicted,
            mode="lines",
            name="Bass predicted adoption",
            line=dict(color="#f59e0b", dash="dash"),
        )
    )
    fig.update_layout(title="Bass Diffusion Model Fit")
    fig.update_xaxes(title="Months Since Launch")
    fig.update_yaxes(title="Cumulative Adoption / Sales (Million Units)")
    return apply_layout(fig)


def logistic_growth_plot(model_data: pd.DataFrame, params: dict) -> go.Figure:
    ordered = model_data.sort_values("Months Since Launch")
    t = ordered["Months Since Launch"].to_numpy(dtype=float)
    curve_t = np.arange(0, max(int(t.max()) + 18, 24))
    fitted = logistic_curve(curve_t, params["capacity"], params["growth_rate"], params["midpoint"])
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=t,
            y=ordered["Cumulative Sales"],
            mode="lines+markers",
            name="Observed cumulative sales",
            line=dict(color="#60a5fa"),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=curve_t,
            y=fitted,
            mode="lines",
            name="Logistic Sales Growth Analysis",
            line=dict(color="#f472b6", dash="dash"),
        )
    )
    fig.add_vline(
        x=params["peak_growth_month"],
        line_dash="dot",
        line_color="#f8fafc",
        annotation_text="Peak growth",
        annotation_position="top",
    )
    fig.update_layout(title="Logistic Sales Growth Analysis and Peak Growth Identification")
    fig.update_xaxes(title="Months Since Launch")
    fig.update_yaxes(title="Cumulative Sales (Million Units)")
    return apply_layout(fig)


def sales_growth_trend(model_data: pd.DataFrame) -> go.Figure:
    fig = px.area(
        model_data.sort_values("Months Since Launch"),
        x="Months Since Launch",
        y="Sales Growth %",
        title="Monthly Sales Growth Trend",
    )
    fig.update_yaxes(title="Sales Growth (%)")
    return apply_layout(fig, 360)


def survival_plot(survival_df: pd.DataFrame) -> go.Figure:
    fig = px.line(
        survival_df,
        x="Month",
        y="Survival Probability",
        title="Kaplan-Meier Product Survival Curve",
        markers=True,
    )
    fig.update_yaxes(title="Survival Probability", range=[0, 1.05])
    fig.update_xaxes(title="Product Lifetime (Months)")
    return apply_layout(fig)


def correlation_heatmap(corr: pd.DataFrame) -> go.Figure:
    fig = px.imshow(
        corr,
        text_auto=".2f",
        aspect="auto",
        color_continuous_scale="Tealrose",
        title="Relationship Analysis Heatmap",
    )
    return apply_layout(fig)


def scatter_sales_market(df: pd.DataFrame, y_column: str, title: str) -> go.Figure:
    fig = px.scatter(
        df,
        x="Monthly Sales",
        y=y_column,
        color="Lifecycle Stage",
        size="Cumulative Sales",
        hover_name="iPhone Model",
        color_discrete_map=STAGE_COLORS,
        title=title,
    )
    return apply_layout(fig, 390)


def flagship_budget_comparison(model_df: pd.DataFrame) -> go.Figure:
    comparison = (
        model_df.groupby(["Segment", "Price_Tier"], as_index=False)
        .agg(Total_Sales=("Total_Sales", "sum"), Avg_Lifetime=("Product_Lifetime", "mean"))
        .sort_values("Total_Sales", ascending=False)
    )
    fig = px.bar(
        comparison,
        x="Segment",
        y="Total_Sales",
        color="Price_Tier",
        barmode="group",
        title="Flagship vs Budget Portfolio Performance",
        hover_data=["Avg_Lifetime"],
    )
    return apply_layout(fig, 390)
