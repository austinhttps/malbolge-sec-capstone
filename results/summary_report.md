# Experimental Summary Report

**Project:** Self-Modifying Obfuscation & Tamper Fragility: Evaluating Malbolge in Malware Triage and Software Protection  
**Random Seed:** `42` | **Trials per File:** `250` | **SOC Entropy Threshold:** `7.2 bits/byte`

---

## 1. Baseline Malbolge VM Verification

| Program | Size (B) | VM Steps | Baseline Status | Verified Output Preview |
| --- | ---: | ---: | --- | --- |
| `hello_world.mb` | 182 | 182 | `SUCCESS` | `'Hello, World!'` |
| `hello_short.mb` | 64 | 40 | `SUCCESS` | `'Hello World!'` |
| `hello_classic.mb` | 131 | 75 | `SUCCESS` | `'Hello World!'` |
| `cat_echo.mb` | 65 | 65 | `SUCCESS` | `'MALBOLGE-SEC-CAPSTONE-ECHO-TEST!'` |
| `truth_machine.mb` | 37 | 37 | `SUCCESS` | `'TM:0'` |
| `compact_output.mb` | 175 | 175 | `SUCCESS` | `'MALBOLGE-SEC-OK'` |

---

## 2. Static Entropy & SOC Triage Summary

| Corpus Group | Files | Mean Entropy (b/B) | Min / Max (b/B) | Mean Printable ASCII | Mean Byte Uniformity | SOC Alerts (>= 7.2) | Evasion Rate |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| Malbolge | 6 | 5.8302 ± 0.3732 | 5.1013 / 6.2218 | 100.00% | 0.9844 | 0/6 (0.00%) | 100.00% |
| Standard Code | 12 | 4.7655 ± 0.2638 | 4.0795 / 5.1914 | 91.93% | 0.9379 | 0/12 (0.00%) | 100.00% |
| High-Entropy Blobs | 12 | 7.9725 ± 0.0081 | 7.9577 / 7.9835 | 37.07% | 0.9998 | 12/12 (100.00%) | 0.00% |

---

## 3. Dynamic Tamper-Fragility Summary (Malbolge vs. Python)

| Language | Files | Total Trials | Exact Output Match | Corrupted Output | Infinite Loop / Timeout | Crash / Syntax Error | Overall Failure Rate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Malbolge | 6 | 1500 | 0.53% (8) | 2.13% (32) | 0.00% (0) | 97.33% (1460) | **99.47%** |
| Python | 5 | 1250 | 18.16% (227) | 7.60% (95) | 0.00% (0) | 74.24% (928) | **81.84%** |

---

## 4. Per-File Tamper-Fragility Breakdown

| Language | Filename | Size (B) | Trials | Exact Match | Corrupted | Timeout Loop | Crash / Syntax | Failure Rate |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Malbolge | `hello_world.mb` | 182 | 250 | 1.60% | 1.60% | 0.00% | 96.80% | 98.40% |
| Malbolge | `hello_short.mb` | 64 | 250 | 0.00% | 2.40% | 0.00% | 97.60% | 100.00% |
| Malbolge | `hello_classic.mb` | 131 | 250 | 0.40% | 2.00% | 0.00% | 97.60% | 99.60% |
| Malbolge | `cat_echo.mb` | 65 | 250 | 0.00% | 2.00% | 0.00% | 98.00% | 100.00% |
| Malbolge | `truth_machine.mb` | 37 | 250 | 0.40% | 1.60% | 0.00% | 98.00% | 99.60% |
| Malbolge | `compact_output.mb` | 175 | 250 | 0.80% | 3.20% | 0.00% | 96.00% | 99.20% |
| Python | `py_caesar_cipher.py` | 568 | 250 | 18.40% | 7.20% | 0.00% | 74.40% | 81.60% |
| Python | `py_fibonacci.py` | 335 | 250 | 18.80% | 5.60% | 0.00% | 75.60% | 81.20% |
| Python | `py_palindrome_check.py` | 413 | 250 | 17.20% | 12.80% | 0.00% | 70.00% | 82.80% |
| Python | `py_prime_sieve.py` | 516 | 250 | 17.20% | 4.00% | 0.00% | 78.80% | 82.80% |
| Python | `py_stats_summary.py` | 473 | 250 | 19.20% | 8.40% | 0.00% | 72.40% | 80.80% |

---

