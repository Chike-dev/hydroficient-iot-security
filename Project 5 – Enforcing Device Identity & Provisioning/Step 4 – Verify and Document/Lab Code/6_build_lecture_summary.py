"""
6_build_lecture_summary.py - lecture notes for the reading tasks in Step 4

Same role as the "Step N Summary (Lecture)" documents in Steps 1 and 2, but
Step 4 is split into six tasks, so this one doc covers the reading tasks and is
extended as each is finished. Tasks 1, 3 and 5 are in; task 6 is a reflection
form rather than a reading, so its questions and my answers are recorded at the
end for the record.

Some of the source material is in page widgets - a two-slide carousel and a
six-item accordion - whose text is not in the page body, so it was read off the
rendered page rather than copied from it.
"""

import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.enum.table import WD_TABLE_ALIGNMENT

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "Step 4 Summary (Lecture) – Verify and Document.docx")

doc = Document()


def plain_styles(document):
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


def para(text="", bold=False, italic=False, size=11):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    p.paragraph_format.keep_with_next = bold
    return p


def bullet(text):
    p = doc.add_paragraph(text, style="List Bullet")
    p.paragraph_format.space_after = Pt(4)
    return p


def numbered(text):
    p = doc.add_paragraph(text, style="List Number")
    p.paragraph_format.space_after = Pt(4)
    return p


def table(headers, rows, widths):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.LEFT
    t.autofit = False
    for cell, label in zip(t.rows[0].cells, headers):
        cell.text = ""
        cell.paragraphs[0].add_run(label).bold = True
    for row in rows:
        cells = t.add_row().cells
        for cell, value in zip(cells, row):
            cell.text = value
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
    doc.add_paragraph()
    return t


doc.add_heading("Step 4 Summary (Lecture) — Verify and Document", level=0)
para("Chike Okigbo · Project 5, Hydroficient IoT Cyber Defense Externship · October 2026",
     italic=True, size=10)
para("Notes from the reading tasks in Step 4: tasks 1, 3 and 5. Task 6 is the project "
     "reflection form; its questions are recorded at the end.",
     italic=True, size=10)

# ===========================================================================
doc.add_heading("Task 1 — Testing Your Security Controls", level=1)

para("The idea", bold=True)
para(
    "Configuring a control and verifying it are different things. Maya's framing: you installed "
    "a lock and heard it click, but you never went outside, shut the door and tried the handle. "
    "Until you attack your own system you only know it works for people who are behaving."
)

para("The four questions the tests answer", bold=True)
table(
    ["Question", "What a correct result proves"],
    [
        ["Can a device with a valid certificate connect?", "mTLS works for legitimate devices"],
        ["Can a device with no certificate connect?", "Rogue devices are blocked"],
        ["Can a device with a certificate from a different CA connect?", "Only our devices are accepted"],
        ["Can a device with an expired certificate connect?", "Credential lifecycle is enforced"],
    ],
    (3.6, 2.9),
)
para(
    "The first must succeed and the other three must fail. If any of the three succeeds, there "
    "is a gap. The first one matters as a control: without it, a broker that rejects everything "
    "would look like a pass."
)

para("What the rejection messages mean", bold=True)
table(
    ["Error message", "What it means"],
    [
        ["peer did not return a certificate", "Broker asked for a client cert and got nothing"],
        ["certificate verify failed", "A certificate was presented but the broker does not trust it"],
        ["certificate has expired", "Certificate is past its validity period"],
    ],
    (3.0, 3.5),
)
para(
    "These are not bugs. A rejected connection producing a clear error is the control reporting "
    "that it did its job."
)

para("Two things the four scenarios deliberately leave out", bold=True)
bullet(
    "Certificate Revocation Lists. If a device is stolen its certificate is still valid and still "
    "trusted. A CRL lets you invalidate a specific certificate before it expires, and the broker "
    "checks every certificate against the list. Not set up in this project — the infrastructure "
    "costs more than the project needs — but it is the answer to \"the credential is fine, we "
    "just don't trust this one any more\"."
)
bullet(
    "Continuous monitoring. Hydroficient runs these identity tests nightly: valid certificates "
    "should still connect, invalid ones should still be refused. If someone removes "
    "require_certificate true from a broker config by accident, that is caught in hours rather "
    "than months."
)

# ===========================================================================
doc.add_heading("Task 3 — Device Provisioning in the Real World", level=1)

para("The idea", bold=True)
para(
    "The lab is three sensors, one broker, one CA. A real building has expansion plans, devices "
    "that reach end of life, and certificates that expire at 2 AM on a holiday weekend. Maya's "
    "line is the one to keep: the distance between a prototype and a production system is not "
    "code, it is process. The questions that matter are who generates the certificates, where "
    "the private keys live, what happens when a device is stolen from the pool house, and what "
    "happens when a technician with CA access leaves."
)

