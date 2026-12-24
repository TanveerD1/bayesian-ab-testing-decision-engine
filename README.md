# Bayesian A/B/C Testing Decision Engine

[![Launch Live Interactive Dashboard](https://img.shields.io/badge/Live_Dashboard-Launch_Interactive-0284C7?style=for-the-badge)](https://tanveerd1.github.io/bayesian-ab-testing-decision-engine/)

**Portfolio Hub:** [tanveerd1.github.io](https://tanveerd1.github.io/) · **Flagship SaaS:** [BehaviorOS](https://github.com/TanveerD1/behavior-os-engine) · **Source:** [github.com/TanveerD1/bayesian-ab-testing-decision-engine](https://github.com/TanveerD1/bayesian-ab-testing-decision-engine)

### Quick-Jump Table of Contents
- [2. TL;DR Executive Summary (30-Second Read)](#2-tldr-executive-summary-30-second-read)
- [3. The Real-World Business Problem (In Plain English)](#3-the-real-world-business-problem-in-plain-english)
- [4. The Psychology Behind Human Behavior Here](#4-the-psychology-behind-human-behavior-here)
- [5. Data Science Translated (Zero-Jargon Dictionary)](#5-data-science-translated-zero-jargon-dictionary)
- [6. Step-by-Step Pipeline Walkthrough (Input → Output)](#6-step-by-step-pipeline-walkthrough-input--output)
- [7. Visual Results & "How to Read Every Chart" Guide](#7-visual-results--how-to-read-every-chart-guide)
- [8. Benchmark Results & Concrete ROI Impact](#8-benchmark-results--concrete-roi-impact)
- [9. Data Provenance, Honest Limitations & 3-Command Quickstart](#9-data-provenance-honest-limitations--3-command-quickstart)

---

## 2. TL;DR Executive Summary (30-Second Read)

- **What it is:** An executive decision engine that compares up to three product, checkout, or onboarding designs (`Control`, `Social_Proof_Nudge`, `Simplified_2Step`) and tells you—in plain percentages and dollar risk—which version to ship, which to keep testing, and when it is safe to stop early.
- **Who it is for:** CEOs, Product Managers, Growth/CRO Leaders, Fundraising Directors, and NGO Program Heads who run website, signup, or campaign experiments without wanting to decode academic p-values.
- **What goes in:** A single spreadsheet (`data/ab_experiment_visitors.csv`) with 12,000 visitor rows showing which version they saw (`variant`), whether they signed up (`converted`), and how much money they generated (`revenue_usd`).
- **What comes out:** A clear ship/hold verdict for every variant, two interactive dashboards (`docs/index.html`), two static executive charts (`outputs/*.png`), a checkpoint-by-checkpoint early-stopping table (`outputs/sequential_stopping_trace.csv`), and machine-readable decision reports (`outputs/summary_metrics.json`, `outputs/summary_report.md`).
- **Bottom-line business impact:** Identifies `Simplified_2Step` as the clear winner with **99.99% probability of beating Control** and **`+$2.49` extra revenue per visitor** (+35.3% revenue lift)—and proves you could safely stop at **1,800 visitors instead of 12,000**, reclaiming **85.0% of your testing time and traffic**.

---

## 3. The Real-World Business Problem (In Plain English)

Most companies lose money on A/B tests in two predictable ways:

1. **Stopping on a lucky streak ("dashboard peeking"):** Teams check their test chart every morning. The moment a new button looks ahead, they celebrate and launch it—only to watch sales drop back down next month. Traditional pass/fail tests break when you peek early, producing false winners more than 20% of the time.
2. **Waiting far too long when a winner is obvious:** On the flip side, rigid rules tell teams to wait until 12,000 or 50,000 people visit before making a call—even when one design is clearly crushing the others by day three. Every extra week of waiting sends thousands of real customers through an inferior experience.
3. **Ignoring revenue quality ("cheap clicks, lower cash"):** A flashy discount or pushy popup can boost signup counts while reducing average order value. Tracking only conversion rate hides revenue losses.

Executives do not want a Greek-letter statistics lecture. They want three straight answers:
1. *What are the odds Variant B actually beats our current version?*
2. *If we pick Variant B and turn out to be wrong, how much conversion or revenue do we expect to lose?*
3. *Have we collected enough evidence to stop testing today and move on to our next idea?*

This engine answers all three questions simultaneously.

---

## 4. The Psychology Behind Human Behavior Here

Why did `Simplified_2Step` decisively outperform both `Control` (`11.62%` conversion) and `Social_Proof_Nudge` (`12.75%` conversion) in this benchmark?

- **Cognitive Load & Friction Reduction (`Simplified_2Step`):** Every extra form field, optional dropdown, or redundant confirmation screen taxes working memory. When visitors hit friction during onboarding, they abandon—even if they want the product. Cutting steps reduces decision fatigue and directly lifts both completion rates (`14.44%`) and customer willingness to pay (`$9.54` vs. `$7.05` revenue per visitor).
- **Social Proof Saturation (`Social_Proof_Nudge`):** Adding testimonials or "1,200 people joined today" badges triggers conformity and reduces uncertainty for hesitant visitors, producing a modest bump over Control (`+1.13` percentage points). However, when the underlying form still feels cumbersome, social reassurance alone cannot overcome friction—creating a marginal lift that overlaps with noise.
- **Human Bias Inside the Experimentation Team (Loss Aversion & Confirmation Bias):** Product teams naturally fall in love with their own redesigns and over-interpret noisy early spikes. By quantifying exact downside risk (`Expected Loss`) and setting a minimum meaningful improvement floor (`ROPE`), this system replaces gut feelings with calm, pre-agreed decision rules.

---

## 5. Data Science Translated (Zero-Jargon Dictionary)

**Everyday Analogy:** Imagine taste-testing three coffee recipes at a café. A traditional test keeps serving mediocre coffee for a full month just to hit a rigid customer count before announcing a winner. This Bayesian engine acts like a sharp head barista who updates their confidence after *every* tray of cups served, measures both how many people finish the cup (conversion) and how much they tip (revenue), ignores tiny taste differences customers wouldn't actually notice (`ROPE`), and calls off the test the moment switching early carries almost zero risk of picking the wrong recipe (`Expected Loss`).

| Technical Term | Plain-English Meaning | Why It Matters Financially |
| :--- | :--- | :--- |
| **Beta-Binomial Conjugate Posterior** | A fast, exact way to turn raw signup counts (e.g., 578 signups out of 4,004 visitors) into a bell-shaped range of plausible true signup rates. | Gives honest best-case, average, and worst-case conversion estimates instead of pretending one noisy number is exact. |
| **Gamma-Poisson Conjugate Posterior** | The same fast, exact math applied to revenue per visitor rather than yes/no signups. | Prevents "vanity wins" where signups go up but average customer spending goes down. |
| **95% Credible Interval (95% CrI)** | The range that holds a variant's true performance with 95% probability (e.g., `[13.38%, 15.56%]`). | Tells finance teams the realistic floor and ceiling before forecasting quarterly revenue. |
| **P(Beat Control) & P(Being Best)** | Direct odds that a new design beats the existing version, or beats *every* version tested. | Replaces confusing p-values with plain odds executives already understand (e.g., `99.99%` sure). |
| **ROPE (±0.50 pp)** | *Region of Practical Equivalence* — a "too small to bother" zone around zero lift. | Stops teams from spending engineering money to ship tiny, barely measurable changes that don't move revenue. |
| **Expected Loss (Risk Ceiling `0.05 pp`)** | The average conversion or revenue you give up if you pick a variant that secretly turns out not to be the best. | Turns statistics into a clear insurance price: you ship only when the worst-case mistake costs practically nothing (`0.0037 pp`). |
| **Sequential Stopping Trace** | Checking the test at steady visitor milestones (every 600 visitors) using Expected Loss instead of p-values. | Lets you stop winning tests at `N = 1,800` instead of `N = 12,000`—freeing 85.0% of your traffic for the next growth experiment. |

---

## 6. Step-by-Step Pipeline Walkthrough (Input → Output)

```mermaid
flowchart LR
    A["Input CSV<br/>ab_experiment_visitors.csv<br/>(12,000 rows × 6 cols)"] --> B["Conversion Engine<br/>Beta-Binomial<br/>80,000 draws/variant"]
    A --> C["Revenue Engine<br/>Gamma-Poisson<br/>USD per visitor"]
    B --> D["Decision Engine<br/>P(Beat Ctrl), ROPE ±0.50 pp,<br/>Expected Loss ≤ 0.05 pp"]
    C --> D
    A --> E["Early-Stop Monitor<br/>Checkpoints every 600 visitors<br/>(600 → 12,000)"]
    D --> F["Visuals & Reports<br/>outputs/*.png, *.html,<br/>summary_metrics.json & .md"]
    E --> G["Stopping Table<br/>sequential_stopping_trace.csv<br/>& sequential_expected_loss.png"]
```

1. **Step 1 — Ingest Experiment Data (`data/ab_experiment_visitors.csv`):** Reads 12,000 simulated visitor records with 6 columns:
   - `visitor_id` — Unique visitor identifier (e.g., `VIS_000001`).
   - `day` — Day the visitor arrived in the experiment.
   - `device` — Device category (e.g., `Desktop`, mobile).
   - `variant` — Which experience they saw: `Control`, `Social_Proof_Nudge`, or `Simplified_2Step`.
   - `converted` — `1` if they completed onboarding/signup, `0` if they left.
   - `revenue_usd` — Dollar revenue generated by that visitor (`0.0` if no conversion).
2. **Step 2 — Update Conversion Confidence (Beta-Binomial):** Tallies visitors and conversions per variant and runs 80,000 random draws per variant to build smooth probability curves for each design's true conversion rate.
3. **Step 3 — Update Revenue Confidence (Gamma-Poisson):** Evaluates `revenue_usd` per visitor to verify that any conversion winner also generates more actual cash—not just more low-value signups.
4. **Step 4 — Score Business Decisions (ROPE & Expected Loss):** Computes `P(Being Best)`, `P(Beat Control)`, `P(in ROPE)` (`±0.50 pp`), and exact downside risk (`Expected Loss` in both conversion percentage points and USD per visitor). Assigns each variant a plain verdict (`SHIP (Clear Winner)`, `INCONCLUSIVE / KEEP TESTING`, or `Baseline`).
5. **Step 5 — Rewind and Test Early Stopping:** Replays the experiment in steps of 600 visitors (`600, 1200, 1800, ..., 12000`) to find the very first milestone where a challenger hits both high confidence and Expected Loss below `0.05 pp`.
6. **Step 6 — Export Executive Deliverables (`outputs/`):**
   - `outputs/bayesian_posteriors_rope.png` & `.html` — Static and interactive conversion & lift charts.
   - `outputs/sequential_expected_loss.png` & `.html` — Static and interactive early-stopping monitor charts.
   - `outputs/sequential_stopping_trace.csv` — Checkpoint-level table of confidence and expected loss every 600 visitors.
   - `outputs/summary_metrics.json` — Complete exact numbers powering the web dashboard.
   - `outputs/summary_report.md` — One-page Markdown decision summary.

---

## 7. Visual Results & "How to Read Every Chart" Guide

### Chart 1: Bayesian Posterior Distributions & ROPE Decision Band

![Bayesian A/B/C Posterior Inference and ROPE Decision Analysis](outputs/bayesian_posteriors_rope.png)

- **X-Axis & Y-Axis (In Plain Words):**
  - *Left panel:* **Horizontal axis** = possible true conversion rate (`%` of visitors who sign up, from ~9.5% to 17%). **Vertical axis** = how likely that rate is given the data (higher peak = more plausible).
  - *Right panel:* **Horizontal axis** = extra conversion gained *compared to Control* in percentage points (`-2 pp` means worse than Control; `+3 pp` means 3 extra signups per 100 visitors). **Vertical axis** = likelihood of that lift.
- **What to Look For:**
  - *Colors:* **Slate gray** = `Control` (`11.62%`), **Amber/gold** = `Social_Proof_Nudge` (`12.75%`), **Teal/green** = `Simplified_2Step` (`14.44%`).
  - *Left panel separation:* When bell curves sit far apart with almost no overlap, the difference is real. Notice the **green curve** sits cleanly to the right of both gray and gold.
  - *Right panel vertical gray band (`ROPE ±0.5 pp`) & dotted line at `0`:* Anything inside the light gray strip is practically a tie. The **green curve** sits completely to the right of the gray band (`P>0: 100.0%`, `P(in ROPE) = 0.12%`). Meanwhile, a large slice of the **gold curve** spills into the gray band and left of zero (`P(in ROPE) = 18.47%`).
- **Business Decision Rule:**
  - **Green-curve pattern (entirely past the right edge of the gray band):** **Ship it immediately.** Roll out `Simplified_2Step` to 100% of users.
  - **Gold-curve pattern (overlapping the gray band or zero line):** **Do not ship yet.** Either keep collecting data if the upside matters, or pause it so engineering focuses on bigger wins.

---

### Chart 2: Sequential Stopping Trace & Expected Loss

![Safe Sequential Stopping Trace and Expected Loss](outputs/sequential_expected_loss.png)

- **X-Axis & Y-Axis (In Plain Words):**
  - *Left panel:* **Horizontal axis** = total visitors tested so far (`600` up to `12,000`). **Vertical axis** = probability (%) that the variant beats Control at that moment.
  - *Right panel:* **Horizontal axis** = total visitors tested so far. **Vertical axis** = Expected Loss in percentage points (the downside risk if you stop right now and pick that variant).
- **What to Look For:**
  - *Colors & threshold lines:* **Teal/green line** = `Simplified_2Step`; **Amber/gold line** = `Social_Proof_Nudge`. On the left panel, the **black dashed line** marks `95% Confidence`. On the right panel, the **orange dashed line** near the floor marks the **`0.05 pp` Stop Loss ceiling**.
  - *Vertical green dotted line (`Safe Stop N = 1,800`):* At just **1,800 visitors**, the green line is already pinned near `100%` (`99.78%` exact) and its Expected Loss (`0.0034 pp`) drops cleanly below the `0.05 pp` floor—saving **85% of the remaining test**.
  - *Amber curve behavior:* Notice how `Social_Proof_Nudge` whipsaws wildly between ~48% and ~96% confidence, and its risk (`1.68 pp` at the end) never gets anywhere close to the `0.05 pp` floor.
- **Business Decision Rule:**
  - **Stop and ship** the first time a variant stays above the **95% black line (left)** AND drops below the **0.05 pp orange floor (right)** after your minimum business cycle (recommended: at least 1–2 full weeks to avoid weekday/weekend bias).
  - **Kill or pause** any variant whose risk curve plateaus well above `0.05 pp` like the gold line—it is wasting traffic that could test your next hypothesis.

---

## 8. Benchmark Results & Concrete ROI Impact

All metrics below come directly from `outputs/summary_metrics.json` (`12,000` visitors; `ROPE = ±0.50 pp`; `Expected Loss ceiling = 0.05 pp`).

| Variant | Visitors | Conversions | Conversion Rate (95% CrI) | Revenue / Visitor (95% CrI) | P(Beat Control) | P(Being Best) | Expected Loss (Conv / RPV) | Verdict |
| :--- | ---: | ---: | :---: | :---: | ---: | ---: | :---: | :--- |
| **`Simplified_2Step`** | 4,004 | 578 | **14.44%** `[13.38%, 15.56%]` | **`$9.54`** `[$9.44, $9.63]` | **99.99%** | **98.58%** | **0.0037 pp / `$0.00`** | **SHIP (Clear Winner)** |
| `Social_Proof_Nudge` | 3,953 | 504 | 12.75% `[11.75%, 13.82%]` | `$8.23` `[$8.14, $8.32]` | 93.78% | 1.41% | 1.6842 pp / `$1.31` | INCONCLUSIVE / KEEP TESTING |
| `Control` | 4,043 | 470 | 11.62% `[10.67%, 12.65%]` | `$7.05` `[$6.96, $7.13]` | — | 0.01% | 2.8083 pp / `$2.49` | Baseline |

### Translating These Numbers Into Business Value
- **Immediate Revenue Lift:** Switching from `Control` (`$7.046/visitor`) to `Simplified_2Step` (`$9.536/visitor`) adds **`+$2.49` per visitor (+35.3%)**. Applied to a modest site with **100,000 monthly visitors**, that represents **`+$249,000/month`** in projected incremental revenue (illustrative scaling from benchmark unit economics).
- **Conversion Lift Without Revenue Dilution:** Conversions rise by **`+2.81` percentage points** (`14.436%` vs. `11.625%`, a **+24.2% relative gain**), while revenue per visitor climbs even faster (+35.3%)—confirming higher-quality signups, not discounted noise.
- **Testing Velocity & Cost Savings:** Early-loss stopping calls `Simplified_2Step` safe at **`N = 1,800` visitors** instead of waiting for all `12,000`—an **85.0% reduction in sample required** (`10,200` visitors spared from weaker designs). In real terms, teams run up to 6× more experiments per quarter with the same website traffic.
- **Error Reduction:** Prevents two costly mistakes—shipping `Social_Proof_Nudge` prematurely (`1.68 pp` risk, `18.47%` probability of being no better than noise) and holding onto `Control` (which loses `$2.49` per visitor in expected opportunity cost).

---

## 9. Data Provenance, Honest Limitations & 3-Command Quickstart

### Data Provenance
- All results in this repository come from a **deterministic synthetic A/B/C experiment** generated by `data/generate_synthetic_data.py` using **`seed=42`** (`12,000` simulated visitors across 3 variants). No live customer data, personally identifiable information, or proprietary revenue logs are included.

### Honest Statistical Assumptions & Limitations
1. **Steady User Behavior (Stationarity & Independence):** The Beta-Binomial and Gamma-Poisson formulas assume each visitor arrives independently and behaves consistently over time. Real-world novelty effects, weekend traffic swings, or marketing campaigns can temporarily skew early results.
2. **Simplified Revenue Math:** Using Gamma-Poisson for revenue-per-visitor is fast and clean for smooth spend, but it understates risk when a few enterprise orders dwarf typical purchases (heavy-tailed revenue). High-ticket B2B products should pair this with bootstrap or log-normal revenue intervals.
3. **Customizing Risk Tolerances:** The `±0.50 pp` ROPE band and `0.05 pp` Expected Loss ceiling are sensible benchmark defaults—not universal laws. Teams should tie them directly to baseline conversion rate, traffic volume, and profit margins.
4. **Minimum Burn-In Still Matters:** Even though Expected Loss handles monitoring far better than naive p-value peeking, stopping after one lucky afternoon ignores day-of-week habits. In production, enforce a **minimum 1–2 full weekly cycles** plus automated **Sample Ratio Mismatch (SRM)** checks before automating a ship decision.
5. **Guardrail Metrics Required:** Before launching live, monitor operational guardrails (page speed, error rates, refund/churn rate) alongside conversion and revenue, and validate your chosen thresholds on historical A/A (no-change) tests.

### 3-Command Quickstart

```powershell
# 1. Install CPU-only dependencies
pip install -r requirements.txt

# 2. Generate deterministic synthetic A/B/C experiment data (seed=42)
python data/generate_synthetic_data.py

# 3. Run the Bayesian decision engine and regenerate all charts & reports
python src/pipeline.py
```

---

*Built by [TanveerD1](https://github.com/TanveerD1) · Quantitative Behavioral Scientist & Psychometric Data Engineer (SFU B.A. Psych · USIU-Africa B.Sc. Data Science)*