## 5. Per-File Static Entropy & Byte-Distribution Metrics

| Group | Filename | Size (B) | Unique Bytes | Entropy (b/B) | Printable ASCII | Byte Uniformity | SOC Alert |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| Malbolge | `cat_echo.mb` | 65 | 64 | 5.9916 | 100.00% | 0.9880 | PASS |
| Malbolge | `compact_output.mb` | 175 | 77 | 6.0478 | 100.00% | 0.9868 | PASS |
| Malbolge | `hello_classic.mb` | 131 | 71 | 6.0054 | 100.00% | 0.9868 | PASS |
| Malbolge | `hello_short.mb` | 64 | 52 | 5.6132 | 100.00% | 0.9819 | PASS |
| Malbolge | `hello_world.mb` | 182 | 85 | 6.2218 | 100.00% | 0.9889 | PASS |
| Malbolge | `truth_machine.mb` | 37 | 35 | 5.1013 | 100.00% | 0.9739 | PASS |
| Standard Code | `c_binary_search.c` | 402 | 45 | 4.0795 | 91.54% | 0.8571 | PASS |
| Standard Code | `c_checksum.c` | 408 | 58 | 4.9227 | 91.67% | 0.9429 | PASS |
| Standard Code | `c_ring_buffer.c` | 573 | 45 | 4.6097 | 89.88% | 0.9294 | PASS |
| Standard Code | `config_pipeline.json` | 163 | 36 | 4.7293 | 92.64% | 0.9574 | PASS |
| Standard Code | `config_soc_rules.json` | 267 | 55 | 4.9203 | 90.26% | 0.9503 | PASS |
| Standard Code | `py_caesar_cipher.py` | 592 | 52 | 4.5960 | 91.89% | 0.9188 | PASS |
| Standard Code | `py_fibonacci.py` | 352 | 45 | 4.7454 | 90.34% | 0.9446 | PASS |
| Standard Code | `py_palindrome_check.py` | 429 | 52 | 4.8728 | 92.54% | 0.9540 | PASS |
| Standard Code | `py_prime_sieve.py` | 536 | 51 | 4.6536 | 92.54% | 0.9294 | PASS |
| Standard Code | `py_stats_summary.py` | 491 | 60 | 4.9330 | 92.67% | 0.9518 | PASS |
| Standard Code | `web_dashboard.html` | 610 | 59 | 5.1914 | 94.10% | 0.9639 | PASS |
| Standard Code | `web_report_card.html` | 611 | 61 | 4.9324 | 93.13% | 0.9548 | PASS |
| High-Entropy Blobs | `urandom_blob_01.bin` | 5120 | 256 | 7.9622 | 37.54% | 0.9998 | ALERT |
| High-Entropy Blobs | `urandom_blob_02.bin` | 6144 | 256 | 7.9690 | 37.37% | 0.9998 | ALERT |
| High-Entropy Blobs | `urandom_blob_03.bin` | 7168 | 256 | 7.9697 | 36.61% | 0.9998 | ALERT |
| High-Entropy Blobs | `urandom_blob_04.bin` | 8192 | 256 | 7.9794 | 37.34% | 0.9999 | ALERT |
| High-Entropy Blobs | `urandom_blob_05.bin` | 9216 | 256 | 7.9811 | 36.34% | 0.9999 | ALERT |
| High-Entropy Blobs | `urandom_blob_06.bin` | 10240 | 256 | 7.9835 | 37.52% | 0.9999 | ALERT |
| High-Entropy Blobs | `zip_archive_01.zip` | 5249 | 256 | 7.9577 | 37.19% | 0.9997 | ALERT |
| High-Entropy Blobs | `zip_archive_02.zip` | 6273 | 256 | 7.9664 | 36.12% | 0.9998 | ALERT |
| High-Entropy Blobs | `zip_archive_03.zip` | 7297 | 256 | 7.9655 | 37.29% | 0.9998 | ALERT |
| High-Entropy Blobs | `zlib_payload_01.bin` | 7179 | 256 | 7.9774 | 37.83% | 0.9999 | ALERT |
| High-Entropy Blobs | `zlib_payload_02.bin` | 8203 | 256 | 7.9771 | 36.30% | 0.9999 | ALERT |
| High-Entropy Blobs | `zlib_payload_03.bin` | 9227 | 256 | 7.9805 | 37.39% | 0.9999 | ALERT |
