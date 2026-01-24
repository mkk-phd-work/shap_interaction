# Local Interaction Explanations for Transient Cross-Series Effects

**Markdown Writing & Execution Guide** (6-page workshop paper)

---

## 0. Paper Scope (read once before writing)

### Core Claim (do not deviate)

Local interaction explanations can recover transient cross-series effects in global forecasting models when such effects are structurally suppressed by global aggregation.

### Explicit Non-Claims

- No global interaction ranking
- No causal interpretation
- No universal robustness

**Everything below must reinforce this.**

---

## 1. Introduction

### Purpose

Convince the reader that local interaction explainability is necessary, not optional, in time series forecasting with transient effects.

### What to Write

- One paragraph describing promotion-induced cannibalization
- One paragraph explaining why:
  - interactions are time-local
  - global aggregation erases them
- One paragraph identifying the gap in XAI literature
- End with 3 explicit contributions

### How to Write It

- 3–4 short paragraphs (≤500 words total)
- Use concrete language: *promotion window*, *sparse effect*, *decision time*

### Required Elements

- [ ] Mention multi-series / global forecasting models explicitly
- [ ] Mention interaction explainability, not just feature importance

---

## 2. Related Work

### Purpose

Demonstrate awareness without bloating the paper.

### What to Write

Organize into three short subsections:

1. Time series explainability
2. Feature interaction explanations
3. Global forecasting models

### How to Write It

- Each subsection: 4–5 sentences
- Focus on limitations, not summaries

### Required Elements

- [ ] Cite SHAP-based methods
- [ ] Mention that interaction explainability is rarely validated against known time-series ground truth

---

3. Methodology
## 3. Methodology

### Purpose

Establish ground truth, model fidelity, and explainability target.

### 3.1 Synthetic Data Generation

#### What to Write

VARX formulation with:

- Two interacting series (A, B)
- One non-interacting control series (C)
- Define cannibalization as negative cross-series coefficients
- Describe promotion as an exogenous binary variable

#### How to Write It

- One equation
- One explanatory paragraph

#### Required Elements

- [ ] Explicitly state: Series C has zero cross-series coefficients

### 3.2 Global Forecasting Model

#### What to Write

- Why a global tree-based model is used
- Input features:
  - lagged values
  - promotions
  - calendar effects
  - series identifier
- Brief training protocol

#### How to Write It

- One paragraph
- No hyperparameter tuning discussion

### 3.3 Local Interaction Explanations

#### What to Write

- Define local interaction value at time $t$
- Clarify that explanations are model-faithful, not causal
- State that explanations are computed for each forecast instance

#### Required Elements

- [ ] Clear definition of *local*
- [ ] No aggregation yet

---
4. Experimental Setup
Purpose

Make evaluation credible, reproducible, and limited.

What to write

Number of series and time points.

Promotion frequency and duration.
## 4. Experimental Setup

### Purpose

Make evaluation credible, reproducible, and limited.

### What to Write

- Number of series and time points
- Promotion frequency and duration
- Number of random seeds
- Evaluation restricted to promotion windows

### Metrics (only these)

1. Sign agreement with ground truth
2. Rank correlation of interaction magnitude
3. False positive rate on control series

## 5. Results

### Purpose

Demonstrate that local explanations work when they should and fail when they should.

### Figures (exactly 3)

1. **Time series + promotion indicator**
   - Purpose: show temporal sparsity

2. **Local interaction network** (single instance or short window)
   - Purpose: visualize recovered cannibalization

3. **Interaction magnitude distributions**
   - Compare:
     - interacting pair (A–B)
     - non-interacting pairs (A–C, B–C)

### How to Write It

- One paragraph per figure
- One explicit takeaway sentence per figure

---

Interpret results without overclaiming.

What to write
## 6. Discussion and Limitations

### Purpose

Interpret results without overclaiming.

### What to Write

#### Discussion

- Why global aggregation suppresses transient interactions
- When local interaction explanations are appropriate
- Practical guidance for forecasting practitioners

#### Limitations

- Synthetic data
- Model dependence
- Lack of causal guarantees

### How to Write It

- Bullet points preferred
- No new experiments

## 7. Conclusion

### Purpose

Leave the reviewer with one clear insight.

### What to Write

- Restate the core claim
- Emphasize methodological implication
- Mention conditional aggregation as future work (one sentence)

---
## 8. Reproducibility Statement (optional but recommended)

### What to Write

- Code availability
- Fixed random seeds
- Library versions

---

## Final Checklist Before Submission

- [ ] Exactly 6 pages
- [ ] Exactly 3 figures
- [ ] One interacting pair + one control series
- [ ] No global interaction claims
- [ ]