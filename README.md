# Bayesian A/B/C Testing Decision Engine

> **Live Interactive Dashboard:** [https://tanveerd1.github.io/bayesian-ab-testing-decision-engine/](https://tanveerd1.github.io/bayesian-ab-testing-decision-engine/) · **Repository:** [github.com/TanveerD1/bayesian-ab-testing-decision-engine](https://github.com/TanveerD1/bayesian-ab-testing-decision-engine)

**Conjugate Beta-Binomial & Gamma-Poisson Experimentation with Expected Loss Stopping and ROPE Decisions for Product Growth & CRO Teams**

---

## Business Problem

Frequentist p-value testing creates two expensive pathologies inside fast-moving product teams:
1. **Peeking & p-hacking:** Checking dashboards daily inflates false-positive ship rates above 20%.
2. **Decision Paralysis:** Waiting for fixed-horizon sample sizes wastes weeks of traffic when a variant is already overwhelmingly superior—or indistinguishable from noise.

Growth leaders need direct answers to executive questions: *“What is the probability Variant B beats Control, how much conversion/revenue do we risk losing if we're wrong, and can we ship safely today?”*

---

## Behavioral & Statistical Methodology

1. **Beta-Binomial Conjugate Posterior (Conversion):** Models binary onboarding conversion with exact closed-form Beta posteriors and 80,000 Monte Carlo draws per variant.
2. **Gamma-Poisson Conjugate Posterior (Revenue-per-Visitor):** Quantifies posterior uncertainty in revenue rate (USD/visitor) to guard against “conversion up, revenue down” regressions.
3. **Decision-Theoretic Rules:**
   - **Probability of Beating Control** & **Probability of Being Best**.
   - **Expected Loss** $E[\max_j \theta_j - \theta_v]$ quantifying the exact expected conversion cost of shipping the wrong variant.
   - **Region of Practical Equivalence (ROPE):** `±0.50` percentage points separating real business wins from negligible lift.
4. **Sequential Stopping Trace:** Tracks expected loss across visitor checkpoints to quantify safe early stopping without frequentist alpha-spending distortion.

---

## Simulated ROI Results

Evaluated on 12,000 visitors across `Control`, `Simplified_2Step`, and `Social_Proof_Nudge`:

- **Clear Winner Identified:** `Simplified_2Step` decisively beats Control on both conversion rate and revenue per visitor with near-zero Expected Loss.
- **Velocity Gain:** Expected-loss stopping allows the team to ship safely far earlier than the full 12,000-visitor horizon, reclaiming experiment velocity for the next roadmap sprint.
- **Noise Protection:** Correctly classifies `Social_Proof_Nudge` as marginal/inconclusive rather than letting it siphon engineering effort away from the winning flow.

*(Exact numbers are regenerated into `outputs/summary_metrics.json` and `outputs/summary_report.md`.)*

---

## Visual Results

Static publication-grade charts are exported for native GitHub rendering (interactive Plotly HTML counterparts are also available inside `outputs/`).

### Bayesian Posterior Distributions & ROPE Decision Band

![Bayesian A/B/C Posterior Inference and ROPE Decision Analysis](outputs/bayesian_posteriors_rope.png)

### Sequential Stopping Trace & Expected Loss

![Safe Sequential Stopping Trace and Expected Loss](outputs/sequential_expected_loss.png)

---

## Architecture Diagram

```mermaid
flowchart LR
    A["Experiment Visitor CSV\n(12,000 × 3 Variants)"] --> B["Beta-Binomial\nConversion Posteriors"]
    A --> C["Gamma-Poisson\nRevenue Posteriors"]
    B --> D["Expected Loss & ROPE\nDecision Engine"]
    C --> D
    A --> E["Sequential Checkpoint\nStopping Trace"]
    D --> F["bayesian_posteriors_rope.html"]
    E --> G["sequential_expected_loss.html\n& sequential_stopping_trace.csv"]
    D --> H["summary_metrics.json &\nsummary_report.md"]
```

---

## Quickstart Commands

```powershell
# 1. Install CPU-only dependencies
pip install -r requirements.txt

# 2. Generate deterministic synthetic A/B/C experiment data (seed=42)
python data/generate_synthetic_data.py

# 3. Execute Bayesian posterior and sequential stopping engine
python src/pipeline.py
```

**Generated Artifacts (`outputs/`):**
- `bayesian_posteriors_rope.html` — Posterior conversion densities and lift distribution with ROPE band.
- `sequential_expected_loss.html` — Cumulative P(Beat Control) and Expected Loss stopping curves.
- `sequential_stopping_trace.csv` — Checkpoint-level sequential decision table.
- `summary_metrics.json` & `summary_report.md` — Executive decision table and ROI summary.
