"""
5_build_lab_log.py - the Step 4 lab log

Same purpose as the Step 2 and Step 3 lab logs: what was run, what the provided
material got wrong, and why the evidence ended up where it did.
"""

import os
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(
    HERE, "..",
    "Project 5 Lab Log – Step 4_ Verify and Document – 2026-10-26.docx",
)

doc = Document()


def para(text="", bold=False, italic=False, size=11, space_after=8):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    p.paragraph_format.space_after = Pt(space_after)
    return p


def mono(text, size=9):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = "Consolas"
    run.font.size = Pt(size)
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.space_after = Pt(8)
    return p


def bullet(text):
    p = doc.add_paragraph(text, style="List Bullet")
    p.paragraph_format.space_after = Pt(4)
    return p


doc.add_heading("Project 5 Lab Log — Step 4: Verify and Document", level=0)
para("Chike Okigbo · 26–27 October 2026", italic=True, size=10, space_after=14)

# ---------------------------------------------------------------------------
doc.add_heading("What this step asked for", level=1)
para(
    "Attack the mTLS pipeline built in Step 2 and prove the identity controls hold: four "
    "scenarios (valid certificate, no certificate, certificate from a foreign CA, expired "
    "certificate), each with its result, its error message and a screenshot, and then a "
    "provisioning policy for The Grand Marina. This log covers the whole step, task by task."
)

# ---------------------------------------------------------------------------
doc.add_heading("Setup", level=1)
para(
    "Step 4 got its own Lab Code folder rather than reusing Step 2's, because the test script "
    "writes new certificates (wrong-ca.pem, wrong-device.pem, expired-device.pem) into certs/ "
    "and there was no reason to let it modify the certificate set that Step 2's evidence rests "
    "on. The CA, server and device certificates were copied across; mosquitto_mtls.conf came over "
    "unchanged, still on listener 8883 localhost with require_certificate true, "
    "use_identity_as_username true and allow_anonymous false."
)
para(
    "identity_tester.py was downloaded from the link in the task. It was read before it was run: "
    "it talks only to localhost:8883 and writes only into certs/ — no subprocess calls, no "
    "outbound network, nothing that reaches outside the lab folder."
)
para(
    "The broker logs to a file rather than to a console, for the reason found in Step 3: a "
    "console-attached Mosquitto blocks on every log line. Here it matters for a second reason too "
    "— the broker log is the evidence, so it needs to be a file that can be kept."
)

# ---------------------------------------------------------------------------
doc.add_heading("Finding 1 — the test script cannot report the error it asks you to record", level=1)
para(
    "All four scenarios behaved correctly on the first run: 4/4 passed. But for B, C and D the "
    "script printed only:"
)
mono("Error:    Connection failed with rc=-1")
para(
    "That is not an error message, and the task specifically asks for the exact SSL error. The "
    "reason is in how the rejection happens. The broker refuses the device during the TLS "
    "handshake, so the connection never becomes an MQTT session — there is no CONNACK to carry a "
    "reason code, paho's on_connect callback never fires, and the script's rc stays at its "
    "initialised -1. The script's except ssl.SSLError branch does not catch it either, because by "
    "the time the alert arrives the work has moved into the network loop thread."
)
para(
    "Rather than patch the provided script, I took the error from the side that actually produced "
    "it. The broker log has all three messages verbatim, and they match Maya's table for B and C:"
)
mono(
    "B:  error:0A0000C7:SSL routines::peer did not return a certificate\n"
    "C:  error:0A000086:SSL routines::certificate verify failed\n"
    "D:  error:0A000086:SSL routines::certificate verify failed"
)
para(
    "Each scenario's evidence image therefore shows the client output and the broker lines from "
    "the same run, one above the other, so the rc=-1 and the real message sit together."
)

