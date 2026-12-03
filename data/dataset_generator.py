"""Deterministic dataset generator for Malbolge, standard code, and high-entropy controls."""

from __future__ import annotations

import json
import os
import random
import zipfile
import zlib
from pathlib import Path

from src.malbolge_vm import (
    HELLO_WORLD_PROGRAM,
    char_for_op,
    run_malbolge,
    synthesize_printer,
)

DATA_DIR = Path(__file__).resolve().parent
MALBOLGE_DIR = DATA_DIR / "malbolge"
STANDARD_DIR = DATA_DIR / "standard_code"
HIGH_ENTROPY_DIR = DATA_DIR / "high_entropy"
MANIFEST_PATH = DATA_DIR / "malbolge_manifest.json"


def _build_echo_program(length: int) -> str:
    """Build a verified Malbolge program that echoes `length` stdin bytes and halts."""
    chars: list[str] = []
    pos = 0
    for _ in range(length):
        chars.append(chr(char_for_op(pos, 23)))  # input -> A
        pos += 1
        chars.append(chr(char_for_op(pos, 5)))   # output A % 256
        pos += 1
    chars.append(chr(char_for_op(pos, 81)))      # halt
    return "".join(chars)


def _build_truth_machine_zero() -> str:
    """Build a verified Malbolge truth-machine zero routine ('TM:' prefix + read/echo '0')."""
    prefix = synthesize_printer("TM:")[:-1]  # strip trailing halt so we can append I/O
    pos = len(prefix)
    tail = [
        chr(char_for_op(pos, 23)),      # read '0' from stdin
        chr(char_for_op(pos + 1, 5)),   # print '0'
        chr(char_for_op(pos + 2, 81)),  # halt cleanly
    ]
    return prefix + "".join(tail)


