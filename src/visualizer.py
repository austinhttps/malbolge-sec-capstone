"""Publication-ready matplotlib chart generator for experimental results."""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT_DIR = Path(__file__).resolve().parent.parent
CHARTS_DIR = ROOT_DIR / "results" / "charts"

PALETTE = {
    "malbolge": "#7c3aed",      # violet
    "standard_code": "#2563eb", # blue
    "high_entropy": "#dc2626",  # red
}

OUTCOME_COLORS = {
    "Exact Output Match": "#10b981",
    "Corrupted Output": "#f59e0b",
    "Infinite Loop / Timeout": "#6366f1",
    "Crash / Syntax Error": "#ef4444",
}


def _configure_style() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.titlesize": 12,
            "axes.titleweight": "bold",
            "axes.labelsize": 10,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "figure.facecolor": "white",
            "axes.facecolor": "#fafafa",
        }
    )


def plot_entropy_comparison(entropy_data: dict[str, object], out_path: Path) -> None:
    """Grouped bar + individual sample scatter plot of Shannon entropy vs. 7.2 SOC threshold."""
    summary = entropy_data["summary_by_group"]
    files = entropy_data["files"]
    threshold = float(entropy_data["threshold_bits_per_byte"])

    group_keys = ["malbolge", "standard_code", "high_entropy"]
    labels = [summary[k]["label"] for k in group_keys]
    means = [float(summary[k]["mean_entropy"]) for k in group_keys]
    stds = [float(summary[k]["std_entropy"]) for k in group_keys]
    colors = [PALETTE[k] for k in group_keys]

    fig, ax = plt.subplots(figsize=(8.2, 5.2))
    x = np.arange(len(group_keys))
    bars = ax.bar(
        x,
        means,
        yerr=stds,
        width=0.52,
        color=colors,
        alpha=0.82,
        capsize=5,
        edgecolor="#1f2937",
        linewidth=0.9,
        zorder=2,
    )

    rng = np.random.default_rng(42)
    for idx, k in enumerate(group_keys):
        vals = [float(f["shannon_entropy"]) for f in files if f["group_key"] == k]
        jitter = rng.uniform(-0.14, 0.14, size=len(vals))
        ax.scatter(
            np.full(len(vals), idx) + jitter,
            vals,
            color="#111827",
            s=28,
            alpha=0.75,
            zorder=4,
            label="Individual files" if idx == 0 else None,
        )

    ax.axhline(
        threshold,
        color="#b91c1c",
        linestyle="--",
        linewidth=1.8,
        zorder=3,
        label=f"SOC Packed/Encrypted Threshold ({threshold:.1f} bits/byte)",
    )

    for bar, mean, std in zip(bars, means, stds):
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            mean + std + 0.16,
            f"{mean:.2f} b/B",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
            color="#111827",
        )

    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 8.85)
    ax.set_ylabel("Shannon Entropy (bits/byte)")
    ax.set_title("Static Shannon Entropy Across Code & Binary Corpora")
    ax.grid(axis="y", linestyle=":", alpha=0.55, zorder=0)
    ax.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.9)

    fig.tight_layout()
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def plot_ascii_vs_entropy(entropy_data: dict[str, object], out_path: Path) -> None:
    """2D scatter plot mapping Printable ASCII Ratio vs. Shannon Entropy."""
    files = entropy_data["files"]
    threshold = float(entropy_data["threshold_bits_per_byte"])
    printable_ceiling = math.log2(94)  # ~6.5546 bits/byte max for 94 printable ASCII chars

    fig, ax = plt.subplots(figsize=(8.4, 5.4))

    markers = {"malbolge": "D", "standard_code": "o", "high_entropy": "^"}
    labels = {
        "malbolge": "Malbolge (.mb)",
        "standard_code": "Standard Code (Py/C/HTML/JSON)",
        "high_entropy": "High-Entropy Blobs (ZIP/zlib/urandom)",
    }

    for k in ("standard_code", "high_entropy", "malbolge"):
        subset = [f for f in files if f["group_key"] == k]
        xs = [float(f["printable_ascii_ratio"]) * 100.0 for f in subset]
        ys = [float(f["shannon_entropy"]) for f in subset]
        ax.scatter(
            xs,
            ys,
            c=PALETTE[k],
            marker=markers[k],
            s=72 if k == "malbolge" else 56,
            alpha=0.9,
            edgecolors="#111827",
            linewidths=0.7,
            label=labels[k],
            zorder=4 if k == "malbolge" else 3,
        )

    ax.axhline(
        threshold,
        color="#b91c1c",
        linestyle="--",
        linewidth=1.7,
        label=f"SOC Alert Threshold ({threshold:.1f} bits/byte)",
        zorder=2,
    )
    ax.axhline(
        printable_ceiling,
        color="#6b7280",
        linestyle="-.",
        linewidth=1.2,
        label=f"94-Char Printable ASCII Ceiling (log2(94) = {printable_ceiling:.2f})",
        zorder=2,
    )

    mb_subset = [f for f in files if f["group_key"] == "malbolge"]
    if mb_subset:
        mb_y_mean = sum(float(f["shannon_entropy"]) for f in mb_subset) / len(mb_subset)
        ax.annotate(
            "Malbolge Covert Cluster\n(100% Printable ASCII, < 7.2 b/B)",
            xy=(100.0, mb_y_mean),
            xytext=(62.0, mb_y_mean + 0.55),
            fontsize=8.8,
            fontweight="bold",
            color="#4c1d95",
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#f5f3ff", edgecolor="#7c3aed"),
            arrowprops=dict(arrowstyle="->", color="#7c3aed", lw=1.3),
            zorder=5,
        )

    ax.set_xlim(20, 105)
    ax.set_ylim(3.5, 8.45)
    ax.set_xlabel("Printable ASCII Density (% of bytes in 32..126)")
    ax.set_ylabel("Shannon Entropy (bits/byte)")
    ax.set_title("Printable ASCII Density vs. Shannon Entropy (SOC Evasion Space)")
    ax.grid(True, linestyle=":", alpha=0.55, zorder=0)
    ax.legend(loc="lower left", frameon=True, facecolor="white", framealpha=0.92, fontsize=8.8)

    fig.tight_layout()
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def plot_tamper_fragility(tamper_data: dict[str, object], out_path: Path) -> None:
    """100% stacked bar chart comparing single-character mutation outcomes."""
    summary = tamper_data["summary"]
    categories = list(tamper_data["categories"])

    mb = summary["malbolge"]
    py = summary["python"]
    groups = [
        f"Malbolge\n(n={mb['total_trials']:,} trials)",
        f"Standard Python\n(n={py['total_trials']:,} trials)",
    ]
    records = [mb, py]

    fig, ax = plt.subplots(figsize=(8.0, 5.2))
    x = np.arange(len(groups))
    bottoms = np.zeros(len(groups))

    for cat in categories:
        vals = np.array([float(r["percentages"][cat]) for r in records])
        bars = ax.bar(
            x,
            vals,
            bottom=bottoms,
            width=0.48,
            color=OUTCOME_COLORS[cat],
            edgecolor="#1f2937",
            linewidth=0.8,
            label=cat,
            zorder=3,
        )
        for idx, (bar, val) in enumerate(zip(bars, vals)):
            if val >= 4.5:
                ax.text(
                    bar.get_x() + bar.get_width() / 2.0,
                    bottoms[idx] + val / 2.0,
                    f"{val:.1f}%",
                    ha="center",
                    va="center",
                    fontsize=9.5,
                    fontweight="bold",
                    color="white" if cat != "Corrupted Output" else "#111827",
                )
        bottoms += vals

    ax.set_xticks(x)
    ax.set_xticklabels(groups)
    ax.set_ylim(0, 108)
    ax.set_ylabel("Percentage of Single-Character Mutation Trials (%)")
    ax.set_title("Dynamic Anti-Tampering Fragility: Malbolge vs. Standard Python")
    ax.grid(axis="y", linestyle=":", alpha=0.55, zorder=0)
    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.14),
        ncol=2,
        frameon=True,
        facecolor="white",
    )

    fig.tight_layout()
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def generate_charts(metrics: dict[str, object]) -> dict[str, str]:
    """Generate all three PNG charts and return their paths."""
    _configure_style()
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)

    p1 = CHARTS_DIR / "entropy_comparison.png"
    p2 = CHARTS_DIR / "ascii_vs_entropy.png"
    p3 = CHARTS_DIR / "tamper_fragility.png"

    plot_entropy_comparison(metrics["entropy"], p1)
    plot_ascii_vs_entropy(metrics["entropy"], p2)
    plot_tamper_fragility(metrics["tamper"], p3)

    return {
        "entropy_comparison": str(p1),
        "ascii_vs_entropy": str(p2),
        "tamper_fragility": str(p3),
    }
