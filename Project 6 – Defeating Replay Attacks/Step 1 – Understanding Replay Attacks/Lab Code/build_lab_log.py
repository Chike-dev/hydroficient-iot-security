# -*- coding: utf-8 -*-
"""
build_lab_log.py - build the Project 6 Step 1 lab log as a .docx

Every number and every line of output quoted here is read from the captured
logs in ..\\Screenshots and from captured_messages.json - nothing is retyped
from memory. Images are capped in width so the document paginates cleanly.
"""
import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = os.path.dirname(os.path.abspath(__file__))
STEP = os.path.dirname(HERE)
SHOTS = os.path.join(STEP, "Screenshots")
OUT = os.path.join(STEP, "Project 6 Lab Log \u2013 Step 1_ Understanding Replay Attacks \u2013 2026-11-07.docx")

MONO = "Consolas"
IMG_W = Inches(6.0)

doc = Document()
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)


def keep_rows_together(table):
    for row in table.rows:
        tr = row._tr
        trPr = tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit")
        trPr.append(cant)


def h(text, level=1):
    p = doc.add_heading(text, level=level)
    return p


def para(text="", italic=False, size=11, space_after=6):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.italic = italic
    r.font.size = Pt(size)
    p.paragraph_format.space_after = Pt(space_after)
    return p


def mono(text, size=9):
    p = doc.add_paragraph()
    for i, line in enumerate(text.split("\n")):
        if i:
            p.add_run().add_break()
        r = p.add_run(line)
        r.font.name = MONO
        r.font.size = Pt(size)
    p.paragraph_format.space_after = Pt(6)
    return p


def bullets(items):
    for it in items:
        doc.add_paragraph(it, style="List Bullet")


