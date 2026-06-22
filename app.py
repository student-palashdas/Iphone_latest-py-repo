from __future__ import annotations

import pandas as pd
import streamlit as st

from src.analytics import (
    add_diffusion_segments,
    fit_bass_model,
    fit_logistic_growth,
    numeric_correlation,
    performance_tables,
    replacement_recommendation,
    summarize_kpis,
    survival_curve,
)
from src.charts import (
    adoption_curve,
    bass_model_plot,
    correlation_heatmap,
    diffusion_segment_bar,
    flagship_budget_comparison,
    life_cycle_curve,
    logistic_growth_plot,
    sales_growth_trend,
    scatter_sales_market,
    stage_distribution,
    survival_plot,
)
from src.config import APP_TITLE, DATA_PATH
from src.data_loader import load_dataset, model_level_dataset
from src.ui import hero, inject_global_css, insight, metric_card, section_label


st.set_page_config(
    page_title=APP_TITLE,
    layout="wide",
    initial_sidebar_state="expanded",
)
inject_global_css()


@st.cache_data(show_spinner=False)
def get_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    df = load_dataset(DATA_PATH)
    df = add_diffusion_segments(df)
    model_df = model_level_dataset(df)
    return df, model_df


df, model_df = get_data()

hero()

with st.sidebar:
    st.title("Analytics Controls")
    all_models = model_df["iPhone Model"].tolist()
    selected_models = st.multiselect(
        "iPhone Models",
        all_models,
        default=all_models[-7:],
    )
    selected_status = st.multiselect(
        "Product Status",
        sorted(df["Product Status"].unique()),
        default=sorted(df["Product Status"].unique()),
    )
    selected_segments = st.multiselect(
        "Portfolio Segment",
        sorted(df["Segment"].unique()),
        default=sorted(df["Segment"].unique()),
    )
    min_date, max_date = df["Date"].min().date(), df["Date"].max().date()
    date_range = st.date_input("Date Range", value=(min_date, max_date), min_value=min_date, max_value=max_date)
    if len(date_range) != 2:
        date_range = (min_date, max_date)
    analysis_model = st.selectbox("Model for Advanced Modeling", all_models, index=len(all_models) - 1)

filtered_df = df[
    df["iPhone Model"].isin(selected_models)
    & df["Product Status"].isin(selected_status)
    & df["Segment"].isin(selected_segments)
    & (df["Date"].dt.date >= date_range[0])
    & (df["Date"].dt.date <= date_range[1])
].copy()

filtered_model_df = model_df[model_df["iPhone Model"].isin(filtered_df["iPhone Model"].unique())].copy()
if filtered_df.empty:
    st.warning("No records match the current filter selection.")
    st.stop()

tabs = st.tabs(
    [
        "Project Overview",
        "Product Life Cycle Study",
        "Customer Adoption Analysis",
        "Product Adoption Prediction",
        "Sales Growth Analysis",
        "Product Lifetime Analysis",
        "Relationship Analysis",
        "Market Performance Analysis",
        "Dataset Explorer",
    ]
)


with tabs[0]:
    section_label("Project Overview")
    kpis = summarize_kpis(filtered_df, filtered_model_df)
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        metric_card("Total Models", f"{kpis['total_models']}", "Filtered portfolio size")
    with c2:
        metric_card("Active Models", f"{kpis['active_models']}", "Still inside observed life")
    with c3:
        metric_card("Average Lifetime", f"{kpis['avg_lifetime']:.1f} mo", "Observed or completed months")
    with c4:
        metric_card("Peak Sales Model", kpis["peak_model"], "Highest monthly sales")
    with c5:
        metric_card("Total Sales", f"{kpis['total_sales']:.1f}M", "Synthetic million units")

    left, right = st.columns([1.35, 1])
    with left:
        st.plotly_chart(stage_distribution(filtered_df), use_container_width=True)
    with right:
        top_models = (
            filtered_model_df.sort_values("Total_Sales", ascending=False)
            .head(8)[["iPhone Model", "Segment", "Product_Status", "Total_Sales", "Peak_Monthly_Sales"]]
        )
        st.dataframe(top_models, use_container_width=True, hide_index=True)
    insight(
        "The overview combines sales volume, model activity, and lifetime signals to identify where each "
        "iPhone generation sits in the portfolio and which models created the strongest sales peaks."
    )


