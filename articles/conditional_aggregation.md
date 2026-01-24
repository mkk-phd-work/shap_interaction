# Conditional Aggregation of Local Interactions

Focus: regime-aware aggregation methodology  
Working title: Conditional Aggregation of Local Interaction Explanations for Regime-Dependent Effects in Time Series

## 1. Introduction

### Goal

Frame aggregation as a non-neutral design choice in XAI.

### What to write

- Explain why unconditional aggregation erases sparse effects.
- Introduce conditioning on regimes as a remedy.

### How to achieve it

Use a simple intuition example (promotion on/off).

### Avoid

Do not claim optimal regime discovery.

## 2. Related Work

### Goal

Position conditional aggregation within existing XAI literature.

### What to write

- Local vs global explanations.
- Aggregation in SHAP.
- Regime-based analysis in time series.

## 3. Methodology

### 3.1 Data and Model

#### Goal

Reuse the same controlled setup as Paper 1.

#### What to write

- VARX data.
- Global forecasting model.
- Control series.

### 3.2 Local Interaction Explanations

#### Goal

Establish local interactions as primitives.

#### What to write

- Definition of local interaction values.
- Clarify temporal index.

### 3.3 Conditional Aggregation Framework

#### Goal

Introduce your methodological contribution.

#### What to write

- Formal definition of conditional aggregation.
- Example regimes (promotion, weekend).
- Comparison to unconditional aggregation.

#### What to compute

- Mean interaction under:
	- all times
	- promotion-only times

## 4. Experimental Setup

### Goal

Demonstrate controlled comparison.

### What to write

- Definition of regimes.
- Aggregation strategies.
- Metrics.

### Metrics

- Rank correlation with ground truth.
- Signal-to-noise ratio.
- False positives on control series.

## 5. Results

### Goal

Show that conditional aggregation preserves signal.

### Figures

- Interaction strength: unconditional vs conditional.
- Heatmap of recovered vs true interactions.
- Failure case of unconditional aggregation.

### What to write

Explicit comparison statements.

## 6. Discussion

### Goal

Generalize insights beyond the experiment.

### What to write

- When conditional aggregation is needed.
- Risks of regime mis-specification.
- Practitioner guidance.

## 7. Limitations and Future Work

### Goal

Preempt reviewer objections.

### What to write

- Regime definitions are manual.
- No causal claims.
- Extension to learned regimes.

## 8. Conclusion

### Goal

Deliver a clean takeaway.

### What to write

Aggregation choices shape interpretability. Conditional aggregation is necessary for sparse effects.

