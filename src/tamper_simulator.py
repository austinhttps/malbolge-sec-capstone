"""Dynamic tamper-fragility simulator comparing single-character mutations in Malbolge vs. Python."""

from __future__ import annotations

import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

from src.malbolge_vm import run_malbolge

SEED = 42
TRIALS_PER_FILE = 250
MALBOLGE_MAX_STEPS = 20000
PYTHON_TIMEOUT_SEC = 1.0

OUTCOME_EXACT = "Exact Output Match"
OUTCOME_CORRUPTED = "Corrupted Output"
OUTCOME_TIMEOUT = "Infinite Loop / Timeout"
OUTCOME_CRASH = "Crash / Syntax Error"
OUTCOME_CATEGORIES = (
    OUTCOME_EXACT,
    OUTCOME_CORRUPTED,
    OUTCOME_TIMEOUT,
    OUTCOME_CRASH,
)

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
MALBOLGE_DIR = DATA_DIR / "malbolge"
STANDARD_DIR = DATA_DIR / "standard_code"
MANIFEST_PATH = DATA_DIR / "malbolge_manifest.json"


def mutate_once(content: str, rng: random.Random) -> str:
    """Apply one single-character replacement, deletion, or insertion at a random index."""
    if not content:
        return chr(rng.randint(32, 126))

    op = rng.choice(("replace", "delete", "insert"))
    rand_ch = chr(rng.randint(32, 126))

    if op == "replace":
        idx = rng.randrange(len(content))
        return content[:idx] + rand_ch + content[idx + 1 :]
    if op == "delete" and len(content) > 1:
        idx = rng.randrange(len(content))
        return content[:idx] + content[idx + 1 :]
    # insert (also fallback for len == 1 delete)
    idx = rng.randint(0, len(content))
    return content[:idx] + rand_ch + content[idx:]


def _run_python_sandboxed(code: str, cwd: str) -> tuple[str, str]:
    """Execute a Python snippet in an isolated subprocess with a strict timeout."""
    try:
        proc = subprocess.run(
            [sys.executable, "-I", "-c", code],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=PYTHON_TIMEOUT_SEC,
            cwd=cwd,
        )
    except subprocess.TimeoutExpired:
        return ("TIMEOUT", "")
    except Exception:
        return ("CRASH", "")

    if proc.returncode != 0:
        return ("CRASH", proc.stdout)
    return ("SUCCESS", proc.stdout)


def _aggregate_language(
    language_label: str,
    file_results: list[dict[str, object]],
) -> dict[str, object]:
    totals = {cat: 0 for cat in OUTCOME_CATEGORIES}
    total_trials = 0
    for item in file_results:
        counts = item["counts"]
        for cat in OUTCOME_CATEGORIES:
            totals[cat] += int(counts[cat])
        total_trials += int(item["trials"])

    rates = {
        cat: round((totals[cat] / total_trials) * 100.0, 2) if total_trials else 0.0
        for cat in OUTCOME_CATEGORIES
    }
    failure_rate = round(100.0 - rates[OUTCOME_EXACT], 2) if total_trials else 0.0

    return {
        "language": language_label,
        "files_tested": len(file_results),
        "total_trials": total_trials,
        "counts": totals,
        "percentages": rates,
        "overall_failure_rate_pct": failure_rate,
    }