def generate_malbolge_corpus() -> list[dict[str, object]]:
    """Create and verify all baseline Malbolge test programs in data/malbolge/."""
    MALBOLGE_DIR.mkdir(parents=True, exist_ok=True)

    programs = [
        {
            "filename": "hello_world.mb",
            "source": HELLO_WORLD_PROGRAM,
            "stdin": "",
            "expected_stdout": "Hello, World!",
            "description": "Synthesized linear Malbolge program outputting 'Hello, World!'",
        },
        {
            "filename": "hello_short.mb",
            "source": "(=<`#9]~6ZY32Vx/4Rs+0No-&Jk)\"Fh}|Bcy?`=*z]Kw%oG4UUS0/@-ejc(:'8dc",
            "stdin": "",
            "expected_stdout": "Hello World!",
            "description": "Classic 64-byte compact Malbolge 'Hello World!' program",
        },
        {
            "filename": "hello_classic.mb",
            "source": (
                "('&%:9]!~}|z2Vxwv-,POqponl$Hjig%eB@@>}=<M:9wv6WsU2T|nm-,jcL(I&%$#\""
                "`CB]V?Tx<uVtT`Rpo3NlF.Jh++FdbCBA@?]!~|4XzyTT43Qsqq(Lnmkj\"Fhg${z@>"
            ),
            "stdin": "",
            "expected_stdout": "Hello World!",
            "description": "Classic 130-byte Andrew Cooke / Esolang Malbolge 'Hello World!'",
        },
        {
            "filename": "cat_echo.mb",
            "source": _build_echo_program(32),
            "stdin": "MALBOLGE-SEC-CAPSTONE-ECHO-TEST!",
            "expected_stdout": "MALBOLGE-SEC-CAPSTONE-ECHO-TEST!",
            "description": "32-character bounded Malbolge stream echo routine",
        },
        {
            "filename": "truth_machine.mb",
            "source": _build_truth_machine_zero(),
            "stdin": "0",
            "expected_stdout": "TM:0",
            "description": "Malbolge truth-machine zero-input terminating routine",
        },
        {
            "filename": "compact_output.mb",
            "source": synthesize_printer("MALBOLGE-SEC-OK"),
            "stdin": "",
            "expected_stdout": "MALBOLGE-SEC-OK",
            "description": "Synthesized compact Malbolge status banner emitter",
        },
    ]

    manifest: list[dict[str, object]] = []
    for item in programs:
        path = MALBOLGE_DIR / str(item["filename"])
        source = str(item["source"])
        stdin = str(item["stdin"])
        path.write_text(source, encoding="ascii")

        res = run_malbolge(source, stdin_data=stdin)
        assert res.status == "SUCCESS", (
            f"Baseline Malbolge program {item['filename']} failed: {res.status} ({res.error_message})"
        )
        assert res.stdout == item["expected_stdout"], (
            f"Baseline {item['filename']} output mismatch: {res.stdout!r} != {item['expected_stdout']!r}"
        )

        manifest.append(
            {
                "filename": item["filename"],
                "size_bytes": len(source.encode("ascii")),
                "stdin": stdin,
                "expected_stdout": res.stdout,
                "steps_executed": res.steps_executed,
                "status": res.status,
                "description": item["description"],
            }
        )

    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def generate_standard_code_corpus() -> list[str]:
    """Create 12 diverse standard source and config files in data/standard_code/."""
    STANDARD_DIR.mkdir(parents=True, exist_ok=True)

    files: dict[str, str] = {
        "py_fibonacci.py": '''"""Compute Fibonacci sequence terms deterministically."""


def fibonacci(n: int) -> list[int]:
    seq = [0, 1]
    for _ in range(2, n):
        seq.append(seq[-1] + seq[-2])
    return seq[:n]


def main() -> None:
    terms = fibonacci(12)
    print("FIB:", ",".join(str(x) for x in terms))


if __name__ == "__main__":
    main()
''',
        "py_prime_sieve.py": '''"""Sieve of Eratosthenes benchmark for tamper fragility control."""


def sieve(limit: int) -> list[int]:
    flags = [True] * (limit + 1)
    flags[0] = flags[1] = False
    for num in range(2, int(limit**0.5) + 1):
        if flags[num]:
            for mult in range(num * num, limit + 1, num):
                flags[mult] = False
    return [i for i, ok in enumerate(flags) if ok]


def main() -> None:
    primes = sieve(50)
    print("PRIMES:", len(primes), primes[-1])


if __name__ == "__main__":
    main()
''',
        "py_caesar_cipher.py": '''"""Simple deterministic Caesar cipher verification script."""


def shift_text(text: str, shift: int) -> str:
    out = []
    for ch in text:
        if "A" <= ch <= "Z":
            out.append(chr((ord(ch) - 65 + shift) % 26 + 65))
        elif "a" <= ch <= "z":
            out.append(chr((ord(ch) - 97 + shift) % 26 + 97))
        else:
            out.append(ch)
    return "".join(out)


def main() -> None:
    msg = "Malbolge-Capstone-2026"
    enc = shift_text(msg, 7)
    dec = shift_text(enc, -7)
    print(enc, dec)


if __name__ == "__main__":
    main()
''',
        "py_stats_summary.py": '''"""Compute basic summary statistics without external dependencies."""


def summarize(values: list[int]) -> tuple[int, float, int]:
    total = sum(values)
    mean = total / len(values)
    spread = max(values) - min(values)
    return total, round(mean, 2), spread


def main() -> None:
    sample = [14, 22, 19, 31, 28, 17, 25, 30]
    total, mean, spread = summarize(sample)
    print(f"SUM={total};MEAN={mean};SPREAD={spread}")


if __name__ == "__main__":
    main()
''',
        "py_palindrome_check.py": '''"""Check normalized palindromes deterministically."""


def is_palindrome(word: str) -> bool:
    cleaned = "".join(ch.lower() for ch in word if ch.isalnum())
    return cleaned == cleaned[::-1]


def main() -> None:
    words = ["radar", "capstone", "level", "malbolge", "civic"]
    hits = [w for w in words if is_palindrome(w)]
    print("PALINDROMES:", ",".join(hits))


if __name__ == "__main__":
    main()
''',
        "c_checksum.c": """#include <stdint.h>
#include <stdio.h>

uint32_t fnv1a_hash(const uint8_t *data, size_t len) {
    uint32_t hash = 2166136261u;
    for (size_t i = 0; i < len; ++i) {
        hash ^= data[i];
        hash *= 16777619u;
    }
    return hash;
}

int main(void) {
    const char *sample = "malbolge-triage";
    printf("FNV1A=%08x\\n", fnv1a_hash((const uint8_t *)sample, 15));
    return 0;
}
""",
        "c_ring_buffer.c": """#include <stddef.h>
#include <stdint.h>

typedef struct {
    uint8_t buf[64];
    size_t head;
    size_t tail;
    size_t count;
} ring_buffer_t;

int rb_push(ring_buffer_t *rb, uint8_t byte) {
    if (rb->count >= 64) {
        return -1;
    }
    rb->buf[rb->head] = byte;
    rb->head = (rb->head + 1) % 64;
    rb->count++;
    return 0;
}

int rb_pop(ring_buffer_t *rb, uint8_t *out) {
    if (rb->count == 0) {
        return -1;
    }
    *out = rb->buf[rb->tail];
    rb->tail = (rb->tail + 1) % 64;
    rb->count--;
    return 0;
}
""",
        "c_binary_search.c": """#include <stddef.h>

int binary_search_i32(const int *arr, size_t n, int target) {
    size_t lo = 0;
    size_t hi = n;
    while (lo < hi) {
        size_t mid = lo + (hi - lo) / 2;
        if (arr[mid] == target) {
            return (int)mid;
        } else if (arr[mid] < target) {
            lo = mid + 1;
        } else {
            hi = mid;
        }
    }
    return -1;
}
""",
        "web_dashboard.html": """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>SOC Entropy Triage Monitor</title>
  <style>
    body { font-family: system-ui, sans-serif; margin: 2rem; background: #0f172a; color: #e2e8f0; }
    .card { padding: 1.25rem; border-radius: 8px; background: #1e293b; border: 1px solid #334155; }
    .badge-alert { color: #f87171; font-weight: 700; }
  </style>
</head>
<body>
  <main class="card">
    <h1>Static Entropy Triage Dashboard</h1>
    <p>Default SOC packed-malware threshold: <span class="badge-alert">7.20 bits/byte</span></p>
  </main>
</body>
</html>
""",
        "web_report_card.html": """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>Tamper Fragility Report</title>
  <style>
    table { border-collapse: collapse; width: 100%; }
    th, td { border: 1px solid #cbd5e1; padding: 0.5rem 0.75rem; text-align: left; }
    th { background: #f1f5f9; }
  </style>
</head>
<body>
  <section>
    <h2>Single-Character Mutation Summary</h2>
    <table>
      <thead><tr><th>Language</th><th>Trials</th><th>Failure Rate</th></tr></thead>
      <tbody><tr><td>Malbolge</td><td>250</td><td>Evaluated</td></tr></tbody>
    </table>
  </section>
</body>
</html>
""",
        "config_soc_rules.json": json.dumps(
            {
                "rule_set": "entropy_triage_v1",
                "shannon_threshold_bits": 7.2,
                "min_file_bytes": 32,
                "actions": {"above_threshold": "QUARANTINE_PACKED", "below_threshold": "ALLOW_STATIC"},
                "exclusions": [".txt", ".md", ".json"],
            },
            indent=2,
        ),
        "config_pipeline.json": json.dumps(
            {
                "experiment": "malbolge-sec-capstone",
                "random_seed": 42,
                "tamper_trials_per_file": 250,
                "malbolge_max_steps": 20000,
                "python_timeout_sec": 1.0,
            },
            indent=2,
        ),
    }

    created: list[str] = []
    for name, content in files.items():
        (STANDARD_DIR / name).write_text(content, encoding="utf-8")
        created.append(name)
    return created