# ---------------------------------------------------------------------------
doc.add_heading("Finding 2 — scenarios C and D are indistinguishable in the broker log", level=1)
para(
    "Maya's guide predicts \"certificate has expired\" for scenario D. Mosquitto never prints it. "
    "It logs the same error:0A000086 — certificate verify failed — that scenario C produces, "
    "because that is OpenSSL's generic result for a chain that fails verification. The specific "
    "reason is available to the verify callback but is not written to the log at this level."
)
para(
    "This is the one place where what happened and what the course material said would happen do "
    "not agree, and it is not a cosmetic difference. On the log alone there is no way to tell a "
    "foreign certificate from one of our own that has gone stale, and those call for opposite "
    "responses: one is an intruder, the other is a maintenance job. I verified both certificates "
    "directly against the CA to get the reason OpenSSL does not log:"
)
mono(
    "$ openssl verify -CAfile certs/ca.pem certs/wrong-device.pem\n"
    "error 20 at 0 depth lookup: unable to get local issuer certificate\n"
    "\n"
    "$ openssl verify -CAfile certs/ca.pem certs/expired-device.pem\n"
    "error 10 at 0 depth lookup: certificate has expired"
)
para(
    "The expired certificate's issuer is \"Hydroficient IoT CA\" — our own signature, valid "
    "27 Sep to 26 Oct 2026, rejected purely on its dates. That comparison went into the "
    "deliverable as its own piece of evidence, and it is the honest answer to Maya's "
    "\"explain why each rejection happened, not just that it did\"."
)

# ---------------------------------------------------------------------------
doc.add_heading("On the screenshots", level=1)
para(
    "The runs were captured to .log files by the runner script (Tee-Object) at the time they ran. "
    "The images in the deliverable are those .log files rendered to PNG in a terminal style by "
    "3_render_evidence.py — every character in them comes from the captured logs, nothing is "
    "retyped. The raw .log files are kept in Screenshots/ next to the images so the rendering can "
    "be checked against the source at any time."
)

# ---------------------------------------------------------------------------
doc.add_heading("What the four tests do not cover", level=1)
bullet(
    "A stolen but valid certificate. The sensors are physically reachable and their keys sit in "
    "device flash; a copied key connects as that device and passes every one of these tests. "
    "Closing that needs revocation (a CRL), which is not configured here."
)
bullet(
    "Revocation before expiry. Expiry ends access on a fixed future date; it does nothing about a "
    "device compromised today."
)
bullet(
    "Continuous verification. These four ran once, by hand. Maya's point about nightly automated "
    "identity tests is the thing that would catch require_certificate being removed from the "
    "config by accident."
)

# ---------------------------------------------------------------------------
doc.add_heading("Finding 3 — Word and Google Docs do not paginate the same document the same way", level=1)
para(
    "The deliverable was built with python-docx and checked in Word, where it came to 8 pages "
    "with every table intact. Uploaded to Drive and opened in Google's viewer, the same file was "
    "9 pages and the Scenario A result table had split, leaving its last row stranded alone at "
    "the top of the following page."
)
para(
    "Two settings fix it, and both are needed because they do different jobs: cantSplit on each "
    "row stops a single row spanning a page boundary, and keep-with-next on every row but the "
    "last keeps the rows of a table together. Word's own layout happened not to need either; "
    "Google's did. Image heights were also capped (3.0 in) so a capture fits underneath its own "
    "analysis instead of being pushed to the next page and leaving most of a page white — that "
    "alone took the document from 13 pages to 8."
)
para(
    "Worth remembering for any later deliverable: checking a generated .docx only in the "
    "application that will not be used to read it is not checking it."
)

