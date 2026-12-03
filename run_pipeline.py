"""Master CLI runner for the Malbolge Cybersecurity Capstone experimental pipeline."""

from __future__ import annotations

import json
import time
from pathlib import Path

from data.dataset_generator import generate_all
from src.entropy_scanner import scan_all
from src.malbolge_vm import self_test
from src.report_builder import build_all
from src.tamper_simulator import run_all as run_tamper_all
from src.visualizer import generate_charts

ROOT_DIR = Path(__file__).resolve().parent
RESULTS_DIR = ROOT_DIR / "results"
METRICS_PATH = RESULTS_DIR / "metrics.json"


def main() -> None:
    t0 = time.perf_counter()

    print("[1/6] Running Malbolge VM self-test...")
    vm_test = self_test()
    print(
        f"      Verified Hello, World! -> status={vm_test.status}, "
        f"steps={vm_test.steps_executed}, stdout={vm_test.stdout!r}"
    )

    print("[2/6] Generating experimental datasets...")
    dataset_summary = generate_all()
    print(
        f"      Generated malbolge={dataset_summary['malbolge_count']}, "
        f"standard_code={dataset_summary['standard_code_count']}, "
        f"high_entropy={dataset_summary['high_entropy_count']}"
    )

    print("[3/6] Running static entropy & byte-uniformity scanner...")
    entropy_results = scan_all()
    for key, s in entropy_results["summary_by_group"].items():
        print(
            f"      {key}: mean_H={s['mean_entropy']:.4f} b/B, "
            f"printable={s['mean_printable_ratio']:.2%}, "
            f"alerts={s['soc_alert_count']}/{s['count']}"
        )

    print("[4/6] Running dynamic tamper-fragility simulator (N=250 trials/file, seed=42)...")
    tamper_results = run_tamper_all()
    for key in ("malbolge", "python"):
        s = tamper_results["summary"][key]
        print(
            f"      {s['language']}: trials={s['total_trials']}, "
            f"failure_rate={s['overall_failure_rate_pct']:.2f}%, "
            f"exact={s['percentages']['Exact Output Match']:.2f}%"
        )

    print("[5/6] Writing results/metrics.json and generating 300 DPI charts...")
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    metrics: dict[str, object] = {
        "vm_self_test": vm_test.to_dict(),
        "baseline_malbolge": dataset_summary["malbolge_manifest"],
        "entropy": entropy_results,
        "tamper": tamper_results,
    }
    METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    charts = generate_charts(metrics)
    for name, path in charts.items():
        print(f"      Chart saved: {name} -> {path}")

    print("[6/6] Building summary_report.md, capstone_whitepaper.md, and README.md...")
    docs = build_all(metrics)
    for name, path in docs.items():
        print(f"      Document saved: {name} -> {path}")

    elapsed = time.perf_counter() - t0
    print(f"\nPipeline completed successfully in {elapsed:.2f}s.")


if __name__ == "__main__":
    main()