para("What provisioning is", bold=True)
para(
    "Onboarding a new device into the system: generating unique credentials, configuring the "
    "device to connect to the right endpoints, registering it with the platform, and verifying "
    "it works before it goes live. All of it has to happen before a new HYDROLOGIC device can "
    "start reporting water flow."
)

para("Manual provisioning", bold=True)
para("A technician generates the certificates, copies them to the device and configures it:")
numbered("Generate certificate on laptop using scripts (like generate_client_certs.py)")
numbered("Connect to device via USB or local network")
numbered("Copy certificate files to device")
numbered("Configure device with broker address, topic names, etc.")
numbered("Test the connection")
numbered("Document the provisioning")
para(
    "Fine for a deployment the size of The Grand Marina's three devices — simple, and you keep "
    "full control. It does not scale: the same process for 10,000 devices means human error "
    "(wrong certificate, typo in config) and no automatic audit trail."
)

para("Automated provisioning", bold=True)
para("The device provisions itself through a secure bootstrap process:")
numbered("Device ships from the factory with a temporary bootstrap certificate (limited privileges)")
numbered("Device connects to a provisioning service using that bootstrap cert")
numbered("Provisioning service validates the device's identity (e.g. serial number)")
numbered("Service generates a unique production certificate")
numbered("Device receives and installs the production certificate")
numbered("Device reconnects with full privileges")
numbered("All steps are logged automatically")
para(
    "This is what the large IoT platforms do. AWS IoT Core calls it just-in-time provisioning: "
    "you upload your CA certificate to AWS, and when a device connects with a certificate signed "
    "by that CA, AWS registers it and assigns permissions automatically. Azure IoT Hub has an "
    "equivalent Device Provisioning Service. Hydroficient uses AWS IoT Core in production, and "
    "the MQTT work in this course maps directly onto how its real devices connect."
)

para("The certificate lifecycle — six stages", bold=True)
para(
    "Maya's analogy: a certificate is an employee badge for a device. You filled in paperwork, "
    "HR verified you were really hired, they printed the badge, you got it on day one and started "
    "tapping in, it expires after a year, and if you left the company it would be deactivated "
    "the same day."
)
table(
    ["Stage", "What happens", "Typical tools"],
    [
        ["1. CSR Generation",
         "The device generates a key pair and a Certificate Signing Request — a file saying "
         "\"here is my name, my organization and my public key, please sign this\". "
         "generate_client_certs.py does this in our project. The private key is generated on the "
         "device itself wherever possible, so it never travels over a network.",
         "OpenSSL, CFSSL"],
        ["2. Validation",
         "Before signing, the CA checks the request is legitimate. At The Grand Marina that means "
         "verifying a HYDROLOGIC device's serial number matches Hydroficient's records. You do "
         "not hand credentials to a device you do not recognise.",
         "Certbot, Lego, acme.sh"],
        ["3. Issuance",
         "The CA signs the certificate, giving the device its cryptographic identity — proof that "
         "\"I am HYDROLOGIC-MainBuilding-001 and Hydroficient vouches for me\". In our project "
         "this is the .sign(ca_key, hashes.SHA256()) call in generate_client_certs.py.",
         "—"],
        ["4. Installation",
         "The signed certificate and private key are deployed to the device. The trickiest stage "
         "for IoT: anyone who intercepts the private key in transit can impersonate that device, "
         "which is why most production systems generate the key on the device so it never leaves.",
         "Ansible, Terraform"],
        ["5. Active Use",
         "The device uses its certificate to authenticate on every connection. This is the stage "
         "Project 5 has been working in — publisher_mtls.py and subscriber_mtls.py present their "
         "certificates during every mTLS handshake.",
         "Nginx, Apache, HAProxy, Envoy"],
        ["6. Monitoring & Renewal",
         "Someone has to track certificates approaching expiry and renew them before the device "
         "is locked out. Hydroficient uses 1-year certificates. The tricky part is renewing "
         "without interruption: generate the new certificate, verify it works, then revoke the "
         "old one.",
         "Certbot, acme.sh, Certwatch"],
    ],
    (1.1, 4.0, 1.4),
)
para(
    "Revocation is not one of the six stages but sits across them: it is the emergency brake, "
    "invalidating a certificate before its expiry date when a device is compromised or retired."
)

para("The Grand Marina's three devices", bold=True)
table(
    ["Device", "Location", "Certificate", "Valid until"],
    [
        ["HYDROLOGIC-MainBuilding-001", "Mechanical Room A", "device-001.pem", "Feb 2027"],
        ["HYDROLOGIC-PoolSpa-002", "Pool Pump House", "device-002.pem", "Feb 2027"],
        ["HYDROLOGIC-Kitchen-003", "Kitchen Mechanical", "device-003.pem", "Feb 2027"],
    ],
    (2.3, 1.7, 1.4, 1.1),
)