def run_malbolge_trials(rng: random.Random) -> list[dict[str, object]]:
    """Run N=250 single-character mutation trials for every verified Malbolge file."""
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    results: list[dict[str, object]] = []

    for entry in manifest:
        filename = str(entry["filename"])
        stdin = str(entry["stdin"])
        source = (MALBOLGE_DIR / filename).read_text(encoding="ascii")

        baseline = run_malbolge(source, stdin_data=stdin, max_steps=MALBOLGE_MAX_STEPS)
        assert baseline.status == "SUCCESS", (
            f"Malbolge baseline {filename} failed: {baseline.status}"
        )

        counts = {cat: 0 for cat in OUTCOME_CATEGORIES}
        for _ in range(TRIALS_PER_FILE):
            mutated = mutate_once(source, rng)
            res = run_malbolge(mutated, stdin_data=stdin, max_steps=MALBOLGE_MAX_STEPS)
            if res.status == "SUCCESS":
                if res.stdout == baseline.stdout:
                    counts[OUTCOME_EXACT] += 1
                else:
                    counts[OUTCOME_CORRUPTED] += 1
            elif res.status == "TIMEOUT_LOOP":
                counts[OUTCOME_TIMEOUT] += 1
            else:
                counts[OUTCOME_CRASH] += 1

        pct = {cat: round((counts[cat] / TRIALS_PER_FILE) * 100.0, 2) for cat in OUTCOME_CATEGORIES}
        results.append(
            {
                "filename": filename,
                "language": "Malbolge",
                "size_bytes": len(source),
                "trials": TRIALS_PER_FILE,
                "baseline_steps": baseline.steps_executed,
                "counts": counts,
                "percentages": pct,
                "failure_rate_pct": round(100.0 - pct[OUTCOME_EXACT], 2),
            }
        )
    return results


def run_python_trials(rng: random.Random) -> list[dict[str, object]]:
    """Run N=250 single-character mutation trials for each standard Python control script."""
    py_files = sorted(STANDARD_DIR.glob("*.py"))
    results: list[dict[str, object]] = []

    with tempfile.TemporaryDirectory() as tmp_dir:
        for path in py_files:
            source = path.read_text(encoding="utf-8")
            base_status, base_stdout = _run_python_sandboxed(source, tmp_dir)
            assert base_status == "SUCCESS", (
                f"Python baseline {path.name} failed with {base_status}"
            )

            counts = {cat: 0 for cat in OUTCOME_CATEGORIES}
            for _ in range(TRIALS_PER_FILE):
                mutated = mutate_once(source, rng)
                status, stdout = _run_python_sandboxed(mutated, tmp_dir)
                if status == "SUCCESS":
                    if stdout == base_stdout:
                        counts[OUTCOME_EXACT] += 1
                    else:
                        counts[OUTCOME_CORRUPTED] += 1
                elif status == "TIMEOUT":
                    counts[OUTCOME_TIMEOUT] += 1
                else:
                    counts[OUTCOME_CRASH] += 1

            pct = {
                cat: round((counts[cat] / TRIALS_PER_FILE) * 100.0, 2)
                for cat in OUTCOME_CATEGORIES
            }
            results.append(
                {
                    "filename": path.name,
                    "language": "Python",
                    "size_bytes": len(source.encode("utf-8")),
                    "trials": TRIALS_PER_FILE,
                    "baseline_steps": None,
                    "counts": counts,
                    "percentages": pct,
                    "failure_rate_pct": round(100.0 - pct[OUTCOME_EXACT], 2),
                }
            )
    return results


def run_all() -> dict[str, object]:
    """Execute reproducible Malbolge vs. Python tamper-fragility benchmarks."""
    rng = random.Random(SEED)
    malbolge_files = run_malbolge_trials(rng)
    python_files = run_python_trials(rng)

    return {
        "seed": SEED,
        "trials_per_file": TRIALS_PER_FILE,
        "malbolge_max_steps": MALBOLGE_MAX_STEPS,
        "python_timeout_sec": PYTHON_TIMEOUT_SEC,
        "categories": list(OUTCOME_CATEGORIES),
        "malbolge_files": malbolge_files,
        "python_files": python_files,
        "summary": {
            "malbolge": _aggregate_language("Malbolge", malbolge_files),
            "python": _aggregate_language("Python", python_files),
        },
    }


if __name__ == "__main__":
    out = run_all()
    for key in ("malbolge", "python"):
        s = out["summary"][key]
        print(
            f"[tamper_simulator] {s['language']}: trials={s['total_trials']} "
            f"failure_rate={s['overall_failure_rate_pct']:.2f}% "
            f"pcts={s['percentages']}"
        )
