"""Deterministic synthetic generator for a 12,000-visitor multi-variant
onboarding A/B/C experiment with conversion and revenue-per-user outcomes.
"""

from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd


def generate_experiment_data(n_visitors: int = 12000, seed: int = 42) -> pd.DataFrame:
    """Generate sequential visitor-level experiment logs across 3 variants."""
    rng = np.random.default_rng(seed)
    np.random.seed(seed)

    variants = ["Control", "Simplified_2Step", "Social_Proof_Nudge"]
    assigned = rng.choice(variants, size=n_visitors, p=[1 / 3, 1 / 3, 1 / 3])

    # True conversion rates and mean revenue per converter (USD)
    # Simplified_2Step is a clear winner on both conversion and ARPU
    # Social_Proof_Nudge produces a marginal lift inside/near ROPE
    true_conv = {
        "Control": 0.118,
        "Simplified_2Step": 0.146,
        "Social_Proof_Nudge": 0.123,
    }
    true_rev_mean = {
        "Control": 62.0,
        "Simplified_2Step": 66.5,
        "Social_Proof_Nudge": 62.5,
    }

    converted = np.array([rng.binomial(1, true_conv[v]) for v in assigned], dtype=int)
    revenue_usd = np.zeros(n_visitors, dtype=float)
    for idx in range(n_visitors):
        if converted[idx] == 1:
            mean_r = true_rev_mean[assigned[idx]]
            # Gamma distribution for positive right-skewed order revenue
            shape_k = 4.0
            scale_theta = mean_r / shape_k
            revenue_usd[idx] = round(float(rng.gamma(shape=shape_k, scale=scale_theta)), 2)

    device = rng.choice(["Mobile", "Desktop"], size=n_visitors, p=[0.62, 0.38])
    day = np.clip(np.ceil(np.arange(1, n_visitors + 1) / (n_visitors / 30.0)), 1, 30).astype(int)

    return pd.DataFrame({
        "visitor_id": [f"VIS_{i:06d}" for i in range(1, n_visitors + 1)],
        "day": day,
        "device": device,
        "variant": assigned,
        "converted": converted,
        "revenue_usd": revenue_usd,
    })


def main() -> None:
    data_dir = Path(__file__).resolve().parent
    data_dir.mkdir(parents=True, exist_ok=True)

    df = generate_experiment_data(n_visitors=12000, seed=42)
    out_path = data_dir / "ab_experiment_visitors.csv"
    df.to_csv(out_path, index=False)

    print(f"Saved {len(df):,} experiment visitors to {out_path}")
    print(df.groupby("variant")[["converted", "revenue_usd"]].mean().to_string())


if __name__ == "__main__":
    main()