with tabs[1]:
    section_label("Product Product Life Cycle Study")
    col_a, col_b = st.columns([1.25, 1])
    with col_a:
        st.plotly_chart(life_cycle_curve(df, analysis_model), use_container_width=True)
    with col_b:
        stage_summary = (
            df[df["iPhone Model"] == analysis_model]
            .groupby("Lifecycle Stage", as_index=False)
            .agg(
                Months=("Month", "count"),
                Sales=("Monthly Sales", "sum"),
                Avg_Market_Share=("Market Share %", "mean"),
                Avg_Adoption=("Adoption %", "mean"),
            )
        )
        st.dataframe(stage_summary, use_container_width=True, hide_index=True)
        insight(
            "Introduction starts with awareness-building sales, Growth captures rapid adoption, "
            "Maturity shows a stabilized installed base, and Decline reflects replacement pressure."
        )


with tabs[2]:
    section_label("Customer Adoption Analysis")
    diffusion_models = selected_models[:6] if selected_models else model_df["iPhone Model"].tail(6).tolist()
    left, right = st.columns([1.35, 1])
    with left:
        st.plotly_chart(adoption_curve(filtered_df, diffusion_models), use_container_width=True)
    with right:
        st.plotly_chart(diffusion_segment_bar(filtered_df), use_container_width=True)

    segment_table = (
        filtered_df.groupby("Diffusion Segment", observed=False)
        .agg(
            Records=("Monthly Sales", "count"),
            Sales=("Monthly Sales", "sum"),
            Avg_Adoption=("Adoption %", "mean"),
        )
        .reset_index()
    )
    st.dataframe(segment_table, use_container_width=True, hide_index=True)
    insight(
        "The diffusion view maps cumulative adoption into Innovators, Early Adopters, Early Majority, "
        "Late Majority, and Laggards, helping explain how each model moves from niche uptake to mass adoption."
    )


with tabs[3]:
    section_label("Bass Diffusion Model")
    model_data = df[df["iPhone Model"] == analysis_model]
    bass_params = fit_bass_model(model_data)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("Innovation Coefficient (p)", f"{bass_params['p']:.4f}", "External influence")
    with c2:
        metric_card("Imitation Coefficient (q)", f"{bass_params['q']:.4f}", "Word-of-mouth influence")
    with c3:
        metric_card("Market Potential", f"{bass_params['market_potential']:.1f}M", "Estimated ceiling")
    with c4:
        metric_card("Fit Quality", f"{bass_params['r2']:.2f}", "R-squared")
    st.plotly_chart(bass_model_plot(model_data, bass_params), use_container_width=True)
    if bass_params["q"] > bass_params["p"]:
        interpretation = "Imitation is stronger than innovation, meaning adoption is mainly driven by social proof, reviews, ecosystem pull, and replacement behavior."
    else:
        interpretation = "Innovation is unusually strong, meaning adoption is more launch-led and less dependent on later peer influence."
    insight(f"Model interpretation: {interpretation}")


with tabs[4]:
    section_label("Sales Growth Analysis Modeling")
    model_data = df[df["iPhone Model"] == analysis_model]
    logistic_params = fit_logistic_growth(model_data)
    c1, c2, c3 = st.columns(3)
    with c1:
        metric_card("Logistic Capacity", f"{logistic_params['capacity']:.1f}M", "Estimated saturation")
    with c2:
        metric_card("Growth Rate", f"{logistic_params['growth_rate']:.3f}", "Curve steepness")
    with c3:
        metric_card("Peak Growth Month", f"{logistic_params['peak_growth_month']}", "Inflection point")
    left, right = st.columns([1.2, 1])
    with left:
        st.plotly_chart(logistic_growth_plot(model_data, logistic_params), use_container_width=True)
    with right:
        st.plotly_chart(sales_growth_trend(model_data), use_container_width=True)
    insight(
        "The logistic model estimates saturation and identifies the inflection point where cumulative sales "
        "move from accelerating growth to slower maturity."
    )