doc.add_heading("Task 4 — writing the provisioning policy", level=1)
para(
    "The second deliverable of the step. Extern supplies a template and a worked sample (Alex "
    "Chen's MedVault policy for Riverside General). The template is a skeleton of blanks; the "
    "sample shows the expected depth and, more usefully, the register — it translates each "
    "technical term into plain language for an approver who is not an engineer."
)
para(
    "Every factual claim in the policy was taken from this project rather than invented, which "
    "meant reading the real artefacts first: the certificate subjects, validity dates and SHA-256 "
    "fingerprints out of certs/ with openssl, and the key sizes and lifetimes out of "
    "generate_client_certs.py. That gives the Hydroficient IoT CA as 4096-bit RSA / SHA-256 "
    "valid to 18 Oct 2036, device certificates as 2048-bit RSA / 365 days expiring 21 Oct 2027, "
    "and the three broker settings the policy leans on — require_certificate true, "
    "use_identity_as_username true, allow_anonymous false."
)
para(
    "One discrepancy worth noting: the course material lists the three device certificates as "
    "valid until Feb 2027, but the certificates actually generated in Step 2 expire 21 Oct 2027. "
    "The policy uses the real dates, because a rotation schedule built on the wrong expiry date "
    "would be worse than no schedule."
)
para(
    "Two decisions in the policy are mine rather than the template's. Rotation revokes the old "
    "certificate only after the new one is installed and verified — revoking first takes the "
    "sensor offline with nothing tested to replace it. And the policy ends with a short section "
    "naming its own gaps: revocation is manual because the broker has no CRL checking configured, "
    "and a stolen-but-valid certificate still connects. Both were found in Step 4's testing, and "
    "a policy that quietly implies otherwise would be misleading to the person who inherits it."
)

doc.add_heading("Task 5 — See What's Coming Next", level=1)
para(
    "A reading, not a build. Two things in it are worth keeping. First, the narrative singles out "
    "the revocation section of the policy as the part that was not taught — which is the one "
    "section that came out of my own testing rather than the course material, so the habit it "
    "rewards is the one to keep: run the attacks, notice what they do not cover, and say so in "
    "the deliverable. Second, it names the gap Project 6 closes, and it is a real one: mTLS "
    "proves who sent a message and nothing about when. A captured message replayed later has a "
    "valid certificate and intact encryption, and the subscriber I built in Step 2 would accept "
    "it without question."
)
para(
    "The full notes, including the Week 5 position summary and the Project 6 outline, are in "
    "“Step 4 Summary (Lecture) — Verify and Document.docx” alongside this log."
)

doc.add_heading("Task 6 — Project Recap", level=1)
para(
    "Six reflection questions on the site: highlight reel, the skill that improved most, the "
    "hardest part, one thing to change, a project emoji, and when to start the next project. No "
    "right answers and nothing to build. The questions are recorded in the lecture summary so "
    "they survive outside Extern."
)

doc.add_heading("State at the end of the session", level=1)
bullet(
    "Tasks 1–5 of 6 complete. The Identity Attack Simulations deliverable was submitted to "
    "Extern on 26 Oct 2026 and the Device Provisioning Policy on 27 Oct 2026, both as Drive "
    "links shared “anyone with the link can view”."
)
bullet(
    "Task 4 also required a short written answer on the page — what happens if a sensor is "
    "stolen — answered for Marcus rather than for an engineer: the certificate is revoked "
    "within 15 minutes so the hardware is useless, the affected water system is named so manual "
    "checks can cover it, broker logs are reviewed within 24 hours, the replacement gets a new "
    "key pair and the stolen certificate is permanently blacklisted. The answer states the "
    "caveat as well: revocation is manual today because the broker has no CRL checking."
)
bullet("Task 6 (Project Recap) outstanding — reflection form, not yet submitted.")
bullet("Broker stopped; port 8883 free.")
bullet(
    "The submitted attack-simulations copy is the .docx in Drive, not a Google Doc: a Google Doc "
    "could carry the text and tables but not the six evidence images. The version submitted is "
    "the 9-page build; the local file has since had the table-splitting fix of Finding 3 applied "
    "and is 8 pages. The content of the two is identical."
)
bullet(
    "Two superseded Google Docs are still in the Project 5 Drive folder, marked SUPERSEDED and "
    "UNUSED in their titles, kept until I confirm they can be binned."
)

doc.save(OUT)
print(f"Wrote {os.path.abspath(OUT)}")
