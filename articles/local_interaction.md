# Local Interaction Explanations

Focus: transient, instance-level interaction effects

Working title: Local Interaction Explanations for Transient Cross-Series Effects in Global Forecasting Models

## 1. Introduction

### Goal

- Convince the reader that local interaction explanations are necessary for certain time series phenomena and that global summaries are structurally misaligned.

### Motivation

- Example: promotion-induced cannibalization.

### Key properties to explain

- Transient: occurs only near specific events.
- Contextual: depends on local state and covariates.
- Invisible under global averaging: signal cancels out when aggregated.

### Gap

- Interaction XAI is rarely validated against known time-series ground truth.

### What to show

- A motivating plot: demand of two products and a promotion indicator.

### Writing notes

- One sentence per idea.
- Explicitly state that absence of global signal is expected.

### Avoid

- Claiming global discovery.
- Over-generalizing beyond promotions.

## 2. Related work

### Goal

- Position this work at the intersection of time series forecasting and interaction explainability.

### Coverage (brief)

- SHAP in time series.
- Interaction explanations (SHAP interaction, SHAP-IQ).
- Global vs local explanations.
- Note scarcity of validation against known interactions.

### How to write

- 3–4 short paragraphs, 8–10 citations maximum.

### Avoid

- Long surveys and unrelated causal inference literature.

## 3. Methodology

### 3.1 Synthetic data generation

#### Goal

- Define ground-truth interactions unambiguously.

#### Data model

- VARX-style equations with explicit cross-series coefficients.
- Cannibalization defined by negative cross-series coefficients between promoted and impacted series.
- Introduce a control series with zero cross-effects.

#### What to compute

- Fixed interaction strength for series A–B.
- Zero interaction for control series C.

#### Avoid

- Multiple interaction regimes or unnecessary complex dynamics.

### 3.2 Global forecasting model

#### Goal

- Use a realistic, non-trivial global model to show feasibility (not to tune for optimality).

#### Model and features

- Global LightGBM over all series.
- Feature set: lags, promotion indicators, calendar features, series ID (as categorical).
- Training protocol with fixed hyperparameters and seed control.

#### Emphasis

- Emphasize model fidelity and reproducibility, not hyperparameter optimization.

### 3.3 Local interaction explanations

#### Goal

- Define precisely what a local interaction is and how it is measured.

#### Notation and measurement

- Notation for local SHAP interaction at time t.
- Explanations are model-faithful (attribute contribution to the model prediction).
- Compute interaction values at each prediction time (especially during promotion windows).

#### Avoid

- Claiming causal meaning.
- Discussing global aggregation in this section.

## 4. Experimental setup

### Goal

- Make the experiment reproducible and narrowly scoped.

### Design parameters

- Number of series.
- Promotion frequency and treatment schedule.
- Number of random seeds.
- Evaluation windows: focus analysis on promotion times.

### Metrics

- Sign agreement with ground truth.
- Rank correlation of interaction magnitude.
- False positive rate on the control series.

### Protocol

- Compute metrics only during promotion periods and average results over seeds.

## 5. Results

### Goal

- Demonstrate that local explanations recover true interactions when present and remain low for controls.

### Figures (suggested)

- Local interaction network at promotion time (graph visualization).
- Interaction magnitude distributions: true vs control.
- Time-localized explanation example showing signals before/during/after promotion.

### Reporting

- Provide one concise takeaway sentence per figure.
- Avoid dense tables and overplotting.

## 6. Discussion and limitations

### Goal

- Interpret results honestly and give guidance for practitioners.

### Points

- Why global aggregation fails for transient interactions.
- When local interaction explanations are appropriate.
- Limitations: synthetic data, model dependence, and scope of scenarios tested.

### Presentation

- Use bullet points and do not present new experimental results.

## 7. Conclusion

- Restate the necessity of local interaction analysis for transient, conditional effects.
- Suggest conditional aggregation as a direction for future work.
