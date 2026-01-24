# KR 2026 — KR Meets Machine Learning & Explanation  
## Paper Ideas Based on Time-Series Interaction Explainability

This document contains a curated set of paper ideas suitable for the  
**KR 2026 Workshop: KR Meets Machine Learning and Explanation**.

For each idea, we provide:
- a **250–300 word abstract** suitable for the **Feb 12 title + abstract deadline**
- a **concise 1-page execution plan** to enable implementation and writing by **Feb 19**

All ideas emphasize:
- symbolic knowledge integration
- principled explainability
- exploratory and KR-aligned contributions
- realistic workshop-level claims

---

## Idea 1 — Knowledge-Constrained SHAP-IQ for Time-Series Interactions

### Abstract

Understanding interaction effects in time-series forecasting models is critical in scientific and decision-support settings, where explanations must align with established domain knowledge. While SHAP-IQ provides principled local interaction attributions for complex machine learning models, it does not account for prior knowledge about which interactions are plausible or meaningful. This can lead to explanations that are faithful to the model but difficult to interpret or scientifically misleading.

In this work, we investigate how symbolic knowledge constraints can be integrated into the interpretation of local SHAP-IQ interaction explanations for global time-series forecasting models. We focus on transient cross-series effects, such as promotion-induced cannibalization, which are known to be sparse and event-dependent. Domain knowledge is encoded using lightweight symbolic constraints, including ontological relationships between entities and temporal interaction rules.

Using synthetic multivariate time-series data generated from controlled VARX processes with known interaction mechanisms, we analyze how knowledge-constrained post-processing of SHAP-IQ explanations affects the precision and interpretability of identified interactions. We compare unconstrained and constrained explanations in terms of false positive interaction rates, consistency with known interaction structures, and robustness across random seeds.

Our results suggest that incorporating symbolic knowledge can reduce spurious interaction attributions while preserving the ability of local explanations to reflect genuine interaction mechanisms during relevant regimes. We position this approach as a step toward knowledge-aware explanation pipelines that combine the fidelity of model-based explainability with the interpretability requirements of scientific analysis.

### Implementation Plan (1 page)

**Algorithm**
1. Generate synthetic VARX multivariate time series with known interaction structure
2. Train a global LightGBM forecasting model
3. Compute local SHAP-IQ (TreeSHAP-IQ) interaction values at selected time points
4. Define symbolic constraints (interaction whitelist/blacklist, temporal rules)
5. Filter or reweight interaction explanations based on constraint satisfaction
6. Compare constrained vs unconstrained explanations

**Evaluation Matrix**

| Aspect | Metric |
|------|-------|
| Interaction validity | Precision / false positive rate |
| Faithfulness | Correlation with unconstrained SHAP-IQ |
| Robustness | Variance across random seeds |
| Interpretability | Interaction sparsity, qualitative clarity |

**Figures**
1. Synthetic VARX interaction structure
2. Local interaction graphs before and after constraint application
3. Quantitative comparison of false positives

---

## Idea 2 — Symbolic Regime Detection for Conditional Aggregation of Local Interactions

### Abstract

Interaction effects in time-series models are often regime-specific, emerging only under particular conditions such as promotions, holidays, or interventions. Standard global aggregation of interaction explanations tends to obscure these effects by averaging over heterogeneous regimes. In this paper, we explore a knowledge-driven approach to preserve regime-specific interaction signals by conditioning aggregation on symbolic regime definitions.

We propose a framework in which regimes are defined using symbolic rules over observed covariates (e.g., promotion indicators or calendar events). These regime definitions are used to condition the aggregation of local SHAP-IQ interaction explanations computed from a global forecasting model. Instead of aggregating interaction attributions across all time points, we aggregate only within knowledge-defined regimes.

Using synthetic VARX data with known regime-dependent interaction mechanisms, we evaluate whether symbolic regime conditioning improves the recovery of interaction patterns compared to naive global aggregation. We analyze interaction rank stability, signal-to-noise ratios, and alignment with known ground-truth interactions.

Our findings indicate that regime-conditioned aggregation better preserves transient interaction effects and provides explanations that are more consistent with known system behavior. This work highlights how symbolic knowledge can guide the interpretation of model explanations in time-series analysis, bridging machine learning explainability with knowledge representation for scientific reasoning.

### Implementation Plan

**Algorithm**
1. Define symbolic regime rules (e.g., promotion == 1)
2. Train global forecasting model
3. Compute local SHAP-IQ interactions at all time points
4. Aggregate interactions per regime
5. Compare with unconditional global aggregation

**Evaluation Matrix**