para("The three scenarios the policy has to cover", bold=True)
bullet(
    "Adding a new device. A renovation adds a new wing and a fourth device is needed. "
    "Hydroficient provisions device-004, generates its certificate signed by the same CA, "
    "deploys and tests it."
)
bullet(
    "Rotating a certificate. As device-001's certificate approaches the 1-year mark a new one "
    "(device-001-v2.pem) is generated, the device is updated, and the old certificate is revoked."
)
bullet(
    "Decommissioning a device. An old kitchen closes. HYDROLOGIC-Kitchen-003 comes out of "
    "service, its certificate is revoked immediately, the device goes back to Hydroficient, and "
    "the certificate is permanently blacklisted."
)

para("What comes next", bold=True)
para(
    "Task 4 is the step's second deliverable: write the provisioning policy for The Grand Marina "
    "— how devices are onboarded, when certificates are renewed, what happens when one is "
    "breached, and how a device is safely taken out of service."
)

# ===========================================================================
doc.add_heading("Task 5 — See What's Coming Next", level=1)

para("The scene — Day 33, Friday 6:00 PM", bold=True)
para(
    "The policy is submitted. Maya reads it on her phone and stops on one section: "
    "“This is thorough. The revocation section — that’s not something I taught you. "
    "You figured out that gap on your own.” My reply in the narrative is the point of the "
    "whole step: if a certificate can be faked, it can also be stolen, so there has to be a kill "
    "switch. Maya sends the package on to Marcus."
)
para(
    "Worth marking because it is the one piece of the deliverable that did not come from the "
    "course material. The CRL gap was found by running the four attack scenarios and noticing "
    "that none of them covers a stolen-but-valid certificate — see the Step 4 lab log, "
    "“What the four tests do not cover”. The narrative confirms that naming your own "
    "system’s limits in a policy is treated as the right call, not as an admission."
)

para("What Week 5 actually delivered", bold=True)
para(
    "The framing given: I went from “anyone can connect to this broker” to a system "
    "where every device proves its identity before a single reading gets through. Where The "
    "Grand Marina stands now, against where it started in Week 1 (no authentication, data in the "
    "clear, no way to know who was talking to whom):"
)
table(
    ["Layer", "State at the end of Project 5"],
    [
        ["Data in transit", "Encrypted end-to-end with TLS"],
        ["Device identity", "Verified with mutual authentication (mTLS)"],
        ["Message routing", "Structured with MQTT topics and broker-level access control"],
        ["Security controls", "Tested and proven with attack simulations"],
        ["Performance impact", "Measured and documented"],
        ["Operational policy", "Written, covering onboarding through decommissioning"],
    ],
    (1.9, 4.6),
)
para(
    "The closing claim is the one that matters for a portfolio: the system is not theoretical, "
    "it is running, and the documentation means someone else can maintain it after I leave."
)

para("Project 6 — replay attacks", bold=True)
para(
    "The gap Project 5 leaves open, stated plainly: mTLS verifies "
    "who sent a message. It does not verify when the message was created, or whether you have "
    "seen it before. An attacker captures a legitimate message and sends it again later — "
    "the encryption is intact, the certificate is valid, and the subscriber accepts stale data "
    "without question."
)
para("What Project 6 covers:")
bullet("What replay attacks are, and why mTLS alone cannot stop them")
bullet("Capturing and replaying messages against my own pipeline to prove the vulnerability")
bullet("Three defence mechanisms: timestamp validation, sequence counters and HMAC message signing")
bullet("Running controlled experiments that measure each defence’s effectiveness")
bullet("Writing a professional recommendation Marcus can hand to an insurance auditor")
para(
    "By the end of Project 6 the pipeline should verify not just who is talking, but that every "
    "message is fresh, unique and untampered."
)

para("A note from Maya", bold=True)
para(
    "Marcus is setting up a call with Diana’s team about the new wing rollout and wants me "
    "on it — Maya’s reasoning being that I built the security layer, measured the "
    "overhead and wrote the provisioning policy, so who else would explain it. That is the "
    "thread Project 5 has been pulling the whole way: the technical work only counts once "
    "someone non-technical can act on it."
)

# ===========================================================================
doc.add_heading("Task 6 — Project Recap (reflection form)", level=1)
para(
    "Not a reading. Six reflection questions, no right or wrong answers, submitted on the site. "
    "Recorded here so the answers survive outside Extern."
)
bullet("1. If your project had a highlight reel, what would be on it?")
bullet(
    "2. Which skill do you feel you levelled up the most during this project? How did you notice "
    "the growth?"
)
bullet("3. What was the hardest part and how did you push through it?")
bullet("4. If you could tweak one part of the project to make it even better, what would you change and why?")
bullet("5. What’s your project emoji? (💡 lightbulb moments / 😅 challenging but worth it / 🚀 launched my confidence / 🤯 brain workout / other)")
bullet("6. When do you want to jump into the next project? (right away / tomorrow / 2–3 days / next weekend)")

doc.save(OUT)
print(f"Wrote {os.path.abspath(OUT)}")
