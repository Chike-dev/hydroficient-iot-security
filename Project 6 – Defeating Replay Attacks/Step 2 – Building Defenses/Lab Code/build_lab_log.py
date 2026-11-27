# -*- coding: utf-8 -*-
"""build_lab_log.py - build the Project 6 Step 2 lab log as a .docx.
Every number/line quoted is read from the captured logs in ..\\Screenshots."""
import os
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

HERE = os.path.dirname(os.path.abspath(__file__))
STEP = os.path.dirname(HERE)
SHOTS = os.path.join(STEP, "Screenshots")
OUT = os.path.join(STEP, "Project 6 Lab Log – Step 2_ Building Defenses – 2026-11-07.docx")
IMG_W = Inches(6.0)

doc = Document()
doc.styles["Normal"].font.name = "Calibri"
doc.styles["Normal"].font.size = Pt(11)


def para(text="", italic=False, size=11, space_after=6):
    p = doc.add_paragraph(); r = p.add_run(text); r.italic = italic
    r.font.size = Pt(size); p.paragraph_format.space_after = Pt(space_after); return p


def bullets(items):
    for it in items:
        doc.add_paragraph(it, style="List Bullet")


def image(name, caption):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(os.path.join(SHOTS, name), width=IMG_W)
    c = doc.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = c.add_run(caption); r.italic = True; r.font.size = Pt(9)
    c.paragraph_format.space_after = Pt(10)


doc.add_heading("Project 6 – Step 2: Building Defenses", level=0)
para("Lab log · Chike Okigbo · 7 November 2026", italic=True, space_after=12)

doc.add_heading("Objective", 1)
para("Close the replay gap proved in Step 1 by adding three checks to the pipeline: "
     "timestamp freshness, a per-device sequence counter, and an HMAC-SHA256 signature over "
     "the whole message. Deploy the defended publisher and subscriber, confirm legitimate "
     "messages are accepted, then replay against them and watch the subscriber reject every one "
     "with a reason.")

doc.add_heading("Environment", 1)
bullets([
    "Windows 11, Anaconda Python 3, paho-mqtt; Mosquitto 2.x broker on localhost:8883 (the "
    "Project 5 mTLS config and cert chain, copied into this step's folder).",
    "Provided and read in full before running (both talk only to localhost:8883 with "
    "device-001's cert; hmac/hashlib are standard-library): publisher_defended.py and "
    "subscriber_defended.py. Confirmed before running that the publisher's compute_hmac and "
    "the subscriber's verify_hmac agree on a sample message, and that a tampered message fails.",
    "replay_attacker.py reused from Step 1 (Extern-owned).",
    "SHARED_SECRET matches between publisher and subscriber; MAX_AGE_SECONDS = 30.",
])

doc.add_heading("How the three defenses fit together", 1)
bullets([
    "Timestamp (MAX_AGE_SECONDS=30): reject anything older than the window. Catches stale "
    "replays; misses a replay sent within the window.",
    "Sequence counter (per device_id): reject any sequence <= the highest seen from that "
    "device. Catches duplicates regardless of timing; misses a forged future sequence.",
    "HMAC-SHA256 over json.dumps(msg, sort_keys=True) minus the hmac field, compared with "
    "hmac.compare_digest: reject any modified field. Catches tampering; misses an unmodified "
    "byte-for-byte replay.",
    "The subscriber runs them fail-fast in the order HMAC → timestamp → sequence and "
    "stops at the first failure. No single check covers every case; together they leave no gap.",
])

doc.add_heading("Part 1 – the defended pipeline accepts legitimate messages", 1)
para("Publisher sends five readings (seq 1–5), each carrying a sequence number and a fresh "
     "HMAC. The subscriber accepts all five, all three checks PASS:")
image("p6_s2_a_accepted.png", "Part 1: five fresh messages accepted, HMAC + timestamp + sequence all PASS.")
image("p6_s2_d_publisher.png", "Publisher side: each message stamped with an incrementing seq and a different HMAC.")

doc.add_heading("Part 2 – replay after 30 s is rejected (timestamp)", 1)
para("The attacker captured the same five messages. After waiting so their timestamps expire, "
     "replaying them makes the subscriber reject all five. The HMAC is still valid (the payload "
     "is unchanged) and the sequence is never reached — the timestamp check fires first "
     "because the messages are 38–54 s old against a 30 s window:")
image("p6_s2_b_rejected_timestamp.png", "Part 2: five stale replays rejected on the TIMESTAMP check (ages 54.5s → 38.5s).")

doc.add_heading("Part 3 – quick replay is rejected (sequence)", 1)
para("Restarting the subscriber resets its counters. The publisher sends seq 1–3 (accepted), "
     "then the attacker replays them immediately — within the 30 s window, so the timestamp "
     "is still fresh. This time the sequence counter is what catches them:")
image("p6_s2_c_quick_replay_sequence.png",
      "Part 3: an immediate replay passes the timestamp check but is rejected on SEQUENCE "
      "(Sequence 1/2/3 <= last seen 3).")

doc.add_heading("Result table", 1)
t = doc.add_table(rows=4, cols=5); t.style = "Light Grid Accent 1"
hdr = ["Scenario", "HMAC", "Timestamp", "Sequence", "Result"]
rows = [
    ["Fresh message from defended publisher", "PASS", "PASS", "PASS", "ACCEPTED"],
    ["Replay after 30+ seconds", "PASS", "FAIL", "(not reached)", "REJECTED"],
    ["Replay within the window (~immediate)", "PASS", "PASS", "FAIL", "REJECTED"],
]
for j, h in enumerate(hdr):
    c = t.rows[0].cells[j].paragraphs[0].add_run(h); c.bold = True; c.font.size = Pt(10)
for i, row in enumerate(rows, 1):
    for j, val in enumerate(row):
        r = t.rows[i].cells[j].paragraphs[0].add_run(val); r.font.size = Pt(10)

doc.add_heading("One honest divergence from the course sample", 1)
para("The course's Part 2 example shows a SEQUENCE failure for a replay after 30 seconds. My "
     "run shows a TIMESTAMP failure, and that is the correct result: validation is fail-fast in "
     "the order HMAC → timestamp → sequence, so a replay that is already stale trips the "
     "timestamp check and never reaches the sequence check. The sequence counter is what catches "
     "a replay that is still fresh — which is exactly Part 3. Both screenshots were submitted "
     "as the deliverable (ACCEPTED for Part 1, the TIMESTAMP rejections for Part 2); keeping the "
     "real output rather than forcing the sample's label is the point of running it.")

doc.add_heading("Next up", 1)
para("Step 3 – Attack and Defense Lab: run systematic experiments measuring how effective "
     "each defense is on its own (timestamp-only, sequence-only, HMAC-only) versus all three, so "
     "the recommendation to Marcus is backed by numbers, not just a working demo.")

doc.save(OUT)
print("wrote", OUT)