| Aspect | Metric |
|------|-------|
| Interaction recovery | Rank correlation vs ground truth |
| Signal preservation | Effect size during regime |
| Noise | Off-regime interaction mass |

**Figures**
1. Time series annotated with regimes
2. Global vs regime-conditioned aggregation plots
3. Rank recovery comparison

---

## Idea 3 — Symbolic Surrogates for Explaining Cross-Series Interaction Effects

### Abstract

Local explanation methods such as SHAP-IQ provide detailed interaction attributions but often lack a symbolic structure suitable for human reasoning and downstream knowledge integration. To address this gap, we explore the use of symbolic surrogate models to approximate local interaction behavior of complex time-series forecasting models.

We propose a pipeline in which local SHAP-IQ interaction explanations are used to identify time points with strong cross-series effects. For these subsets, symbolic surrogate models—such as decision rules or logical clauses—are trained to approximate the behavior of the original model in interaction-relevant regions.

We evaluate this approach on synthetic VARX data with known interaction mechanisms. Surrogates are assessed in terms of fidelity, complexity, and alignment with ground-truth interaction structures. Results indicate that symbolic surrogates can capture essential interaction behavior while providing explanations that are more concise and amenable to reasoning.

### Implementation Plan

**Algorithm**
1. Train global forecasting model
2. Identify high-interaction instances via SHAP-IQ
3. Extract local datasets
4. Train symbolic surrogate models
5. Evaluate fidelity and complexity

**Evaluation Matrix**

| Aspect | Metric |
|------|-------|
| Fidelity | Local prediction accuracy |
| Complexity | Rule count / depth |
| Alignment | Match to ground truth |

**Figures**
1. Instance selection via interaction strength
2. Example symbolic rules
3. Fidelity–complexity trade-off

---

## Idea 4 — Causal Knowledge Graphs for Calibrating Interaction Explanations

### Abstract

Interaction explanations produced by machine learning models often conflate causal and non-causal dependencies. We investigate the use of causal knowledge graphs (KGs) to calibrate local SHAP-IQ interaction explanations.

We assume access to a lightweight causal KG encoding domain knowledge about permissible relationships. Local SHAP-IQ interactions are evaluated against this KG to identify plausible and implausible interactions. Using synthetic data with known causal structure, we analyze whether KG-based calibration improves interaction precision.

### Implementation Plan

**Algorithm**
1. Define causal KG
2. Compute local SHAP-IQ interactions
3. Match interactions against KG edges
4. Rank explanations by plausibility

**Figures**
1. KG schema
2. Interaction graph with KG overlay
3. Precision improvement plot

---

## Idea 5 — Learning Symbolic Abstractions from Interaction Patterns

### Abstract

We explore how recurring local interaction patterns can be abstracted into symbolic rules that represent higher-level system behaviors. Local SHAP-IQ interaction graphs are clustered, and symbolic abstractions are induced from recurring motifs.

### Implementation Plan

**Algorithm**
1. Compute local interactions
2. Cluster interaction graphs
3. Induce symbolic rules
4. Validate abstractions

**Figures**
1. Interaction motifs
2. Rule induction pipeline
3. Complexity reduction analysis

---

## Idea 6 — Interactive KR-Backed Explanation Interface (Demo)

### Abstract

We present an interactive explanation interface combining SHAP-IQ interaction explanations with editable symbolic knowledge constraints, enabling human-in-the-loop explanation refinement.

### Implementation Plan

**System**
- Backend: LightGBM + SHAP-IQ
- Symbolic rule editor
- Real-time explanation filtering

**Figures**
1. System architecture
2. Interface screenshots

---

## Idea 7 — KR-Aware Evaluation Metrics for Interaction Explanations

### Abstract

We propose KR-aware evaluation metrics for interaction explanations, measuring not only faithfulness but also consistency with symbolic knowledge and regimes.

### Implementation Plan

**Metrics**
- Faithfulness
- Plausibility
- Sensitivity

**Figures**
1. Benchmark overview
2. Metric comparison table

---

## Idea 8 — KR-Constrained Natural Language Explanations of Interactions

### Abstract

We explore constraining natural language explanations of SHAP-IQ interactions using symbolic knowledge to improve consistency and reliability.

### Implementation Plan

**Algorithm**
1. Encode interactions + KR
2. Generate constrained explanations
3. Check consistency

**Figures**
1. Prompt structure
2. Example explanations

---

## Next Steps

Select **1–2 ideas** to finalize.  
For selected ideas, the next steps are:
- submission-ready abstract refinement
- KR-compliant title selection
- LaTeX outline generation
- experiment prioritization for Feb 19 deadline
