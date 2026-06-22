# Report Structure: iPhone Model Product Life Cycle Study

## 1. Title Page

- Project title: iPhone Model Product Life Cycle Study
- Student name, roll number, department, college, and guide name
- Academic year

## 2. Abstract

Summarize the problem, dataset, analytical techniques, dashboard modules, and key findings in 200-300 words.

## 3. Introduction

- Background of smartphone product Product Life Cycle Study
- Importance of iPhone model-wise portfolio analytics
- Product life cycle stages: Introduction, Growth, Maturity, Decline
- Role of adoption and replacement behavior in smartphone markets

## 4. Problem Statement

Companies need structured analytics to understand how models perform after launch, when adoption peaks, how long products remain active, and when replacement models should be planned.

## 5. Objectives

- Generate a realistic model-wise iPhone sales dataset
- Analyze sales trends across life cycle stages
- Study adoption using Customer Adoption Analysis
- Fit Bass diffusion and logistic growth models
- Estimate product lifetime using Product Lifetime Analysis
- Recommend replacement timing for active models
- Build a professional Streamlit analytics dashboard

## 6. Scope

The project focuses on analytical modeling and dashboard development using synthetic data. It does not claim to use official Apple internal sales data.

## 7. Methodology

### 7.1 Dataset Generation

Explain model specifications, launch dates, monthly sales simulation, cumulative sales, adoption rate, market share, product status, and lifetime fields.

### 7.2 Product Life Cycle Classification

Describe stage assignment by months since launch and planned lifetime ratio.

### 7.3 Customer Adoption Analysis

Explain adopter groups:

- Innovators: first 2.5 percent
- Early Adopters: up to 16 percent
- Early Majority: up to 50 percent
- Late Majority: up to 84 percent
- Laggards: remaining adoption

### 7.4 Bass Diffusion Model

Include formula:

```text
N(t) = m * (1 - exp(-(p + q)t)) / (1 + (q / p) * exp(-(p + q)t))
```

Where:

- p = innovation coefficient
- q = imitation coefficient
- m = market potential

### 7.5 Logistic Sales Growth Analysis

Include formula:

```text
Y(t) = K / (1 + exp(-r(t - t0)))
```

Where:

- K = saturation capacity
- r = growth rate
- t0 = inflection point or peak growth month

### 7.6 Product Lifetime Analysis

Explain product lifetime, censored active models, discontinued event, and Kaplan-Meier survival probability.

## 8. System Design

- Frontend: Streamlit dashboard
- Data handling: Pandas and NumPy
- Visualization: Plotly
- Modeling: SciPy, Scikit-learn style workflow, Lifelines
- Architecture: modular Python files under `src/`

## 9. Dashboard Implementation

Document all modules:

- Project Overview
- Product Product Life Cycle Study
- Customer Adoption Analysis
- Bass Diffusion Model
- Sales Growth Analysis Modeling
- Product Lifetime Analysis
- Relationship Analysis
- Market Performance Analysis
- Dataset Explorer

## 10. Results and Discussion

Suggested points:

- Identify the highest performing model by peak monthly sales
- Compare flagship, mainstream, and budget segments
- Explain adoption speed for selected models
- Discuss Bass p and q values
- Explain peak growth month from logistic model
- Interpret survival probability and median product lifetime

## 11. Limitations

- Synthetic dataset, not official Apple sales data
- External events such as supply chain disruptions are approximated only through noise and seasonality
- Market share is calculated within the synthetic portfolio, not the entire smartphone market

## 12. Future Enhancements

- Use real shipment data from public market research sources
- Add price elasticity analysis
- Add country-wise adoption segmentation
- Add forecasting for upcoming models
- Deploy dashboard on Streamlit Community Cloud

## 13. Conclusion

Summarize how the project demonstrates product analytics, diffusion theory, growth modeling, Product Lifetime Analysis, and dashboard design in one integrated industry-level analytics platform.

## 14. References

- Bass, F. M. (1969). A new product growth model for consumer durables.
- Kaplan, E. L., and Meier, P. (1958). Nonparametric estimation from incomplete observations.
- Streamlit, Pandas, NumPy, Plotly, SciPy, Lifelines documentation.