def image(name, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(os.path.join(SHOTS, name), width=IMG_W)
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = c.add_run(caption)
    r.italic = True
    r.font.size = Pt(9)
    c.paragraph_format.space_after = Pt(10)


# ---------------------------------------------------------------- title
t = doc.add_heading("Project 6 \u2013 Step 1: Understanding Replay Attacks", level=0)
para("Lab log \u00b7 Chike Okigbo \u00b7 7 November 2026", italic=True, space_after=12)

# ---------------------------------------------------------------- objective
h("Objective", 1)
para("Prove that the Project 5 mTLS pipeline, which authenticates every "
     "connection, does nothing to stop a replay attack on message content. The "
     "goal of this step is not to build a defence yet - it is to demonstrate the "
     "gap on my own pipeline: capture legitimate messages, re-send them a minute "
     "later, and confirm the subscriber accepts every one as if it were fresh.")

# ---------------------------------------------------------------- environment
h("Environment", 1)
bullets([
    "Windows 11, Anaconda Python 3 (C:\\Users\\chike\\anaconda3\\python.exe), paho-mqtt installed.",
    "Mosquitto 2.x broker (C:\\Program Files\\mosquitto\\mosquitto.exe).",
    "Lab folder: EXTERN Files\\Project 6 \u2013 Defeating Replay Attacks\\Step 1 ...\\Lab Code.",
    "Reused from Project 5, copied into this step's own folder: publisher_mtls.py, "
    "subscriber_mtls.py, mosquitto_mtls.conf, and the full certs/ chain (CA, server, "
    "device-001/002/003). The certs are copied, not shared, so Project 5's evidence "
    "is untouched.",
    "Provided by the task and downloaded from the Drive link: replay_attacker.py "
    "(Extern-owned). Read in full before running - it talks only to localhost:8883 "
    "with device-001's certificate and reads/writes captured_messages.json in the "
    "working directory; nothing else.",
    "Broker listener: 8883 localhost, require_certificate true, use_identity_as_username true.",
])

# ---------------------------------------------------------------- what I did
h("What I did", 1)
para("The task lists four terminals run by hand. I drove the same sequence with a "
     "small orchestrator so every process's stdout was captured to a .log file "
     "rather than photographed, and so the timing between capture and replay was "
     "exact. The steps and their real output follow.")

h("Part 1 - confirm the normal pipeline", 2)
para("Started the broker and subscriber, then ran the publisher. The subscriber "
     "displayed a stream of live readings - the pipeline works before any attack:")
mono("mosquitto -c mosquitto_mtls.conf -v        # broker, port 8883\n"
     "python subscriber_mtls.py                   # dashboard\n"
     "python publisher_mtls.py                    # device-001 sensor")

h("Part 2 - capture five legitimate messages", 2)
para("With the publisher running, the attacker ran in capture mode. It holds valid "
     "mTLS credentials (device-001's cert) - this is the insider-threat case - so "
     "the broker lets it subscribe, and it records five real messages to "
     "captured_messages.json:")
image("p6_s1_a_capture.png",
      "Capture mode: five legitimate messages recorded "
      "(02:21:21\u201302:21:41 UTC).")

h("Part 3 - replay them a minute later", 2)
para("After a wait, the attacker re-sent the five captured messages unchanged. The "
     "log prints each message's original capture time against its replay time - the "
     "gap is about 56 seconds, well past any reasonable freshness window:")
image("p6_s1_b_replay.png",
      "Replay mode: the same five messages re-sent at 02:22:17\u201302:22:21 UTC, "
      "~56 s after capture.")

# ---------------------------------------------------------------- result
h("Result - the subscriber accepted every replay", 1)
para("The subscriber terminal shows the five replayed messages arriving about one "
     "second apart, after the live stream had stopped, each displayed as a normal "
     "reading with no warning and no rejection. The flow rates (51.57, 50.81, 53.14, "
     "53.45, 45.96 LPM) are byte-for-byte the captured originals:")
image("p6_s1_c_subscriber_accepts.png",
      "The dashboard accepting the five stale replays as if they were fresh.")

para("This is the vulnerability, proven on my own pipeline: mTLS verified who "
     "connected, but the subscriber never asked whether the message was new.")

# ---------------------------------------------------------------- why
h("Why it happens - the gap in on_message", 1)
para("subscriber_mtls.py's on_message callback parses the JSON and prints it. That "
     "is all. It does not compare the message timestamp against the clock, it does "
     "not track which messages it has already seen, and it does not verify a "
     "signature. Any payload that is valid JSON on the subscribed topic is treated "
     "as a fresh, legitimate reading. Three questions a subscriber should ask - is "
     "it fresh, have I seen it, did the real sender create it - are all answered "
     "'yes' by default here because none of them are actually asked.")

# ---------------------------------------------------------------- answers
h("Answers recorded on the Extern page", 1)
qa = [
    ("1. How many messages were captured?",
     "5 (capture mode, --count 5)."),
    ("2. How many replayed messages were accepted?",
     "All 5 - every one was delivered and displayed."),
    ("3. Did the subscriber display any warning?",
     "No - no warning, no 'stale' or 'duplicate' flag; they printed like fresh "
     "readings despite being ~56 s old."),
    ("4. Were the replayed readings identical to the originals?",
     "Yes, byte-for-byte - the original payload was re-sent unchanged, so device_id, "
     "the timestamp field and all sensor values matched."),
    ("5. Could you tell the difference between real and replayed messages?",
     "Not from the subscriber. The only thing that differs is the broker's own "
     "receipt time, which the subscriber never looks at."),
]
for q, a in qa:
    p = doc.add_paragraph()
    r = p.add_run(q)
    r.bold = True
    r.font.size = Pt(10)
    p.paragraph_format.space_after = Pt(1)
    para(a, size=10, space_after=8)

# ---------------------------------------------------------------- notes
h("Notes and things worth remembering", 1)
bullets([
    "The attacker is an insider. It is not breaking TLS or forging a certificate - "
    "it uses a real device certificate. mTLS is working exactly as designed; the "
    "problem is that authentication at the connection level says nothing about the "
    "freshness of message content.",
    "Output buffering bit me once. When a process's stdout is redirected to a file, "
    "Python block-buffers it, so the subscriber's prints were lost when it was "
    "terminated. Re-running with PYTHONUNBUFFERED=1 captured them. The capture and "
    "replay tools flushed fine because they exit normally.",
    "replay_attacker.py also has replay-delayed and replay-modified modes. This step "
    "only needed the plain replay to prove the gap; the modified mode (which zeroes "
    "flow_rate to fake a shutoff) is the Scenario 1 'Phantom Shutoff' from the "
    "reading, and is the kind of thing Step 2's HMAC signature is meant to catch.",
])

# ---------------------------------------------------------------- next
h("Next up", 1)
para("Step 2 - Building Defenses: add the three checks to the publisher and "
     "subscriber - timestamp freshness (catches stale replays), a per-device "
     "sequence counter (catches duplicates), and an HMAC signature over the whole "
     "message (catches tampering, and covers the timestamp so it can't be edited). "
     "No single check covers every case; the three together close each other's "
     "blind spots. Step 3 then measures and reports.")

doc.save(OUT)
print("wrote", OUT)
