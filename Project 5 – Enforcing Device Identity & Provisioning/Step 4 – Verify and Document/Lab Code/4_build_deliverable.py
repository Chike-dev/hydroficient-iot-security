"""
4_build_deliverable.py - assemble the Step 4 identity attack simulation deliverable

Follows the Extern template (Scenario A-D tables, analysis, screenshot, summary
worksheet) and fills it with the results captured by 2_run_identity_tests.ps1
and rendered by 3_render_evidence.py.
"""

import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "..", "Screenshots")
OUT = os.path.join(
    HERE, "..",
    "Project 5 Step 4 – Identity Attack Simulations – Chike Okigbo.docx",
)

doc = Document()


def plain_styles(document):
    """Plain black-on-white formatting: one font, black headings, 1in margins."""
    for section in document.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)

    normal = document.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.font.color.rgb = RGBColor(0, 0, 0)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15

    # The built-in heading styles are blue and have a border under Heading 1.
    # Strip both so the document reads as plain text with bold headings.
    for name, size in (("Title", 20), ("Heading 1", 14), ("Heading 2", 12)):
        style = document.styles[name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.italic = False
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.space_before = Pt(14)
        style.paragraph_format.space_after = Pt(6)
        style.paragraph_format.keep_with_next = True
        pr = style.element.get_or_add_pPr()
        for border in pr.findall(qn("w:pBdr")):
            pr.remove(border)


plain_styles(doc)


def para(text="", bold=False, italic=False, size=11, align=None, space_after=6):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    if align:
        p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    # The bold paragraphs are the question lead-ins ("Analysis: ..."). Keeping
    # them with what follows stops one stranding alone at the foot of a page.
    p.paragraph_format.keep_with_next = bold
    return p


def mono(text, size=9):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = "Consolas"
    run.font.size = Pt(size)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.left_indent = Inches(0.25)
    return p


def tidy_table(t, widths):
    """Uniform 10pt text, fixed column widths, and the table kept whole.

    Two separate things stop a table breaking up: cantSplit keeps an individual
    row off two pages, and keep_with_next on every row but the last keeps the
    rows together. Word and Google Docs paginate slightly differently, so
    without both a result table can arrive with its last row stranded overleaf.
    """
    t.alignment = WD_TABLE_ALIGNMENT.LEFT
    t.autofit = False
    last = len(t.rows) - 1
    for i, row in enumerate(t.rows):
        tr_pr = row._tr.get_or_add_trPr()
        if tr_pr.find(qn("w:cantSplit")) is None:
            tr_pr.append(OxmlElement("w:cantSplit"))
        for cell, width in zip(row.cells, widths):
            cell.width = Inches(width)
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.keep_with_next = i < last
                for run in p.runs:
                    run.font.size = Pt(10)
    return t


def result_table(rows):
    t = doc.add_table(rows=1, cols=2)
    t.style = "Table Grid"
    hdr = t.rows[0].cells
    for cell, label in zip(hdr, ("Field", "Your Result")):
        cell.text = ""
        cell.paragraphs[0].add_run(label).bold = True
    for field, value in rows:
        cells = t.add_row().cells
        cells[0].text = field
        cells[1].text = value
    tidy_table(t, (1.8, 4.7))
    doc.add_paragraph()
    return t


MAX_SHOT_WIDTH = 6.3   # inches of text column
MAX_SHOT_HEIGHT = 3.0  # inches; keeps an image on the same page as its section


def shot(filename, caption):
    """Place an evidence image, sized to sit beside its own section.

    Scaled to fit both the text column and MAX_SHOT_HEIGHT. Without the height
    cap a tall capture does not fit under its analysis, gets pushed to the next
    page, and leaves most of a page blank behind it.
    """
    path = os.path.join(SHOTS, filename)
    with Image.open(path) as im:
        px_w, px_h = im.size
    scale = min(MAX_SHOT_WIDTH / px_w, MAX_SHOT_HEIGHT / px_h)
    doc.add_picture(path, width=Inches(px_w * scale), height=Inches(px_h * scale))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    c = para(caption, italic=True, size=9, align=WD_ALIGN_PARAGRAPH.CENTER)
    for run in c.runs:
        run.font.color.rgb = RGBColor(0x60, 0x60, 0x60)


def new_page_heading(text, level=1):
    """A heading that starts a new page.

    page_break_before on the heading itself, rather than a separate page-break
    paragraph: an explicit break after content that already filled a page
    produces an empty page, this never does.
    """
    h = doc.add_heading(text, level=level)
    h.paragraph_format.page_break_before = True
    return h


# ---------------------------------------------------------------------------
# Title
# ---------------------------------------------------------------------------
doc.add_heading("Project 5, Step 4 — Identity Attack Simulations", level=0)
para("Chike Okigbo · Hydroficient IoT Cyber Defense Externship · The Grand Marina Hotel",
     italic=True, size=10)
para("Tested 26 October 2026 against the mutual-TLS broker built in Step 2.",
     italic=True, size=10, space_after=14)

para(
    "Four identity attacks were run against the mTLS pipeline: a legitimate device, a device "
    "with no certificate, a device holding a certificate from a CA the broker has never seen, "
    "and a device holding an expired certificate signed by our own CA. One connected. Three "
    "were refused. The evidence for each is below.",
    space_after=14,
)

# ---------------------------------------------------------------------------
# Test environment
# ---------------------------------------------------------------------------
doc.add_heading("Test environment", level=1)
env = doc.add_table(rows=1, cols=2)
env.style = "Table Grid"
for cell, label in zip(env.rows[0].cells, ("Component", "Detail")):
    cell.text = ""
    cell.paragraphs[0].add_run(label).bold = True
for k, v in [
    ("Broker", "Mosquitto 2.1.2, mosquitto_mtls.conf, listener 8883 localhost"),
    ("mTLS settings", "require_certificate true · use_identity_as_username true · allow_anonymous false"),
    ("Certificate authority", "Hydroficient IoT CA (certs/ca.pem), issued in Project 4"),
    ("Legitimate device", "device-001.pem — CN=HYDROLOGIC-MainBuilding-001, valid to 21 Oct 2027"),
    ("Test harness", "identity_tester.py (provided), Python 3.14.6, paho-mqtt 2.1.0, cryptography 49.0.0"),
    ("Attack certificates", "Generated by the script at run time: a rogue CA plus client cert, and a cert signed by our CA that expired 26 Oct 2026"),
]:
    cells = env.add_row().cells
    cells[0].text = k
    cells[1].text = v
tidy_table(env, (1.8, 4.7))
doc.add_paragraph()

para(
    "One point matters for reading every table that follows. identity_tester.py reports a "
    "rejected connection as \"rc=-1\" and carries no error text, because the broker refuses the "
    "device during the TLS handshake — before any MQTT CONNACK exists to carry a reason code, "
    "and the paho callback that would supply one never fires. The error message the task asks "
    "for is therefore taken from the broker log, which is the side that did the rejecting. Each "
    "screenshot shows the client output and the matching broker lines from the same run.",
    space_after=14,
)

# ---------------------------------------------------------------------------
# Scenario A
# ---------------------------------------------------------------------------
doc.add_heading("Scenario A: Correct Client Certificate", level=1)
para("Goal: Verify that normal mTLS connections work.", italic=True)
result_table([
    ("Connection outcome", "[X] Succeeded   [ ] Failed"),
    ("Error message (if any)", "None"),
    ("Expected outcome", "Connection succeeds"),
    ("Test result", "[X] PASS   [ ] FAIL"),
])
para("Analysis: Did the connection succeed as expected?", bold=True)
para(
    "Yes. device-001 presented its certificate, the broker verified it against the Hydroficient "
    "IoT CA, and the session came up on TLSv1.3 with CONNACK (0, 0). The line worth keeping is the "
    "broker's: the client is logged as u'HYDROLOGIC-MainBuilding-001'. That username was never "
    "sent by the device — use_identity_as_username true makes the broker read the Common Name out "
    "of the verified certificate and adopt it. So the identity in the log is one the device proved "
    "cryptographically, not one it claimed. This is the control case: it proves the three refusals "
    "below are the certificate checks working, and not simply a broker that rejects everything."
)
shot("p5_s4_a_correct_cert.png", "Scenario A — valid device-001 certificate accepted; identity read from the certificate.")

# ---------------------------------------------------------------------------
# Scenario B
# ---------------------------------------------------------------------------
new_page_heading("Scenario B: No Client Certificate")
para("Goal: Verify that the broker rejects devices without certificates.", italic=True)
result_table([
    ("Connection outcome", "[ ] Succeeded   [X] Failed"),
    ("Error message (if any)",
     "Broker: error:0A0000C7:SSL routines::peer did not return a certificate\n"
     "Client: Connection failed with rc=-1 (no message — see note above)"),
    ("Expected outcome", "Connection rejected"),
    ("Test result", "[X] PASS   [ ] FAIL"),
])
para("Analysis: What specific error did you see?", bold=True)
para(
    "peer did not return a certificate. The sequence matters: the client trusted our CA, so it "
    "was willing to talk to the broker, and the TCP connection was established — the broker logged "
    "\"New connection from ::1\". What it could not do was answer the broker's CertificateRequest. "
    "Because require_certificate true is set, the broker asks every client for a certificate during "
    "the handshake and drops anyone who sends nothing back, which it records as \"disconnected: "
    "protocol error\"."
)
para(
    "This is the scenario from Step 1, now with the opposite outcome. In Step 1 the same rogue "
    "device reached the broker over one-way TLS and was accepted, because encryption alone asks "
    "nothing of the client. Network access was enough. Here network access buys the attacker a "
    "closed handshake and nothing else — no topic list, no telemetry, not even a CONNACK to tell "
    "them why."
)
shot("p5_s4_b_no_cert.png", "Scenario B — connection without a client certificate refused during the handshake.")

# ---------------------------------------------------------------------------
# Scenario C
# ---------------------------------------------------------------------------
new_page_heading("Scenario C: Certificate from Wrong CA")
para("Goal: Verify that only certificates signed by your CA are accepted.", italic=True)
result_table([
    ("Connection outcome", "[ ] Succeeded   [X] Failed"),
    ("Error message (if any)",
     "Broker: error:0A000086:SSL routines::certificate verify failed\n"
     "openssl verify: error 20 at 0 depth lookup: unable to get local issuer certificate\n"
     "Client: Connection failed with rc=-1 (no message — see note above)"),
    ("Expected outcome", "Connection rejected"),
    ("Test result", "[X] PASS   [ ] FAIL"),
])
para("Analysis: How does this differ from Scenario B?", bold=True)
para(
    "In Scenario B the attacker offered nothing. Here the attacker offers a complete, well-formed, "
    "properly signed X.509 certificate — CN=rogue-device, issued by \"Rogue CA\" — and the broker "
    "still refuses it. The difference is where the check fails. B fails for absence: there was no "
    "certificate to examine. C fails for provenance: the certificate exists and parses fine, but "
    "the broker walks the chain up to its issuer and finds a CA that is not in cafile. "
    "openssl states it plainly as error 20, unable to get local issuer certificate."
)
para(
    "That distinction is the real lesson of this scenario. Holding a certificate is not an identity. "
    "Anyone can generate a CA and sign themselves whatever name they like — the script does exactly "
    "that, in about a second. What makes device-001 trusted is not that it has a certificate but "
    "that ours signed it. Trust comes from the issuer, not the document."
)
shot("p5_s4_c_wrong_ca.png", "Scenario C — certificate signed by a CA the broker does not trust.")

# ---------------------------------------------------------------------------
# Scenario D
# ---------------------------------------------------------------------------
new_page_heading("Scenario D: Expired Certificate")
para("Goal: Verify that expired certificates are rejected.", italic=True)
result_table([
    ("Connection outcome", "[ ] Succeeded   [X] Failed"),
    ("Error message (if any)",
     "Broker: error:0A000086:SSL routines::certificate verify failed\n"
     "openssl verify: error 10 at 0 depth lookup: certificate has expired\n"
     "Client: Connection failed with rc=-1 (no message — see note above)"),
    ("Expected outcome", "Connection rejected"),
    ("Test result", "[X] PASS   [ ] FAIL"),
])

para("A difference from the testing guide", bold=True)
para(
    "Maya's guide predicts \"certificate has expired\" as the broker-side message here. Mosquitto "
    "does not print that. It logs error:0A000086 — certificate verify failed — the same string as "
    "Scenario C, because that is OpenSSL's generic outcome for a chain that fails verification; the "
    "specific reason stays inside the verify callback and is not written to the log at this level. "
    "So on the broker log alone, scenarios C and D are indistinguishable."
)
para(
    "That is worth catching rather than glossing over, because the two have different fixes: C is "
    "an intruder to investigate, D is very likely one of our own devices that needs a new "
    "certificate. To separate them I verified both certificates directly against the CA, where "
    "OpenSSL does give the reason — error 20 unable to get local issuer certificate for the rogue "
    "one, error 10 certificate has expired for this one. The expired certificate is issued by "
    "\"Hydroficient IoT CA\": our own signature, correctly rejected on its dates alone."
)
shot("p5_s4_f_openssl_verify.png",
     "The check that separates C from D: same broker message, different verification failure.")

para("Analysis: Why is certificate expiration important for IoT security?", bold=True)
para(
    "An expiry date is what makes a credential temporary, and temporary is the only thing that "
    "limits the damage from a credential you do not know is compromised. A water sensor sits in a "
    "plant room at The Grand Marina for years; nobody notices it, and its private key sits in flash "
    "on a device a contractor can unscrew from a wall. If the certificate never expires, whoever "
    "takes a copy of that key has permanent access to the broker, and the only way to end it is to "
    "notice the theft and act — which assumes we find out at all."
)
para(
    "With a dated certificate the same theft has a deadline attached that nobody has to remember. "
    "It also forces the thing that actually keeps a fleet healthy: a working renewal process. An "
    "estate that never renews has never tested whether it can, so the first forced rotation — after "
    "a key leak, or a CA change — is attempted under pressure on hardware nobody has touched in "
    "years. Expiry turns that into a routine the team runs on a schedule."
)
para(
    "The honest cost is that expiry is also the most likely cause of a self-inflicted outage: a "
    "certificate lapses unnoticed and a sensor drops off. That argues for monitoring renewal dates "
    "and alerting well ahead, not for longer lifetimes. Note too what this scenario does not cover — "
    "expiry only ends access on a fixed date. Revoking a stolen certificate before that date needs "
    "a CRL, which is not configured here."
)
shot("p5_s4_d_expired.png", "Scenario D — certificate signed by our own CA, refused because it expired.")

# ---------------------------------------------------------------------------
# Summary worksheet
# ---------------------------------------------------------------------------
new_page_heading("Summary Worksheet")

summary = doc.add_table(rows=1, cols=5)
summary.style = "Table Grid"
headers = ("Scenario", "What You Tried", "Expected", "Actual", "Pass/Fail")
for cell, label in zip(summary.rows[0].cells, headers):
    cell.text = ""
    cell.paragraphs[0].add_run(label).bold = True

for row in [
    ("A: Correct cert", "Connect with valid device-001 cert", "Success",
     "Connected; broker read identity HYDROLOGIC-MainBuilding-001 from the certificate", "PASS"),
    ("B: No cert", "Connect without client certificate", "Rejected",
     "Rejected — peer did not return a certificate", "PASS"),
    ("C: Wrong CA", "Connect with cert from different CA", "Rejected",
     "Rejected — certificate verify failed (issuer not trusted)", "PASS"),
    ("D: Expired", "Connect with expired certificate", "Rejected",
     "Rejected — certificate verify failed (certificate has expired)", "PASS"),
]:
    cells = summary.add_row().cells
    for cell, value in zip(cells, row):
        cell.text = value
tidy_table(summary, (1.0, 1.5, 0.8, 2.4, 0.8))
doc.add_paragraph()

para("Overall assessment: did all tests pass?", bold=True)
para(
    "Yes — 4 of 4. The legitimate device connected and the three unauthorised devices were refused, "
    "each during the TLS handshake and each for the right reason. The identity controls on the "
    "Grand Marina pipeline hold against the four scenarios tested."
)
shot("p5_s4_e_all_scenarios.png", "The combined run: python identity_tester.py --mode all.")

# ---------------------------------------------------------------------------
# Reflection
# ---------------------------------------------------------------------------
new_page_heading("Reflection")

para("Which scenario was most interesting to you? Why?", bold=True)
para(
    "Scenario D, and not for the reason I expected. The rejection itself was routine; what was "
    "interesting was that the broker gave the same message as Scenario C, so the log could not tell "
    "me whether I was looking at an intruder or at one of our own sensors with a stale certificate. "
    "Those call for completely different responses. I had to go to the certificates themselves to "
    "get the real reason. That was the part of this task that felt like actual incident work — the "
    "test result was never in doubt, but the evidence trail was not as informative as the guide "
    "suggested, and finding that out now is better than finding it out during an incident."
)

para("If you were an attacker, which of these scenarios would you try first?", bold=True)
para(
    "Scenario B — connect with no certificate at all. It is free, it takes one command, and it needs "
    "nothing but network access, so it is what an automated scanner sweeping the marina's network "
    "would do before anything targeted. It is also the one that pays off against the configuration "
    "we were running in Project 4, which accepted exactly that. An attacker tries the cheapest thing "
    "first and only bothers forging a certificate once the free attempt fails."
)
para(
    "The more realistic worry is that none of these four is what I would try after that. Forging a "
    "certificate is hard; stealing one is not. The sensors are physically reachable in plant rooms "
    "and their keys sit in device flash, so the practical attack is to take a legitimate device's "
    "key and connect as that device — which passes every test on this page, because to the broker it "
    "is that device. That is the gap these four scenarios do not close, and it is why certificate "
    "revocation and per-device anomaly monitoring matter."
)

doc.save(OUT)
print(f"Wrote {os.path.abspath(OUT)}")
