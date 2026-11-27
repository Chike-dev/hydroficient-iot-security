# -*- coding: utf-8 -*-
"""build_deliverable.py - fill the Defense Experiment Results Template as a .docx
with the real experiment numbers and the two evidence images embedded."""
import os, json
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

HERE = os.path.dirname(os.path.abspath(__file__))
STEP = os.path.dirname(HERE)
SHOTS = os.path.join(STEP, "Screenshots")
OUT = os.path.join(STEP, "Project 6 Step 3 – Defense Experiment Results – Chike Okigbo.docx")

doc = Document()
doc.styles["Normal"].font.name = "Calibri"
doc.styles["Normal"].font.size = Pt(11)


def para(t="", b=False, size=11, after=6):
    p = doc.add_paragraph(); r = p.add_run(t); r.bold = b; r.font.size = Pt(size)
    p.paragraph_format.space_after = Pt(after); return p


def table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers)); t.style = "Light Grid Accent 1"
    for j, h in enumerate(headers):
        run = t.rows[0].cells[j].paragraphs[0].add_run(h); run.bold = True; run.font.size = Pt(10)
    for row in rows:
        cells = t.add_row().cells
        for j, v in enumerate(row):
            run = cells[j].paragraphs[0].add_run(str(v)); run.font.size = Pt(10)
    return t


def image(name, cap, width=6.3):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(os.path.join(SHOTS, name), width=Inches(width))
    c = doc.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = c.add_run(cap); r.italic = True; r.font.size = Pt(9); c.paragraph_format.space_after = Pt(10)


doc.add_heading("Defense Experiment Results – Project 6, Step 3", level=0)
para("The Grand Marina Hotel – HYDROLOGIC replay-defense experiments · "
     "Chike Okigbo · 7 November 2026", size=10, after=12)

# Part 1
doc.add_heading("Part 1: Hypotheses (predicted before running)", 1)
para("Predicted rejection rate for each defense against each attack, written before running "
     "the experiments, based on what each defense checks (Step 2).", size=10)
table(["Experiment", "Immediate Replay", "Delayed Replay", "Modified Replay"],
      [["No defense", "0%", "0%", "0%"],
       ["Timestamp only", "0%", "100%", "0%"],
       ["Counter only", "100%", "100%", "0%"],
       ["All defenses", "100%", "100%", "100%"]])

# Part 2
doc.add_heading("Part 2: Experiment Results (actual)", 1)
res = {(r["defense"], r["attack"]): r for r in
       json.load(open(os.path.join(HERE, "experiment_results.json")))}
labels = [("Experiment 1: No Defense (Baseline)", "none"),
          ("Experiment 2: Timestamp Only", "timestamp"),
          ("Experiment 3: Counter Only", "counter"),
          ("Experiment 4: All Defenses", "all")]
for title, d in labels:
    doc.add_heading(title, 2)
    rows = []
    for a, aname in [("immediate", "Immediate replay"), ("delayed", "Delayed replay"), ("modified", "Modified replay")]:
        r = res[(d, a)]
        rows.append([aname, r["accepted"], r["rejected"], f"{r['rejection_rate']:.0f}%"])
    table(["Attack Type", "Accepted", "Rejected", "Rejection Rate"], rows)

# Part 3
doc.add_heading("Part 3: Summary Table", 1)
table(["Defense", "Immediate Replay", "Delayed Replay", "Modified Replay"],
      [["No defense", f"{res[('none','immediate')]['rejection_rate']:.0f}%",
        f"{res[('none','delayed')]['rejection_rate']:.0f}%", f"{res[('none','modified')]['rejection_rate']:.0f}%"],
       ["Timestamp only", f"{res[('timestamp','immediate')]['rejection_rate']:.0f}%",
        f"{res[('timestamp','delayed')]['rejection_rate']:.0f}%", f"{res[('timestamp','modified')]['rejection_rate']:.0f}%"],
       ["Counter only", f"{res[('counter','immediate')]['rejection_rate']:.0f}%",
        f"{res[('counter','delayed')]['rejection_rate']:.0f}%", f"{res[('counter','modified')]['rejection_rate']:.0f}%"],
       ["All defenses", f"{res[('all','immediate')]['rejection_rate']:.0f}%",
        f"{res[('all','delayed')]['rejection_rate']:.0f}%", f"{res[('all','modified')]['rejection_rate']:.0f}%"]])

# Part 4
doc.add_heading("Part 4: Screenshots", 1)
para("Terminal output – experiment summary (all four configurations):", b=True, size=10, after=4)
image("p6_s3_terminal_summary.png", "defense_tester.py summary tables for none / timestamp / counter / all.", width=4.3)
para("defense_comparison.png chart:", b=True, size=10, after=4)
image("defense_comparison_small.png", "Grouped bar chart of rejection rate by defense configuration and attack type.")

# Part 5
doc.add_heading("Part 5: Hypothesis Comparison", 1)
para("1. Which predictions were correct?", b=True, size=10, after=2)
para("All twelve. Every predicted rejection rate matched the measured rate exactly: none = 0% "
     "across the board, timestamp-only = 100% only on the delayed attack, counter-only = 100% on "
     "immediate and delayed but 0% on modified, and all three = 100% everywhere.", size=10)
para("2. Which results surprised you? Were there combinations you expected to block that didn't, "
     "or vice versa?", b=True, size=10, after=2)
para("No outright surprises, but two results are the ones most people get wrong and are worth "
     "calling out. First, counter-only blocks the IMMEDIATE replay (100%) even though the "
     "timestamps are still fresh – the sequence number was already used, so timing is "
     "irrelevant. Second, counter-only FAILS on the modified replay (0%): the attacker assigns a "
     "new, higher sequence number, so the counter sees an unused number and lets it through even "
     "though the sensor data was tampered with. Timestamp-only failing on modified (0%) is the "
     "same lesson from the other side – a tampered message that is still fresh passes a "
     "freshness check.", size=10)
para("3. Why did individual defenses have gaps? What does each check, and not check?", b=True, size=10, after=2)
para("Each defense only inspects one property of the message. Timestamp checks when it was sent, "
     "so it catches stale replays but not a fresh one, and not tampering. The sequence counter "
     "checks ordering (has this number been used?), so it catches duplicates regardless of timing "
     "but not a forged higher number, and it says nothing about the contents. HMAC checks "
     "integrity (was any field changed?), so it catches tampering but not an unmodified byte-for-"
     "byte replay. Each gap is exactly another defense's strength, which is why only all three "
     "together reach 100% against immediate, delayed and modified attacks – the configuration "
     "recommended for The Grand Marina.", size=10)

doc.save(OUT)
print("wrote", OUT, os.path.getsize(OUT), "bytes")