with tabs[5]:
    section_label("Product Lifetime Analysis")
    survival_df = survival_curve(model_df)
    median_lifetime = model_df.loc[model_df["Discontinued_Event"] == 1, "Product_Lifetime"].median()
    active_lifetime = model_df.loc[model_df["Product_Status"] == "Active", "Product_Lifetime"].mean()
    c1, c2, c3 = st.columns(3)
    with c1:
        metric_card("Median Completed Lifetime", f"{median_lifetime:.1f} mo", "Discontinued models")
    with c2:
        metric_card("Active Avg Lifetime", f"{active_lifetime:.1f} mo", "Censored observations")
    with c3:
        metric_card("Observed Models", f"{len(model_df)}", "Kaplan-Meier sample")
    st.plotly_chart(survival_plot(survival_df), use_container_width=True)
    st.dataframe(
        model_df[
            [
                "iPhone Model",
                "Launch_Date",
                "Product_Status",
                "Product_Lifetime",
                "Discontinued_Event",
                "Total_Sales",
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )
    insight(
        "Active models are treated as censored observations. The survival curve estimates the probability "
        "that an iPhone model remains commercially active beyond a given number of months."
    )


with tabs[6]:
    section_label("Relationship Analysis")
    corr = numeric_correlation(filtered_df)
    st.plotly_chart(correlation_heatmap(corr), use_container_width=True)
    left, right = st.columns(2)
    with left:
        st.plotly_chart(
            scatter_sales_market(filtered_df, "Market Share %", "Sales vs Market Share"),
            use_container_width=True,
        )
    with right:
        st.plotly_chart(
            scatter_sales_market(filtered_df, "Adoption %", "Sales vs Adoption Rate"),
            use_container_width=True,
        )
    insight(
        "Relationship Analysis helps separate volume effects from adoption and share effects, giving "
        "management a quick way to spot metrics that move together."
    )


with tabs[7]:
    section_label("Market Performance Analysis")
    best, worst = performance_tables(model_df)
    left, right = st.columns(2)
    with left:
        st.subheader("Best Performing Models")
        st.dataframe(
            best[
                [
                    "iPhone Model",
                    "Segment",
                    "Price_Tier",
                    "Performance_Score",
                    "Total_Sales",
                    "Peak_Monthly_Sales",
                    "Product_Lifetime",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )
    with right:
        st.subheader("Worst Performing Models")
        st.dataframe(
            worst[
                [
                    "iPhone Model",
                    "Segment",
                    "Price_Tier",
                    "Performance_Score",
                    "Total_Sales",
                    "Peak_Monthly_Sales",
                    "Product_Lifetime",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )
    st.plotly_chart(flagship_budget_comparison(model_df), use_container_width=True)
    recommendation = replacement_recommendation(model_df)
    c1, c2 = st.columns([0.8, 1.2])
    with c1:
        metric_card(
            "Replacement Benchmark",
            f"{recommendation['median_lifetime']:.1f} mo",
            "Median completed product life",
        )
    with c2:
        st.dataframe(recommendation["active_recommendations"], use_container_width=True, hide_index=True)
    insight(
        "Replacement timing is based on observed portfolio lifetime and active-model age, giving a practical "
        "recommendation for when a successor model should be prepared."
    )


with tabs[8]:
    section_label("Dataset Explorer")
    search = st.text_input("Search iPhone model, segment, status, or life cycle stage")
    explorer = filtered_df.copy()
    if search:
        mask = explorer.astype(str).apply(lambda col: col.str.contains(search, case=False, na=False)).any(axis=1)
        explorer = explorer[mask]

    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Rows", f"{len(explorer):,}")
    with c2:
        st.metric("Columns", f"{explorer.shape[1]}")
    with c3:
        st.metric("Sales in View", f"{explorer['Monthly Sales'].sum():.1f}M")

    st.dataframe(explorer, use_container_width=True, hide_index=True)
    st.download_button(
        "Download Filtered CSV",
        data=explorer.to_csv(index=False).encode("utf-8"),
        file_name="iphone_lifecycle_filtered_dataset.csv",
        mime="text/csv",
        use_container_width=True,
    )
