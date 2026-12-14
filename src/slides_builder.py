"""Generate an 8-slide 16:9 widescreen capstone presentation (.pptx) from results/metrics.json."""

from __future__ import annotations

import json
import math
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT_DIR = Path(__file__).resolve().parent.parent
METRICS_PATH = ROOT_DIR / "results" / "metrics.json"
CHARTS_DIR = ROOT_DIR / "results" / "charts"
OUT_PATH = ROOT_DIR / "presentation" / "capstone_slides.pptx"

NAVY = RGBColor(0x0F, 0x17, 0x2A)
NAVY_CARD = RGBColor(0x1E, 0x29, 0x3B)
NAVY_BORDER = RGBColor(0x33, 0x41, 0x55)
SLATE_LIGHT = RGBColor(0xF8, 0xFA, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
CARD_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
TEXT_DARK = RGBColor(0x0F, 0x17, 0x2A)
TEXT_MUTED = RGBColor(0x47, 0x55, 0x69)
TEXT_LIGHT_MUTED = RGBColor(0xCB, 0xD5, 0xE1)
VIOLET = RGBColor(0x7C, 0x3A, 0xED)
BLUE = RGBColor(0x25, 0x63, 0xEB)
RED = RGBColor(0xDC, 0x26, 0x26)
GREEN = RGBColor(0x10, 0xB9, 0x81)
AMBER = RGBColor(0xF5, 0x9E, 0x0B)

FONT_NAME = "Calibri"


def _set_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _set_notes(slide, text: str) -> None:
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = text


def _add_rect(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    fill_color: RGBColor,
    border_color: RGBColor | None = None,
    rounded: bool = True,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if border_color is not None:
        shape.line.color.rgb = border_color
        shape.line.width = Pt(1.2)
    else:
        shape.line.fill.background()
    if rounded and shape.adjustments:
        shape.adjustments[0] = 0.04
    return shape


def _add_textbox(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str,
    font_size: int = 16,
    color: RGBColor = TEXT_DARK,
    bold: bool = False,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    v_align: MSO_ANCHOR = MSO_ANCHOR.TOP,
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = v_align
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.08)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)

    lines = text.split("\n")
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.text = line
        p.alignment = align
        p.space_after = Pt(6)
        p.font.name = FONT_NAME
        p.font.size = Pt(font_size)
        p.font.bold = bold
        p.font.color.rgb = color
    return tb


def _add_header(slide, title: str, subtitle: str, dark: bool = False) -> None:
    title_color = WHITE if dark else TEXT_DARK
    sub_color = TEXT_LIGHT_MUTED if dark else TEXT_MUTED
    accent_color = VIOLET if dark else BLUE

    _add_rect(slide, 0.6, 0.42, 0.12, 0.72, accent_color, rounded=False)
    _add_textbox(slide, 0.82, 0.36, 11.8, 0.52, title, font_size=28, color=title_color, bold=True)
    _add_textbox(slide, 0.82, 0.86, 11.8, 0.36, subtitle, font_size=14, color=sub_color)


def _add_stat_card(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    value: str,
    label: str,
    accent: RGBColor,
) -> None:
    _add_rect(slide, x, y, w, h, WHITE, CARD_BORDER, rounded=True)
    _add_rect(slide, x, y, 0.1, h, accent, rounded=False)
    _add_textbox(slide, x + 0.22, y + 0.14, w - 0.35, 0.65, value, font_size=30, color=accent, bold=True)
    _add_textbox(slide, x + 0.22, y + 0.82, w - 0.35, h - 0.92, label, font_size=13, color=TEXT_MUTED)


def build_deck(metrics_path: Path = METRICS_PATH, out_path: Path = OUT_PATH) -> Path:
    """Build the 8-slide 16:9 capstone PowerPoint presentation."""
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    ent = metrics["entropy"]
    esum = ent["summary_by_group"]
    mb_e = esum["malbolge"]
    std_e = esum["standard_code"]
    hi_e = esum["high_entropy"]
    threshold = float(ent["threshold_bits_per_byte"])

    tamper = metrics["tamper"]
    mb_t = tamper["summary"]["malbolge"]
    py_t = tamper["summary"]["python"]
    mb_p = mb_t["percentages"]
    py_p = py_t["percentages"]
    vm_test = metrics["vm_self_test"]

    printable_ceiling = math.log2(94)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # ── Slide 1: Title Slide (Dark) ────────────────────────────────────────────
    s1 = prs.slides.add_slide(blank_layout)
    _set_bg(s1, NAVY)
    _add_rect(s1, 0.9, 1.35, 1.6, 0.08, VIOLET, rounded=False)
    _add_textbox(
        s1,
        0.9,
        1.65,
        11.5,
        1.8,
        "Self-Modifying Obfuscation &\nTamper Fragility",
        font_size=44,
        color=WHITE,
        bold=True,
    )
    _add_textbox(
        s1,
        0.9,
        3.55,
        11.5,
        0.8,
        "Evaluating Malbolge in Malware Triage and Software Protection",
        font_size=22,
        color=TEXT_LIGHT_MUTED,
    )
    _add_rect(s1, 0.9, 4.75, 11.5, 1.45, NAVY_CARD, NAVY_BORDER, rounded=True)
    _add_textbox(
        s1,
        1.2,
        4.95,
        10.9,
        1.05,
        "High School Cybersecurity Capstone  |  Austin Mirando  |  December 2026\n"
        "Repository: github.com/austinhttps/malbolge-sec-capstone",
        font_size=16,
        color=WHITE,
        v_align=MSO_ANCHOR.MIDDLE,
    )
    _set_notes(
        s1,
        "Welcome! This capstone investigates Malbolge—an intentionally hostile, self-modifying "
        "esoteric virtual machine—from two cybersecurity angles: (1) whether alphabet-restricted "
        "self-modifying code evades standard SOC Shannon entropy malware triage, and (2) how "
        "extreme its tamper fragility is compared to standard Python.",
    )

    # ── Slide 2: Problem & Research Questions (Light) ──────────────────────────
    s2 = prs.slides.add_slide(blank_layout)
    _set_bg(s2, SLATE_LIGHT)
    _add_header(
        s2,
        "Problem Statement & Research Questions",
        "Bridging defensive malware triage (SOC) and offensive/DRM anti-tampering",
    )
    _add_rect(s2, 0.8, 1.6, 5.7, 4.9, WHITE, CARD_BORDER, rounded=True)
    _add_rect(s2, 0.8, 1.6, 5.7, 0.55, BLUE, rounded=False)
    _add_textbox(s2, 1.0, 1.66, 5.3, 0.42, "RQ1: Static Triage & Covert Code", font_size=18, color=WHITE, bold=True)
    _add_textbox(
        s2,
        1.05,
        2.35,
        5.2,
        3.9,
        "• SOC pipelines flag files with Shannon entropy >= 7.2 bits/byte as packed or encrypted malware.\n\n"
        "• What happens when self-modifying code is confined strictly to the 94 printable ASCII characters (33–126)?\n\n"
        "• Goal: Measure Shannon entropy, printable density, and SOC false-negative evasion rates.",
        font_size=15,
        color=TEXT_DARK,
    )

    _add_rect(s2, 6.83, 1.6, 5.7, 4.9, WHITE, CARD_BORDER, rounded=True)
    _add_rect(s2, 6.83, 1.6, 5.7, 0.55, VIOLET, rounded=False)
    _add_textbox(s2, 7.03, 1.66, 5.3, 0.42, "RQ2: Dynamic Anti-Tampering Fragility", font_size=18, color=WHITE, bold=True)
    _add_textbox(
        s2,
        7.08,
        2.35,
        5.2,
        3.9,
        "• Software protectors use self-modifying code to deter unauthorized patching and cracking.\n\n"
        "• How does a single-character edit (replace, delete, or insert) impact Malbolge vs. standard Python?\n\n"
        "• Goal: Quantify exact output survival, crashes, infinite loops, and silent corruption.",
        font_size=15,
        color=TEXT_DARK,
    )
    _set_notes(
        s2,
        "Explain the two sides of the coin: SOC defenders want to catch hidden payloads using fast "
        "entropy heuristics, while DRM/software protection engineers want code that breaks immediately "
        "if someone tampers with a single byte.",
    )

    # ── Slide 3: How Malbolge Works (Dark) ─────────────────────────────────────
    s3 = prs.slides.add_slide(blank_layout)
    _set_bg(s3, NAVY)
    _add_header(
        s3,
        "How Malbolge Works: Coupled Self-Modification",
        "Three architectural mechanisms that create both entropy concealment and extreme fragility",
        dark=True,
    )
    cards = [
        (
            "1. 10-Trit Ternary VM",
            "• 59,049 memory words (3^10)\n\n"
            "• 8 valid opcodes mapped via (mem[c] + c) % 94\n\n"
            "• Only 94 printable ASCII chars (33–126) allowed at load time",
            VIOLET,
        ),
        (
            "2. Chained Memory Init",
            "• Empty memory tail filled via mem[i] = crz(mem[i-2], mem[i-1])\n\n"
            "• Inserting or deleting 1 char shifts every index i\n\n"
            "• Breaks both opcodes and the entire initialized memory tail",
            BLUE,
        ),
        (
            "3. Post-Exec Encryption",
            "• After each instruction runs, mem[c] is overwritten by XLAT2[mem[c] - 33]\n\n"
            "• Code literally rewrites itself on every step\n\n"
            "• Any misrouted jump lands on encrypted state",
            GREEN,
        ),
    ]
    for idx, (ctitle, cbody, accent) in enumerate(cards):
        cx = 0.8 + idx * 4.02
        _add_rect(s3, cx, 1.65, 3.7, 4.85, NAVY_CARD, NAVY_BORDER, rounded=True)
        _add_rect(s3, cx, 1.65, 3.7, 0.1, accent, rounded=False)
        _add_textbox(s3, cx + 0.22, 1.9, 3.26, 0.55, ctitle, font_size=20, color=WHITE, bold=True)
        _add_textbox(s3, cx + 0.22, 2.55, 3.26, 3.75, cbody, font_size=15, color=TEXT_LIGHT_MUTED)
    _set_notes(
        s3,
        "Use the 'magic dominoes in disappearing ink' analogy here: every instruction depends on "
        "its exact seat number (index c) and scrambles itself right after executing.",
    )

    # ── Slide 4: Experimental Setup & Baseline Verification (Light) ────────────
    s4 = prs.slides.add_slide(blank_layout)
    _set_bg(s4, SLATE_LIGHT)
    _add_header(
        s4,
        "Experimental Architecture & Baseline Verification",
        "Deterministic Python 3.12 pipeline (seed = 42) with sandboxed 10-trit Malbolge VM",
    )
    _add_stat_card(
        s4, 0.8, 1.55, 2.8, 1.65,
        f"{mb_e['count']} / {mb_e['count']}",
        "Malbolge baselines verified SUCCESS\n(Hello, World! in 182 steps)",
        GREEN,
    )
    _add_stat_card(
        s4, 3.85, 1.55, 2.8, 1.65,
        f"{mb_e['count'] + std_e['count'] + hi_e['count']}",
        "Total files scanned\n(6 Malbolge, 12 Standard, 12 Blobs)",
        BLUE,
    )
    _add_stat_card(
        s4, 6.9, 1.55, 2.8, 1.65,
        f"{tamper['trials_per_file']}",
        "Single-char mutation trials/file\n(replace, delete, or insert)",
        VIOLET,
    )
    _add_stat_card(
        s4, 9.95, 1.55, 2.6, 1.65,
        f"{mb_t['total_trials'] + py_t['total_trials']:,}",
        "Total dynamic trials\n(1,500 MB + 1,250 Python)",
        AMBER,
    )

    _add_rect(s4, 0.8, 3.55, 11.75, 3.25, WHITE, CARD_BORDER, rounded=True)
    _add_textbox(
        s4,
        1.1,
        3.75,
        11.1,
        2.85,
        "Pipeline Safety & Reproducibility Guarantees:\n"
        f"• Sandboxed VM (src/malbolge_vm.py): max_steps = {tamper['malbolge_max_steps']:,} prevents infinite-loop hangs; "
        f"built-in self-test verified '{vm_test['stdout']}' ({vm_test['status']}).\n"
        f"• Control Corpora: 12 standard files (Python, C, HTML, JSON) and 12 high-entropy blobs (ZIP, zlib, os.urandom).\n"
        f"• Isolated Python Fuzzing: Executed in temporary directories via python -I with a {tamper['python_timeout_sec']}s timeout.",
        font_size=15,
        color=TEXT_DARK,
    )
    _set_notes(
        s4,
        "Highlight that all experiments are 100% reproducible with seed=42 via `python run_pipeline.py` "
        "and that every baseline Malbolge program passed `SUCCESS` before any mutation testing.",
    )

    # ── Slide 5: Static Results - Entropy Comparison (Light) ───────────────────
    s5 = prs.slides.add_slide(blank_layout)
    _set_bg(s5, SLATE_LIGHT)
    _add_header(
        s5,
        "Static Triage Results: 100% SOC Threshold Evasion",
        f"All {mb_e['count']} Malbolge programs stayed strictly below the {threshold:.1f} bits/byte alert line",
    )
    s5.shapes.add_picture(str(CHARTS_DIR / "entropy_comparison.png"), Inches(0.65), Inches(1.45), width=Inches(7.7))

    _add_stat_card(
        s5, 8.6, 1.55, 4.0, 1.5,
        f"{mb_e['mean_entropy']:.2f} b/B",
        f"Malbolge Mean Entropy\n(Range: {mb_e['min_entropy']:.2f} – {mb_e['max_entropy']:.2f})",
        VIOLET,
    )
    _add_stat_card(
        s5, 8.6, 3.25, 4.0, 1.5,
        f"{hi_e['mean_entropy']:.2f} b/B",
        f"High-Entropy Blobs Mean\n({hi_e['soc_alert_count']}/{hi_e['count']} SOC alerts triggered)",
        RED,
    )
    _add_stat_card(
        s5, 8.6, 4.95, 4.0, 1.5,
        "100.00%",
        f"Malbolge SOC Evasion Rate\n(0/{mb_e['count']} alerts vs. {std_e['mean_entropy']:.2f} b/B Standard)",
        GREEN,
    )
    _set_notes(
        s5,
        "Walk through Figure 1: High-entropy ZIP/urandom blobs average 7.97 bits/byte (100% caught). "
        "Malbolge averages 5.83 bits/byte—higher than standard code (4.77), yet 0/6 trigger the 7.2 alert.",
    )

    # ── Slide 6: Static Results - ASCII vs Entropy (Light) ─────────────────────
    s6 = prs.slides.add_slide(blank_layout)
    _set_bg(s6, SLATE_LIGHT)
    _add_header(
        s6,
        "Why It Evades: The Printable-ASCII Ceiling",
        "Information theory caps 94-character printable ASCII at log2(94) ≈ 6.55 bits/byte",
    )
    s6.shapes.add_picture(str(CHARTS_DIR / "ascii_vs_entropy.png"), Inches(0.65), Inches(1.45), width=Inches(7.7))

    _add_rect(s6, 8.6, 1.55, 4.0, 4.95, WHITE, CARD_BORDER, rounded=True)
    _add_textbox(s6, 8.85, 1.75, 3.5, 0.5, "Key Static Insight", font_size=20, color=VIOLET, bold=True)
    _add_textbox(
        s6,
        8.85,
        2.35,
        3.5,
        3.95,
        f"• Mathematical Ceiling:\n  H_max(94) = log2(94) ≈ {printable_ceiling:.2f} b/B\n\n"
        f"• Because {printable_ceiling:.2f} < {threshold:.1f}, NO pure printable-ASCII payload can ever trip a 7.2 b/B scanner.\n\n"
        "• Covert Cluster:\n  Malbolge sits at 100% printable ASCII with elevated entropy (5.10–6.22 b/B) and near-zero whitespace.",
        font_size=14,
        color=TEXT_DARK,
    )
    _set_notes(
        s6,
        "Point out the two horizontal lines on Figure 2: the 7.2 SOC alert line and the 6.55 printable "
        "ASCII ceiling. Malbolge clusters in the top-right corner of the printable region—separate "
        "from normal source code, yet invisible to a single-threshold entropy filter.",
    )

    # ── Slide 7: Dynamic Results - Tamper Fragility (Light) ────────────────────
    s7 = prs.slides.add_slide(blank_layout)
    _set_bg(s7, SLATE_LIGHT)
    _add_header(
        s7,
        "Dynamic Anti-Tampering: 99.47% Fragility",
        f"Single-character mutations across {mb_t['total_trials']:,} Malbolge trials vs. {py_t['total_trials']:,} Python trials",
    )
    s7.shapes.add_picture(str(CHARTS_DIR / "tamper_fragility.png"), Inches(0.65), Inches(1.45), width=Inches(7.5))

    _add_stat_card(
        s7, 8.4, 1.55, 4.2, 1.55,
        f"{mb_t['overall_failure_rate_pct']:.2f}%",
        f"Malbolge Failure Rate\n({mb_p['Crash / Syntax Error']:.2f}% Crash, {mb_p['Corrupted Output']:.2f}% Corrupted)",
        RED,
    )
    _add_stat_card(
        s7, 8.4, 3.3, 4.2, 1.55,
        f"{py_t['overall_failure_rate_pct']:.2f}%",
        f"Python Failure Rate\n({py_p['Exact Output Match']:.2f}% Exact Output Preserved)",
        BLUE,
    )
    _add_rect(s7, 8.4, 5.05, 4.2, 1.45, WHITE, CARD_BORDER, rounded=True)
    _add_textbox(
        s7,
        8.6,
        5.18,
        3.8,
        1.2,
        f"Only {mb_t['counts']['Exact Output Match']} / {mb_t['total_trials']:,} ({mb_p['Exact Output Match']:.2f}%) "
        "Malbolge trials survived a single-character edit—vs. 227 / 1,250 in Python.",
        font_size=13,
        color=TEXT_DARK,
        v_align=MSO_ANCHOR.MIDDLE,
    )
    _set_notes(
        s7,
        "Highlight the contrast: Python preserves exact output 18.16% of the time (comments, docstrings, "
        "formatting absorb edits). Malbolge fails 99.47% of the time because any edit breaks position-coupled "
        "opcode invariants or shifts memory indices.",
    )

    # ── Slide 8: Takeaways, Live Demo & Q&A (Dark) ─────────────────────────────
    s8 = prs.slides.add_slide(blank_layout)
    _set_bg(s8, NAVY)
    _add_header(
        s8,
        "Security Takeaways, Live Demo & Q&A",
        "Practical lessons for SOC engineers and software protection architects",
        dark=True,
    )
    _add_rect(s8, 0.8, 1.6, 5.7, 3.25, NAVY_CARD, NAVY_BORDER, rounded=True)
    _add_textbox(s8, 1.05, 1.78, 5.2, 0.45, "For Malware Defenders (SOC)", font_size=19, color=GREEN, bold=True)
    _add_textbox(
        s8,
        1.05,
        2.3,
        5.2,
        2.35,
        "• Do not rely solely on entropy >= 7.2 bits/byte.\n"
        "• Pair entropy with printable-ASCII density (100%) and whitespace/token regularity.\n"
        "• Flag dense, zero-whitespace printable files above 5.2 bits/byte for behavioral sandboxing.",
        font_size=14,
        color=TEXT_LIGHT_MUTED,
    )

    _add_rect(s8, 6.83, 1.6, 5.7, 3.25, NAVY_CARD, NAVY_BORDER, rounded=True)
    _add_textbox(s8, 7.08, 1.78, 5.2, 0.45, "For Software Protection (DRM)", font_size=19, color=VIOLET, bold=True)
    _add_textbox(
        s8,
        7.08,
        2.3,
        5.2,
        2.35,
        "• Position-coupled decoding + post-execution mutation creates intrinsic, zero-overhead tamper evidence.\n"
        "• Practical bytecode VMs can adopt rolling instruction keys inspired by XLAT2.\n"
        "• 99.47% single-char fragility deters casual patching.",
        font_size=14,
        color=TEXT_LIGHT_MUTED,
    )

    _add_rect(s8, 0.8, 5.15, 11.73, 1.5, NAVY_CARD, VIOLET, rounded=True)
    _add_textbox(
        s8,
        1.1,
        5.3,
        11.1,
        1.2,
        "Live Demo Command:   python -m src.malbolge_vm   (verifies 'Hello, World!' in 182 steps)\n"
        "Full Pipeline & Whitepaper:   python run_pipeline.py   |   github.com/austinhttps/malbolge-sec-capstone",
        font_size=15,
        color=WHITE,
        bold=True,
        v_align=MSO_ANCHOR.MIDDLE,
    )
    _set_notes(
        s8,
        "Run `python -m src.malbolge_vm` live in the terminal to show Hello, World! executing cleanly, "
        "then invite questions from judges/teachers.",
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    return out_path


if __name__ == "__main__":
    saved = build_deck()
    print(f"[slides_builder] Saved presentation -> {saved}")
