# iPhone Model Product Life Cycle Study

A complete final-year BCA analytics project built with Python and Streamlit. The dashboard studies the product life cycle of multiple iPhone models using synthetic model-wise sales data, adoption curves, Bass Customer Adoption Analysis, logistic growth modeling, Product Lifetime Analysis, and Market Performance Analysis.

## Project Objective

Study the complete product life cycle of different iPhone models across Introduction, Growth, Maturity, and Decline stages. The project demonstrates how product analytics can combine time-series sales, adoption behavior, diffusion theory, growth modeling, and Product Lifetime Analysis for portfolio decision-making.

## Folder Structure

```text
iphone_model_life_cycle_analysis/
  app.py
  requirements.txt
  README.md
  .streamlit/
    config.toml
  data/
    generate_dataset.py
    iphone_lifecycle_synthetic.csv
  report/
    report_structure.md
  src/
    __init__.py
    analytics.py
    charts.py
    config.py
    data_loader.py
    ui.py
```

## Dataset Fields

- iPhone Model
- Launch Date
- Date, Month, Year
- Months Since Launch
- Monthly Sales
- Cumulative Sales
- Market Share
- Adoption Rate
- Product Status
- Product Lifetime
- Lifecycle Stage
- Segment, Price Tier, Is Flagship
- Discontinued Event and End Date for Product Lifetime Analysis

The sales figures are realistic synthetic values in million units. They are created for academic analysis and should not be treated as official Apple sales data.

## Dashboard Modules

1. Project Overview: KPI cards, total models, active models, average product lifetime, peak sales model, stage sales view.
2. Product Product Life Cycle Study: stage-wise analysis and interactive life cycle curve.
3. Customer Adoption Analysis: adoption curve and adopter category split.
4. Bass Diffusion Model: innovation coefficient, imitation coefficient, predicted adoption curve, interpretation.
5. Sales Growth Analysis Modeling: logistic Sales Growth Analysis, sales growth trend, peak growth month.
6. Product Lifetime Analysis: product survival probability, lifetime estimation, Kaplan-Meier curve.
7. Relationship Analysis: heatmap, sales vs market share, sales vs adoption rate.
8. Market Performance Analysis: best/worst models, flagship vs budget comparison, replacement timing recommendation.
9. Dataset Explorer: search, filters, and CSV download.

## How to Run

```bash
pip install -r requirements.txt
python data/generate_dataset.py
streamlit run app.py
```

## Suggested Viva Explanation

This project uses a synthetic dataset to represent the commercial life of iPhone models. Each model starts with an introduction period, moves into faster growth, stabilizes during maturity, and eventually enters decline. Bass diffusion separates innovation-driven adoption from imitation-driven adoption. Logistic growth estimates market saturation and peak growth timing. Product Lifetime Analysis estimates how long products remain active in the portfolio. Market Performance Analysis combines these outputs into replacement timing recommendations.
