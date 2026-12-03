# Self-Modifying Obfuscation & Tamper Fragility: Evaluating Malbolge in Malware Triage and Software Protection

A reproducible cybersecurity research capstone investigating **Malbolge**—a 10-trit, self-modifying esoteric virtual machine—across two defensive and software-protection axes:

1. **Static Triage & Covert Code (Entropy Analysis):** Evaluating whether alphabet-constrained self-modifying code evades standard SOC packed/encrypted malware thresholds (`>= 7.2 bits/byte`).
2. **Dynamic Anti-Tampering (Fragility Simulation):** Measuring execution failure rates, infinite-loop traps, and output corruption under `N = 250` single-character mutation trials per file in Malbolge vs. standard Python.

---

## Key Empirical Findings

- **100% Static SOC Threshold Evasion:** Malbolge programs averaged **5.8302 bits/byte** Shannon entropy with **100.00% printable ASCII density**, triggering **`0/6`** alerts at `>= 7.2 bits/byte` (compared to `12/12` alerts at `7.9725 bits/byte` for compressed/random blobs and `4.7655 bits/byte` for standard source code).
- **Extreme Anti-Tampering Fragility:** Under `1500` single-character mutations (`replace`, `delete`, `insert`, `seed = 42`), Malbolge suffered a **99.47% failure rate** (`97.33%` crashes/syntax errors, `0.00%` infinite loops, `2.13%` corrupted output), compared to **81.84%** in Python (`1250` trials).

### Static Entropy & SOC Triage Summary

| Corpus Group | Files | Mean Entropy (b/B) | Min / Max (b/B) | Mean Printable ASCII | Mean Byte Uniformity | SOC Alerts (>= 7.2) | Evasion Rate |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| Malbolge | 6 | 5.8302 ± 0.3732 | 5.1013 / 6.2218 | 100.00% | 0.9844 | 0/6 (0.00%) | 100.00% |
| Standard Code | 12 | 4.7655 ± 0.2638 | 4.0795 / 5.1914 | 91.93% | 0.9379 | 0/12 (0.00%) | 100.00% |
| High-Entropy Blobs | 12 | 7.9725 ± 0.0081 | 7.9577 / 7.9835 | 37.07% | 0.9998 | 12/12 (100.00%) | 0.00% |

### Dynamic Tamper-Fragility Summary

| Language | Files | Total Trials | Exact Output Match | Corrupted Output | Infinite Loop / Timeout | Crash / Syntax Error | Overall Failure Rate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Malbolge | 6 | 1500 | 0.53% (8) | 2.13% (32) | 0.00% (0) | 97.33% (1460) | **99.47%** |
| Python | 5 | 1250 | 18.16% (227) | 7.60% (95) | 0.00% (0) | 74.24% (928) | **81.84%** |

---

## Visualizations

| Entropy Comparison | Printable ASCII vs. Entropy | Tamper Fragility |
| :---: | :---: | :---: |
| ![Entropy Comparison](results/charts/entropy_comparison.png) | ![ASCII vs Entropy](results/charts/ascii_vs_entropy.png) | ![Tamper Fragility](results/charts/tamper_fragility.png) |

---

## Repository Architecture

```text
malbolge-sec-capstone/
├── LICENSE                    # MIT License
├── README.md                  # Project overview, setup, and key findings
├── requirements.txt           # Python dependencies (matplotlib, numpy)
├── run_pipeline.py            # Master CLI runner (VM check -> data -> experiments -> charts -> reports)
├── paper/
│   └── capstone_whitepaper.md # Complete formal research paper populated with real metrics
├── src/
│   ├── __init__.py
│   ├── malbolge_vm.py         # Sandboxed 10-trit Malbolge VM with step-limit protection
│   ├── entropy_scanner.py     # Shannon entropy, printable ASCII ratio, byte uniformity, SOC alerts
│   ├── tamper_simulator.py    # N=250 single-char mutation benchmark (Malbolge vs. Python)
│   ├── visualizer.py          # 300 DPI matplotlib chart generator
│   └── report_builder.py      # Populates summary_report.md, capstone_whitepaper.md, and README.md
├── data/
│   ├── dataset_generator.py   # Generates Malbolge, standard code, and high-entropy corpora
│   ├── malbolge/              # Verified Malbolge test programs (.mb)
│   ├── standard_code/         # Control Group A: Python, C, HTML, and JSON files
│   └── high_entropy/          # Control Group B: ZIP/zlib archives and os.urandom blobs
└── results/
    ├── metrics.json           # Raw experimental metrics and statistical summaries
    ├── summary_report.md      # Auto-generated Markdown summary tables
    └── charts/
        ├── entropy_comparison.png
        ├── ascii_vs_entropy.png
        └── tamper_fragility.png
```

---

## Quickstart & Reproducibility

```bash
pip install -r requirements.txt
python run_pipeline.py
```

Running `python run_pipeline.py` executes the full pipeline end-to-end:
1. Runs the built-in `malbolge_vm.py` `"Hello, World!"` self-test.
2. Generates and verifies all 30 experimental files across `data/`.
3. Scans all files for Shannon entropy, printable ASCII ratio, and byte uniformity.
4. Executes `N = 250` reproducible mutation trials per file (`seed = 42`) for Malbolge and Python.
5. Saves `results/metrics.json`, renders all 3 charts in `results/charts/`, and builds `results/summary_report.md`, `paper/capstone_whitepaper.md`, and `README.md`.

---

## Deliverables

- **Full Academic Whitepaper:** [paper/capstone_whitepaper.md](paper/capstone_whitepaper.md)
- **Detailed Metrics Report:** [results/summary_report.md](results/summary_report.md)
- **Raw Experimental Data:** [results/metrics.json](results/metrics.json)
