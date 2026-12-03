"""Static triage module measuring Shannon entropy, printable ASCII density, and byte uniformity."""

from __future__ import annotations

import math
from collections import Counter
from pathlib import Path

import numpy as np

SOC_ENTROPY_THRESHOLD = 7.2
ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"

GROUPS = (
    ("malbolge", "Malbolge", DATA_DIR / "malbolge"),
    ("standard_code", "Standard Code", DATA_DIR / "standard_code"),
    ("high_entropy", "High-Entropy Blobs", DATA_DIR / "high_entropy"),
)


def analyze_bytes(data: bytes) -> dict[str, float | int | bool]:
    """Compute Shannon entropy, printable ASCII ratio, chi-square, and byte uniformity."""
    total = len(data)
    if total == 0:
        return {
            "size_bytes": 0,
            "unique_bytes": 0,
            "shannon_entropy": 0.0,
            "printable_ascii_ratio": 0.0,
            "chi_square_stat": 0.0,
            "normalized_byte_uniformity": 0.0,
            "soc_alert": False,
        }

    counts = Counter(data)
    entropy = 0.0
    for count in counts.values():
        p = count / total
        entropy -= p * math.log2(p)

    printable_count = sum(1 for b in data if 32 <= b <= 126)
    printable_ratio = printable_count / total

    expected = total / 256.0
    chi_square = 0.0
    for byte_val in range(256):
        observed = counts.get(byte_val, 0)
        diff = observed - expected
        chi_square += (diff * diff) / expected

    max_chi_square = 255.0 * total
    uniformity = max(0.0, min(1.0, 1.0 - (chi_square / max_chi_square)))

    return {
        "size_bytes": int(total),
        "unique_bytes": len(counts),
        "shannon_entropy": round(entropy, 6),
        "printable_ascii_ratio": round(printable_ratio, 6),
        "chi_square_stat": round(chi_square, 4),
        "normalized_byte_uniformity": round(uniformity, 6),
        "soc_alert": bool(entropy >= SOC_ENTROPY_THRESHOLD),
    }


def _summarize_group(group_key: str, label: str, records: list[dict[str, object]]) -> dict[str, object]:
    entropies = np.array([float(r["shannon_entropy"]) for r in records], dtype=float)
    printables = np.array([float(r["printable_ascii_ratio"]) for r in records], dtype=float)
    uniformities = np.array([float(r["normalized_byte_uniformity"]) for r in records], dtype=float)
    alerts = sum(1 for r in records if bool(r["soc_alert"]))
    count = len(records)
    alert_rate = alerts / count if count else 0.0

    return {
        "group_key": group_key,
        "label": label,
        "count": count,
        "mean_entropy": round(float(np.mean(entropies)), 4),
        "std_entropy": round(float(np.std(entropies)), 4),
        "min_entropy": round(float(np.min(entropies)), 4),
        "max_entropy": round(float(np.max(entropies)), 4),
        "mean_printable_ratio": round(float(np.mean(printables)), 4),
        "mean_uniformity": round(float(np.mean(uniformities)), 4),
        "soc_alert_count": alerts,
        "soc_alert_rate": round(alert_rate, 4),
        "soc_evasion_rate": round(1.0 - alert_rate, 4),
    }


def scan_all() -> dict[str, object]:
    """Scan all three corpora and return per-file metrics and group summaries."""
    file_records: list[dict[str, object]] = []
    group_summaries: dict[str, dict[str, object]] = {}

    for group_key, label, folder in GROUPS:
        group_records: list[dict[str, object]] = []
        for path in sorted(folder.iterdir()):
            if not path.is_file():
                continue
            metrics = analyze_bytes(path.read_bytes())
            record: dict[str, object] = {
                "group_key": group_key,
                "group_label": label,
                "filename": path.name,
                **metrics,
            }
            group_records.append(record)
            file_records.append(record)

        group_summaries[group_key] = _summarize_group(group_key, label, group_records)

    return {
        "threshold_bits_per_byte": SOC_ENTROPY_THRESHOLD,
        "files": file_records,
        "summary_by_group": group_summaries,
    }


if __name__ == "__main__":
    out = scan_all()
    for key, stats in out["summary_by_group"].items():
        print(
            f"[entropy_scanner] {key}: n={stats['count']} "
            f"mean_H={stats['mean_entropy']:.4f} "
            f"printable={stats['mean_printable_ratio']:.2%} "
            f"alerts={stats['soc_alert_count']}/{stats['count']}"
        )
