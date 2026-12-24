"""Bayesian A/B/C testing decision engine using conjugate Beta-Binomial
(conversion) and Gamma-Poisson (revenue rate) posteriors, Probability of Beating
Control, Expected Loss, ROPE decisions, and sequential stopping trace.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy import stats


COLORS: dict[str, str] = {
    "Control": "#64748B",
    "Simplified_2Step": "#0D9488",
    "Social_Proof_Nudge": "#D97706",
}

CB_COLORS: dict[str, str] = {
    "Control": "#64748B",
    "Simplified_2Step": "#009E73",
    "Social_Proof_Nudge": "#E69F00",
}


class BayesianABEngine:
    """Conjugate Bayesian experimentation engine for product growth teams."""

    def __init__(
        self,
        alpha_prior: float = 1.0,
        beta_prior: float = 1.0,
        gamma_shape_prior: float = 1.0,
        gamma_rate_prior: float = 0.05,
        rope_abs_lift: float = 0.005,
        loss_stop_threshold: float = 0.0005,
        n_mc_draws: int = 80000,
        seed: int = 42,
    ) -> None:
        self.alpha_prior = alpha_prior
        self.beta_prior = beta_prior
        self.gamma_shape_prior = gamma_shape_prior
        self.gamma_rate_prior = gamma_rate_prior
        self.rope_abs_lift = rope_abs_lift
        self.loss_stop_threshold = loss_stop_threshold
        self.n_mc_draws = n_mc_draws
        self.rng = np.random.default_rng(seed)

    def analyze_posteriors(self, df: pd.DataFrame) -> tuple[dict[str, Any], dict[str, np.ndarray]]:
        """Compute Beta-Binomial conversion and Gamma-Poisson RPU posteriors."""
        variants = list(df["variant"].unique())
        conv_draws: dict[str, np.ndarray] = {}
        rev_draws: dict[str, np.ndarray] = {}
        variant_stats: dict[str, Any] = {}

        for v in variants:
            sub = df.loc[df["variant"] == v]
            n = int(len(sub))
            k = int(sub["converted"].sum())
            total_rev = float(sub["revenue_usd"].sum())

            a_post = self.alpha_prior + k
            b_post = self.beta_prior + (n - k)
            c_samples = self.rng.beta(a_post, b_post, size=self.n_mc_draws)
            conv_draws[v] = c_samples

            # Conjugate Gamma posterior for revenue-per-visitor rate (lambda_rev)
            # Poisson-like sum of revenue units per exposure: Gamma(alpha0 + sum(rev), beta0 + n)
            g_shape = self.gamma_shape_prior + total_rev
            g_rate = self.gamma_rate_prior + n
            r_samples = self.rng.gamma(shape=g_shape, scale=1.0 / g_rate, size=self.n_mc_draws)
            rev_draws[v] = r_samples

            ci_lo, ci_hi = np.percentile(c_samples, [2.5, 97.5])
            r_lo, r_hi = np.percentile(r_samples, [2.5, 97.5])
            variant_stats[v] = {
                "visitors": n,
                "conversions": k,
                "observed_conv_rate": round(k / n, 5),
                "posterior_conv_mean": round(float(a_post / (a_post + b_post)), 5),
                "conv_ci_95": [round(float(ci_lo), 5), round(float(ci_hi), 5)],
                "observed_rpv_usd": round(total_rev / n, 3),
                "posterior_rpv_mean_usd": round(float(g_shape / g_rate), 3),
                "rpv_ci_95_usd": [round(float(r_lo), 3), round(float(r_hi), 3)],
            }

        # Multi-variant Expected Loss & Probability of Being Best
        all_conv = np.column_stack([conv_draws[v] for v in variants])
        all_rev = np.column_stack([rev_draws[v] for v in variants])
        best_conv_val = np.max(all_conv, axis=1)
        best_rev_val = np.max(all_rev, axis=1)
        best_conv_idx = np.argmax(all_conv, axis=1)

        ctrl_conv = conv_draws["Control"]
        for idx, v in enumerate(variants):
            prob_best = float(np.mean(best_conv_idx == idx))
            exp_loss_conv = float(np.mean(best_conv_val - all_conv[:, idx]))
            exp_loss_rpv = float(np.mean(best_rev_val - all_rev[:, idx]))

            if v == "Control":
                prob_beat_ctrl = 0.0
                prob_in_rope = 1.0
                decision = "Baseline"
            else:
                diff = conv_draws[v] - ctrl_conv
                prob_beat_ctrl = float(np.mean(diff > 0.0))
                prob_in_rope = float(np.mean(np.abs(diff) <= self.rope_abs_lift))
                prob_meaningful_win = float(np.mean(diff > self.rope_abs_lift))
                if prob_meaningful_win >= 0.95 and exp_loss_conv <= self.loss_stop_threshold:
                    decision = "SHIP (Clear Winner)"
                elif prob_in_rope >= 0.90:
                    decision = "EQUIVALENT (Inside ROPE)"
                elif prob_beat_ctrl < 0.05:
                    decision = "REJECT (Losing)"
                else:
                    decision = "INCONCLUSIVE / KEEP TESTING"

            variant_stats[v].update({
                "prob_being_best": round(prob_best, 4),
                "prob_beat_control": round(prob_beat_ctrl, 4),
                "prob_in_rope": round(prob_in_rope, 4),
                "expected_loss_conv": round(exp_loss_conv, 6),
                "expected_loss_rpv_usd": round(exp_loss_rpv, 4),
                "decision": decision,
            })

        return variant_stats, conv_draws

    def compute_sequential_trace(self, df: pd.DataFrame) -> pd.DataFrame:
        """Trace sequential Expected Loss & P(Beat Control) across sample checkpoints
        to illustrate safe early stopping without p-hacking.
        """
        checkpoints = list(range(600, len(df) + 1, 600))
        rows: list[dict[str, Any]] = []
        variants = ["Control", "Simplified_2Step", "Social_Proof_Nudge"]
        local_rng = np.random.default_rng(123)

        for n_seen in checkpoints:
            sub = df.iloc[:n_seen]
            draws: dict[str, np.ndarray] = {}
            for v in variants:
                sv = sub.loc[sub["variant"] == v]
                k = int(sv["converted"].sum())
                n = int(len(sv))
                draws[v] = local_rng.beta(self.alpha_prior + k, self.beta_prior + (n - k), size=12000)

            best_vals = np.maximum.reduce([draws[v] for v in variants])
            for v in ["Simplified_2Step", "Social_Proof_Nudge"]:
                exp_loss = float(np.mean(best_vals - draws[v]))
                p_beat = float(np.mean(draws[v] > draws["Control"]))
                rows.append({
                    "total_visitors": n_seen,
                    "variant": v,
                    "prob_beat_control": round(p_beat, 4),
                    "expected_loss": round(exp_loss, 6),
                })

        return pd.DataFrame(rows)

    def build_posterior_plot(
        self,
        variant_stats: dict[str, Any],
        conv_draws: dict[str, np.ndarray],
        out_path: Path,
    ) -> None:
        """Plot Beta posterior conversion-rate densities & lift vs. Control."""
        fig = make_subplots(
            rows=1,
            cols=2,
            subplot_titles=(
                "Posterior Conversion Rate Distributions (Beta-Binomial)",
                "Absolute Lift vs. Control with ROPE (±0.5 pp)",
            ),
            horizontal_spacing=0.12,
        )

        x_grid = np.linspace(0.095, 0.168, 400)
        for v, st in variant_stats.items():
            a_post = self.alpha_prior + st["conversions"]
            b_post = self.beta_prior + (st["visitors"] - st["conversions"])
            y_pdf = stats.beta.pdf(x_grid, a_post, b_post)
            fig.add_trace(
                go.Scatter(
                    x=x_grid * 100.0,
                    y=y_pdf,
                    mode="lines",
                    fill="tozeroy",
                    name=f"{v} ({st['observed_conv_rate']:.2%})",
                    line=dict(color=COLORS[v], width=2.5),
                    opacity=0.65,
                ),
                row=1, col=1,
            )

        ctrl = conv_draws["Control"]
        for v in ["Simplified_2Step", "Social_Proof_Nudge"]:
            lift_pp = (conv_draws[v] - ctrl) * 100.0
            fig.add_trace(
                go.Histogram(
                    x=lift_pp,
                    name=f"{v} − Control",
                    marker_color=COLORS[v],
                    opacity=0.65,
                    nbinsx=60,
                    histnorm="probability density",
                    showlegend=False,
                ),
                row=1, col=2,
            )

        rope_pp = self.rope_abs_lift * 100.0
        fig.add_vrect(
            x0=-rope_pp, x1=rope_pp,
            fillcolor="rgba(100, 116, 139, 0.22)",
            line_width=0,
            annotation_text="ROPE",
            annotation_position="top",
            row=1, col=2,
        )
        fig.update_layout(
            title="Bayesian A/B/C Posterior Inference & ROPE Decision Analysis",
            template="plotly_white",
            barmode="overlay",
            height=490,
            legend=dict(orientation="h", yanchor="bottom", y=1.06, xanchor="right", x=1),
        )
        fig.update_xaxes(title_text="Conversion Rate (%)", row=1, col=1)
        fig.update_yaxes(title_text="Posterior Density", row=1, col=1)
        fig.update_xaxes(title_text="Absolute Lift vs. Control (percentage points)", row=1, col=2)
        fig.update_yaxes(title_text="Density", row=1, col=2)
        fig.write_html(out_path, include_plotlyjs="cdn")

    def build_sequential_loss_plot(self, trace_df: pd.DataFrame, out_path: Path) -> None:
        """Plot sequential Expected Loss trace with stopping threshold line."""
        fig = make_subplots(
            rows=1,
            cols=2,
            subplot_titles=(
                "Sequential Probability of Beating Control",
                "Sequential Expected Loss (Risk of Choosing Wrong Variant)",
            ),
            horizontal_spacing=0.12,
        )

        for v in ["Simplified_2Step", "Social_Proof_Nudge"]:
            sub = trace_df.loc[trace_df["variant"] == v]
            fig.add_trace(
                go.Scatter(
                    x=sub["total_visitors"], y=sub["prob_beat_control"] * 100.0,
                    mode="lines+markers", name=v, line=dict(color=COLORS[v], width=2.5),
                ),
                row=1, col=1,
            )
            fig.add_trace(
                go.Scatter(
                    x=sub["total_visitors"], y=sub["expected_loss"] * 100.0,
                    mode="lines+markers", name=v, line=dict(color=COLORS[v], width=2.5),
                    showlegend=False,
                ),
                row=1, col=2,
            )

        fig.add_hline(y=95.0, line_dash="dash", line_color="#0F172A", annotation_text="95% Confidence", row=1, col=1)
        fig.add_hline(
            y=self.loss_stop_threshold * 100.0, line_dash="dash", line_color="#DC2626",
            annotation_text=f"Stop Loss ({self.loss_stop_threshold:.2%})", row=1, col=2,
        )

        fig.update_layout(
            title="Safe Sequential Stopping Trace — Expected Loss Monitoring Across 12,000 Visitors",
            template="plotly_white",
            height=480,
            legend=dict(orientation="h", yanchor="bottom", y=1.06, xanchor="right", x=1),
        )
        fig.update_xaxes(title_text="Cumulative Visitors", row=1, col=1)
        fig.update_yaxes(title_text="P(Beat Control) (%)", range=[0, 105], row=1, col=1)
        fig.update_xaxes(title_text="Cumulative Visitors", row=1, col=2)
        fig.update_yaxes(title_text="Expected Loss (pp)", row=1, col=2)
        fig.write_html(out_path, include_plotlyjs="cdn")

    def save_posterior_png(
        self,
        variant_stats: dict[str, Any],
        conv_draws: dict[str, np.ndarray],
        out_path: Path,
    ) -> None:
        """Export crisp 1200x700 static PNG of Beta posteriors and ROPE lift analysis."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 7), dpi=100, facecolor="#FFFFFF")
        for ax in (ax1, ax2):
            ax.set_facecolor("#FFFFFF")
            ax.grid(color="#E2E8F0", linewidth=0.9, zorder=0)
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            ax.spines["left"].set_color("#CBD5E1")
            ax.spines["bottom"].set_color("#CBD5E1")
            ax.tick_params(colors="#475569", labelsize=9.5)

        x_grid = np.linspace(0.095, 0.168, 500)
        ordered_variants = ["Control", "Social_Proof_Nudge", "Simplified_2Step"]
        for v in ordered_variants:
            if v not in variant_stats:
                continue
            st = variant_stats[v]
            a_post = self.alpha_prior + st["conversions"]
            b_post = self.beta_prior + (st["visitors"] - st["conversions"])
            y_pdf = stats.beta.pdf(x_grid, a_post, b_post)
            label_name = v.replace("_", " ")
            ax1.fill_between(x_grid * 100.0, y_pdf, color=CB_COLORS[v], alpha=0.22, zorder=2)
            ax1.plot(
                x_grid * 100.0,
                y_pdf,
                color=CB_COLORS[v],
                linewidth=2.5,
                label=f"{label_name} ({st['observed_conv_rate']:.2%})",
                zorder=3,
            )

        ax1.set_title("Beta-Binomial Conversion Posteriors", fontsize=11.5, fontweight="bold", color="#0F172A", pad=10)
        ax1.set_xlabel("Conversion Rate (%)", fontsize=10.5, fontweight="semibold", color="#0F172A", labelpad=8)
        ax1.set_ylabel("Posterior Density", fontsize=10.5, fontweight="semibold", color="#0F172A", labelpad=8)
        ax1.set_ylim(bottom=0)

        rope_pp = self.rope_abs_lift * 100.0
        ax2.axvspan(-rope_pp, rope_pp, color="#94A3B8", alpha=0.24, zorder=1, label=f"ROPE (±{rope_pp:.1f} pp)")
        ax2.axvline(0.0, color="#475569", linestyle=":", linewidth=1.3, zorder=2)

        ctrl = conv_draws["Control"]
        max_kde_y = 0.0
        for v in ["Social_Proof_Nudge", "Simplified_2Step"]:
            lift_pp = (conv_draws[v] - ctrl) * 100.0
            kde = stats.gaussian_kde(lift_pp)
            lx = np.linspace(float(np.percentile(lift_pp, 0.1)) - 0.5, float(np.percentile(lift_pp, 99.9)) + 0.5, 400)
            ly = kde(lx)
            max_kde_y = max(max_kde_y, float(np.max(ly)))
            p_win = variant_stats[v]["prob_beat_control"]
            ax2.fill_between(lx, ly, color=CB_COLORS[v], alpha=0.24, zorder=2)
            ax2.plot(
                lx, ly, color=CB_COLORS[v], linewidth=2.5, zorder=3,
                label=f"{v.replace('_', ' ')} − Control  (P>0: {p_win:.1%})",
            )

        ax2.set_title("Absolute Lift vs. Control & ROPE", fontsize=11.5, fontweight="bold", color="#0F172A", pad=10)
        ax2.set_xlabel("Absolute Lift vs. Control (pp)", fontsize=10.5, fontweight="semibold", color="#0F172A", labelpad=8)
        ax2.set_ylabel("Posterior Density", fontsize=10.5, fontweight="semibold", color="#0F172A", labelpad=8)
        ax2.set_ylim(0, max_kde_y * 1.32)
        ax2.legend(loc="upper center", frameon=True, facecolor="#FFFFFF", edgecolor="#E2E8F0", fontsize=8.8)

        # Shared figure legend for panel 1 placed cleanly above plots
        handles1, labels1 = ax1.get_legend_handles_labels()
        fig.legend(
            handles1, labels1,
            loc="upper center", bbox_to_anchor=(0.5, 0.875),
            ncol=3, frameon=False, fontsize=10,
        )

        # Decision callout badge inside ax1 top-left area
        simp = variant_stats["Simplified_2Step"]
        fig.text(
            0.04, 0.94,
            "Bayesian A/B/C Posterior Inference & ROPE Decision Analysis",
            fontsize=16, fontweight="bold", color="#0F172A",
        )
        fig.text(
            0.04, 0.898,
            f"12,000 visitors across 3 variants  |  Simplified 2-Step: P(Beat Ctrl) = {simp['prob_beat_control']:.2%}, "
            f"Exp Loss = {simp['expected_loss_conv']*100:.4f} pp  →  {simp['decision']}",
            fontsize=10.2, color="#475569",
        )
        fig.subplots_adjust(left=0.075, right=0.965, top=0.77, bottom=0.13, wspace=0.22)
        fig.savefig(out_path, dpi=100, facecolor="#FFFFFF")
        plt.close(fig)

    def save_sequential_loss_png(
        self,
        trace_df: pd.DataFrame,
        earliest_stop_n: int,
        sample_savings_pct: float,
        out_path: Path,
    ) -> None:
        """Export crisp 1200x700 static PNG of sequential P(Beat Ctrl) and Expected Loss."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 7), dpi=100, facecolor="#FFFFFF")
        for ax in (ax1, ax2):
            ax.set_facecolor("#FFFFFF")
            ax.grid(color="#E2E8F0", linewidth=0.9, zorder=0)
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            ax.spines["left"].set_color("#CBD5E1")
            ax.spines["bottom"].set_color("#CBD5E1")
            ax.tick_params(colors="#475569", labelsize=9.5)

        for v in ["Simplified_2Step", "Social_Proof_Nudge"]:
            sub = trace_df.loc[trace_df["variant"] == v].sort_values("total_visitors")
            lbl = v.replace("_", " ")
            ax1.plot(
                sub["total_visitors"], sub["prob_beat_control"] * 100.0,
                color=CB_COLORS[v], linewidth=2.4, marker="o", markersize=5.0,
                markeredgecolor="#FFFFFF", markeredgewidth=0.7, label=lbl, zorder=3,
            )
            ax2.plot(
                sub["total_visitors"], sub["expected_loss"] * 100.0,
                color=CB_COLORS[v], linewidth=2.4, marker="o", markersize=5.0,
                markeredgecolor="#FFFFFF", markeredgewidth=0.7, label=lbl, zorder=3,
            )

        ax1.axhline(95.0, color="#0F172A", linestyle="--", linewidth=1.4, label="95% Confidence", zorder=2)
        ax1.axvline(earliest_stop_n, color="#009E73", linestyle=":", linewidth=1.6, zorder=2)
        ax1.text(
            earliest_stop_n + 260, 14,
            f"Safe Stop\nN = {earliest_stop_n:,}\n({sample_savings_pct:.0f}% saved)",
            fontsize=8.8, fontweight="semibold", color="#0F766E",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="#F0FDFA", edgecolor="#99F6E4"),
        )
        ax1.set_title("Sequential P(Beat Control)", fontsize=11.5, fontweight="bold", color="#0F172A", pad=10)
        ax1.set_xlabel("Cumulative Visitors", fontsize=10.5, fontweight="semibold", color="#0F172A", labelpad=8)
        ax1.set_ylabel("P(Beat Control) (%)", fontsize=10.5, fontweight="semibold", color="#0F172A", labelpad=8)
        ax1.set_ylim(0, 106)

        thresh_pp = self.loss_stop_threshold * 100.0
        ax2.axhline(thresh_pp, color="#D55E00", linestyle="--", linewidth=1.4, label=f"Stop Loss ({thresh_pp:.2f} pp)", zorder=2)
        ax2.axvline(earliest_stop_n, color="#009E73", linestyle=":", linewidth=1.6, zorder=2)
        ax2.set_title("Sequential Expected Loss (Risk)", fontsize=11.5, fontweight="bold", color="#0F172A", pad=10)
        ax2.set_xlabel("Cumulative Visitors", fontsize=10.5, fontweight="semibold", color="#0F172A", labelpad=8)
        ax2.set_ylabel("Expected Loss (pp)", fontsize=10.5, fontweight="semibold", color="#0F172A", labelpad=8)
        ax2.set_ylim(bottom=0)

        h1, l1 = ax1.get_legend_handles_labels()
        h2, l2 = ax2.get_legend_handles_labels()
        fig.legend(
            h1 + [h2[-1]], l1 + [l2[-1]],
            loc="upper center", bbox_to_anchor=(0.5, 0.875),
            ncol=4, frameon=False, fontsize=9.8,
        )

        fig.text(
            0.04, 0.94,
            "Safe Sequential Stopping Trace — Expected Loss Monitoring",
            fontsize=16, fontweight="bold", color="#0F172A",
        )
        fig.text(
            0.04, 0.898,
            f"Checkpoints every 600 visitors across 12,000 total  |  Earliest safe stop at N = {earliest_stop_n:,} ({sample_savings_pct:.1f}% fewer samples than fixed horizon)",
            fontsize=10.2, color="#475569",
        )
        fig.subplots_adjust(left=0.075, right=0.965, top=0.77, bottom=0.13, wspace=0.22)
        fig.savefig(out_path, dpi=100, facecolor="#FFFFFF")
        plt.close(fig)

    def run(self, data_dir: Path, outputs_dir: Path) -> dict[str, Any]:
        outputs_dir.mkdir(parents=True, exist_ok=True)
        df = pd.read_csv(data_dir / "ab_experiment_visitors.csv")

        variant_stats, conv_draws = self.analyze_posteriors(df)
        trace_df = self.compute_sequential_trace(df)
        trace_df.to_csv(outputs_dir / "sequential_stopping_trace.csv", index=False)

        # Find earliest safe stopping sample size for Simplified_2Step (with min burn-in of 1,800 visitors)
        winner_trace = trace_df.loc[
            (trace_df["variant"] == "Simplified_2Step")
            & (trace_df["total_visitors"] >= 1800)
            & (trace_df["expected_loss"] <= self.loss_stop_threshold)
            & (trace_df["prob_beat_control"] >= 0.95)
        ]
        earliest_stop_n = int(winner_trace["total_visitors"].min()) if not winner_trace.empty else int(len(df))
        sample_savings_pct = round(100.0 * (1.0 - earliest_stop_n / len(df)), 1)

        self.build_posterior_plot(variant_stats, conv_draws, outputs_dir / "bayesian_posteriors_rope.html")
        self.save_posterior_png(variant_stats, conv_draws, outputs_dir / "bayesian_posteriors_rope.png")
        self.build_sequential_loss_plot(trace_df, outputs_dir / "sequential_expected_loss.html")
        self.save_sequential_loss_png(
            trace_df, earliest_stop_n, sample_savings_pct, outputs_dir / "sequential_expected_loss.png"
        )

        summary: dict[str, Any] = {
            "total_visitors": int(len(df)),
            "rope_abs_lift_pp": round(self.rope_abs_lift * 100.0, 2),
            "loss_stop_threshold_pp": round(self.loss_stop_threshold * 100.0, 3),
            "earliest_safe_stop_visitors": earliest_stop_n,
            "early_stop_sample_savings_pct": sample_savings_pct,
            "variants": variant_stats,
        }

        (outputs_dir / "summary_metrics.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

        md_lines = [
            "# Bayesian A/B/C Testing Decision Engine — Execution Summary",
            "",
            f"- **Total Visitors:** {summary['total_visitors']:,} across 3 onboarding variants",
            f"- **Earliest Safe Early Stop (`Simplified_2Step`):** N = {earliest_stop_n:,} visitors (**{sample_savings_pct:.1f}% faster** than fixed-horizon run)",
            f"- **ROPE Band:** ±{summary['rope_abs_lift_pp']:.2f} pp | **Expected Loss Stop Threshold:** {summary['loss_stop_threshold_pp']:.3f} pp",
            "",
            "## Posterior Results & Decisions",
            "",
            "| Variant | Conv Rate | 95% CrI | RPV (USD) | P(Beat Ctrl) | Exp Loss (Conv) | Decision |",
            "|---|---:|---|---:|---:|---:|---|",
        ]
        for v, st in variant_stats.items():
            ci_str = f"[{st['conv_ci_95'][0]:.2%}, {st['conv_ci_95'][1]:.2%}]"
            md_lines.append(
                f"| {v} | {st['observed_conv_rate']:.2%} | {ci_str} | "
                f"${st['observed_rpv_usd']:.2f} | {st['prob_beat_control']:.2%} | "
                f"{st['expected_loss_conv']*100:.4f} pp | {st['decision']} |"
            )
        (outputs_dir / "summary_report.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")

        return summary


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    engine = BayesianABEngine()
    summary = engine.run(repo_root / "data", repo_root / "outputs")
    print(json.dumps({
        "earliest_safe_stop_visitors": summary["earliest_safe_stop_visitors"],
        "early_stop_sample_savings_pct": summary["early_stop_sample_savings_pct"],
        "simplified_decision": summary["variants"]["Simplified_2Step"]["decision"],
    }, indent=2))


if __name__ == "__main__":
    main()