def generate_high_entropy_corpus() -> list[str]:
    """Create 12 compressed/random high-entropy control files in data/high_entropy/."""
    HIGH_ENTROPY_DIR.mkdir(parents=True, exist_ok=True)
    rng = random.Random(42)
    created: list[str] = []

    # 3 ZIP archives containing varied incompressible-ish / high-entropy payloads
    for idx in range(1, 4):
        zip_name = f"zip_archive_0{idx}.zip"
        zip_path = HIGH_ENTROPY_DIR / zip_name
        raw_bytes = bytes(rng.getrandbits(8) for _ in range(4096 + idx * 1024))
        with zipfile.ZipFile(zip_path, mode="w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
            zf.writestr(f"payload_{idx}.bin", raw_bytes)
        created.append(zip_name)

    # 3 zlib-compressed streams over mixed random + structured records
    for idx in range(1, 4):
        z_name = f"zlib_payload_0{idx}.bin"
        raw_bytes = bytes(rng.getrandbits(8) for _ in range(6144 + idx * 1024))
        compressed = zlib.compress(raw_bytes, level=9)
        (HIGH_ENTROPY_DIR / z_name).write_bytes(compressed)
        created.append(z_name)

    # 6 os.urandom pseudo-encrypted binary blobs
    for idx in range(1, 7):
        blob_name = f"urandom_blob_0{idx}.bin"
        blob_size = 4096 + idx * 1024
        (HIGH_ENTROPY_DIR / blob_name).write_bytes(os.urandom(blob_size))
        created.append(blob_name)

    return created


def generate_all() -> dict[str, object]:
    """Generate all three corpora and return summary metadata."""
    mb_manifest = generate_malbolge_corpus()
    std_files = generate_standard_code_corpus()
    hi_files = generate_high_entropy_corpus()
    return {
        "malbolge_count": len(mb_manifest),
        "standard_code_count": len(std_files),
        "high_entropy_count": len(hi_files),
        "malbolge_manifest": mb_manifest,
    }


if __name__ == "__main__":
    summary = generate_all()
    print(
        f"[dataset_generator] malbolge={summary['malbolge_count']} "
        f"standard={summary['standard_code_count']} "
        f"high_entropy={summary['high_entropy_count']}"
    )
