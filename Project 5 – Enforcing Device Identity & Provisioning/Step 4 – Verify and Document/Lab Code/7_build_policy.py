"""
7_build_policy.py - the Task 4 deliverable: The Grand Marina provisioning policy

Local .docx mirror of the Google Doc submitted to Extern. Follows the structure
of the Extern template section for section, filled from this project's actual
configuration: the real certificate subjects, expiry dates and fingerprints,
the real broker settings, and the real scripts.
"""

import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.enum.table import WD_TABLE_ALIGNMENT

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(
    HERE, "..",
    "Project 5 Step 4 – Device Provisioning Policy – The Grand Marina – Chike Okigbo.docx",
)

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


doc.add_heading("Device Provisioning Policy", level=0)
para("The Grand Marina Hotel — Water Monitoring System", bold=True)

table(
    ["Field", "Value"],
    [
        ["Document Version", "1.0"],
        ["Created By", "Chike Okigbo, Security Externship Engineer, Hydroficient"],
        ["Date", "26 October 2026"],
        ["Approved By", "[Leave blank — for client signature]"],
    ],
    (1.8, 4.7),
)

# ---------------------------------------------------------------------------
doc.add_heading("1. Scope and Purpose", level=1)
para(
    "This policy governs the provisioning, management, and decommissioning of HYDROLOGIC devices "
    "connected to The Grand Marina Hotel's water monitoring system. It covers the full life of a "
    "device: adding a new one (onboarding), renewing its security credentials before they expire "
    "(rotation), responding when one is suspected of being compromised, and removing one from "
    "service (decommissioning)."
)
para(
    "The system uses mutual TLS. In plain terms: the hotel's message broker and each sensor both "
    "prove who they are before any data moves, using a digital credential called a certificate. A "
    "sensor with no certificate, a certificate from someone else, or an expired certificate is "
    "refused — this was tested and verified on 26 October 2026, and the evidence is in the "
    "Identity Attack Simulations report that accompanies this policy. A certificate is the "
    "device's ID badge; this document is the process for issuing, renewing and cancelling those "
    "badges."
)

doc.add_heading("Naming Convention", level=2)
para(
    "All devices follow the pattern HYDROLOGIC-[LOCATION]-[NUMBER], where HYDROLOGIC is the "
    "Hydroficient sensor product line, LOCATION is the area of the hotel served (MainBuilding, "
    "PoolSpa, Kitchen, and so on, with no spaces), and NUMBER is a sequential three-digit number "
    "across the site. The device ID is written into the certificate as its identity label (the "
    "Common Name field), and the broker reads it from there — so the name in the hotel's records "
    "and the name the system trusts are always the same string."
)

doc.add_heading("Devices Covered", level=2)
table(
    ["Device ID", "Location", "Certificate", "Expires", "Status"],
    [
        ["HYDROLOGIC-MainBuilding-001", "Mechanical Room A", "device-001.pem", "21 Oct 2027", "Active"],
        ["HYDROLOGIC-PoolSpa-002", "Pool Pump House", "device-002.pem", "21 Oct 2027", "Active"],
        ["HYDROLOGIC-Kitchen-003", "Kitchen Mechanical", "device-003.pem", "21 Oct 2027", "Active"],
        ["[Future devices as deployed]", "Per naming convention", "—", "—", "—"],
    ],
    (2.1, 1.5, 1.2, 0.9, 0.8),
)
para("Total active devices: 3", bold=True)
para(
    "Issuing authority: all three certificates are signed by the Hydroficient IoT CA (4096-bit "
    "RSA, SHA-256), which is itself valid until 18 October 2036. Nothing signed by any other "
    "authority is accepted. The broker enforces this with three settings in mosquitto_mtls.conf: "
    "require_certificate true (every device must present one), use_identity_as_username true (the "
    "broker takes the device's name from the verified certificate rather than believing what the "
    "device claims), and allow_anonymous false (no unidentified connections at all)."
)

# ---------------------------------------------------------------------------
doc.add_heading("2. New Device Onboarding Process", level=1)

para("Step 1: Device Registration", bold=True)
para(
    "Before anything is generated, register the new unit's serial number in two places: (a) the "
    "Hydroficient Device Registry, which maps device IDs to certificates, fingerprints and "
    "locations; and (b) The Grand Marina's engineering asset list, so the hotel's own maintenance "
    "records show what is installed in each plant room. Assign the next device ID following the "
    "HYDROLOGIC-[LOCATION]-[NUMBER] convention and confirm that ID does not already exist in "
    "either system. A device ID is never reused, even for a replacement unit in the same location."
)

para("Step 2: Certificate Generation", bold=True)
para(
    "Generate the device's credential with generate_client_certs.py, which creates a 2048-bit RSA "
    "key pair and a certificate signed by the Hydroficient IoT CA using SHA-256, valid for 365 "
    "days, with the device ID as the Common Name. Each device gets its own unique certificate; "
    "certificates are never copied between devices."
)
para(
    "Generation requires the CA's private signing key (certs/ca-key.pem). That key is the single "
    "most sensitive item in this system — anyone holding it can mint a certificate the broker will "
    "trust, which would defeat every control described in this policy. It is held by Hydroficient "
    "Security Engineering only, is never copied to a laptop, a technician's device or hotel "
    "premises, and all signing is performed on the Hydroficient side. The Grand Marina's staff and "
    "contractors never have access to it. When a member of the security engineering team leaves, "
    "their access is revoked the same day, as with any other privileged credential."
)

para("Step 3: Certificate Installation", bold=True)
para(
    "The certificate and its private key are installed on the sensor over a direct local "
    "connection at the Hydroficient bench or on site — never emailed, never sent over the hotel's "
    "network, and never stored in shared drives or chat. Where the sensor hardware supports it, "
    "the key is generated on the device itself so it never travels at all; that is the preferred "
    "method and should become the default as hardware is refreshed."
)
para(
    "Verification before the device leaves the bench: compare the certificate's SHA-256 "
    "fingerprint as read back from the device against the fingerprint recorded in the Device "
    "Registry for that device ID. The two must match exactly. If they do not, stop — revoke the "
    "certificate and restart from Step 2, since a mismatch means either the wrong certificate was "
    "installed or it was altered in transit. The fingerprints of the three certificates currently "
    "in service are recorded in the Device Registry; the first is DC:DD:7C:C2:9A:A7:EE:EE:… for "
    "HYDROLOGIC-MainBuilding-001."
)

para("Step 4: Connection Verification", bold=True)
para("Connect the device and confirm all four of the following before it is considered live:")
bullet(
    "It connects to the broker on port 8883 (the encrypted, mutually authenticated port). Plain "
    "unencrypted MQTT on port 1883 must not be reachable and must not be used."
)
bullet(
    "The broker log shows the device arriving under its own identity — for example "
    "u'HYDROLOGIC-MainBuilding-001'. That name is read out of the verified certificate, so seeing "
    "it is proof the credential was accepted and not merely claimed."
)
bullet(
    "Readings arrive on the device's assigned topic under grandmarina/ and appear on the dashboard "
    "subscriber within 60 seconds."
)
bullet(
    "Run identity_tester.py against the broker and confirm the unchanged result: the valid "
    "certificate connects, and no-certificate, wrong-CA and expired-certificate connections are "
    "all refused. This confirms adding the device has not loosened the broker's configuration."
)
para("If any check fails, disconnect the device and resolve the fault before it is left in service.")

para("Step 5: Documentation", bold=True)
para(
    "Record in the Hydroficient Device Registry: device ID, physical location, certificate "
    "filename, certificate SHA-256 fingerprint, issue date, expiry date, and the name of the "
    "engineer who provisioned it. Update The Grand Marina's engineering asset list to match. "
    "Notify the hotel's Chief Engineer that a new sensor is live and where it is installed, and "
    "notify Hydroficient Security Engineering so the new expiry date enters the rotation schedule "
    "in Section 3."
)

para(
    "Estimated time for full onboarding: 60 minutes per device (registration and generation ~15 "
    "minutes, installation and fingerprint verification ~20 minutes, connection and identity "
    "verification ~15 minutes, documentation and notification ~10 minutes).",
    bold=True,
)

# ---------------------------------------------------------------------------
doc.add_heading("3. Certificate Rotation Schedule", level=1)
para(
    "Current certificate validity period: 1 year (365 days). The three devices in service expire "
    "on 21 October 2027.",
    bold=True,
)

para("Rotation Schedule:", bold=True)
bullet("Manual rotation triggered 30 days before expiration.")
bullet(
    "Automated reminders at 60, 30 and 7 days before expiry to Hydroficient Security Engineering "
    "and The Grand Marina's Chief Engineer."
)
bullet(
    "Rotation is also triggered outside the schedule by any of: a suspected compromise (Section "
    "4), a device being repaired or replaced by a third party, or a change to the issuing CA."
)

para("Rotation Procedure:", bold=True)
numbered(
    "Generate a new certificate for the same device ID using generate_client_certs.py, named with "
    "a version suffix — for example device-001-v2.pem. The device ID and Common Name stay the "
    "same; only the credential changes."
)
numbered(
    "Schedule a short maintenance window with the hotel's Chief Engineer, outside peak hours. "
    "Water monitoring is not life-safety, so an overnight window is sufficient; give 24 hours' "
    "notice so nobody reads the gap in data as a fault."
)
numbered(
    "Install the new certificate on the device, and verify its fingerprint against the Device "
    "Registry exactly as in Section 2, Step 3."
)
numbered(
    "Confirm the device reconnects on port 8883 within 60 seconds and that readings resume on the "
    "dashboard under the correct identity."
)
numbered(
    "Only then revoke the old certificate and add it to the revocation list. The order matters: "
    "revoking first would take the sensor offline with no tested replacement in place."
)
numbered(
    "Update the Device Registry with the new filename, fingerprint and expiry date, and update the "
    "table in Section 1 of this policy."
)

para(
    "Who is responsible: Hydroficient Security Engineering owns the rotation calendar and performs "
    "the work. The Grand Marina's Chief Engineer is responsible for granting plant-room access and "
    "approving the maintenance window. If Hydroficient has not initiated rotation by 14 days "
    "before expiry, the Chief Engineer escalates to the Hydroficient account manager.",
    bold=True,
)
para(
    "Important: a device must never be left running on an expired certificate. An expired "
    "certificate is refused by the broker — verified in testing — so the sensor simply stops "
    "reporting, and the hotel loses visibility of that water system until a valid certificate is "
    "installed. If rotation cannot be completed before expiry, the device is taken offline "
    "deliberately and the affected system is checked manually until it is back."
)
para(
    "CA renewal: the Hydroficient IoT CA expires on 18 October 2036. Planning for its replacement "
    "must begin no later than October 2035, because every device certificate in the field has to "
    "be reissued under the new authority before the old one lapses."
)

# ---------------------------------------------------------------------------
doc.add_heading("4. Compromised Device Procedure", level=1)
para(
    "This procedure applies when a device is suspected of being compromised — for example, the "
    "pool pump house is found unsecured and HYDROLOGIC-PoolSpa-002 shows signs of tampering, the "
    "device reports implausible readings, or the broker log shows it connecting at unexpected "
    "times or from an unexpected address."
)

para("IMMEDIATE ACTIONS (within 15 minutes):", bold=True)
numbered(
    "Revoke the device's certificate and add it to the revocation list, so the broker refuses it "
    "from that point on. This is the step that actually ends the attacker's access: it works even "
    "if they still physically hold the device, and even though the certificate has not reached its "
    "expiry date."
)
numbered(
    "Disconnect the device from the network — unplug it or disable its radio. Do not simply power "
    "it off and walk away; a compromised device can reconnect when it is powered back on."
)
numbered(
    "Notify The Grand Marina's Chief Engineer and Hydroficient Security Engineering. Tell the "
    "Chief Engineer plainly which water system is now unmonitored, so manual checks can be "
    "arranged for that area until the sensor is restored."
)

para("INVESTIGATION (within 24 hours):", bold=True)
numbered(
    "Review the broker logs for that device: when it connected, from what address, how often, and "
    "whether anything connected using its identity while the device itself was known to be offline "
    "or disconnected. Because the broker records the identity from the verified certificate, those "
    "log lines are reliable evidence of what used that credential."
)
numbered(
    "Assess the exposure. Establish what the attacker could have seen or sent: the device's own "
    "water-flow readings, and whether they could have published false readings that the hotel "
    "acted on. Record whether any other device's credentials could also have been exposed — if the "
    "compromise reached a laptop or a store that held more than one key, every certificate "
    "involved is treated as compromised, not just this one."
)

para("RECOVERY:", bold=True)
numbered("Factory reset the device to clear any altered firmware, stored keys or configuration.")
numbered(
    "Issue a completely new certificate with a new key pair. The old keys are never reused — they "
    "must be assumed to be in the attacker's hands."
)
numbered(
    "Re-provision the device through the standard process in Section 2, Steps 2–5, including "
    "fingerprint verification and the full connection check."
)
numbered(
    "Monitor the device for 48 hours after it returns to service and investigate any unusual "
    "connection pattern immediately."
)
numbered("Review this policy within 30 days of the incident, as required by Section 6.")

para("Emergency contacts:", bold=True)
bullet("Hydroficient Security Operations (24/7): +1-800-555-0100 · security-ops@hydroficient.example")
bullet("Maya Chen, Senior Security Engineer, Hydroficient (escalation)")
bullet("The Grand Marina Hotel, Chief Engineer (on-site response and manual checks)")

# ---------------------------------------------------------------------------
doc.add_heading("5. Decommissioning Process", level=1)
para(
    "Applies when a device is permanently removed from service — a building is closed, an area is "
    "rebuilt, or a unit reaches end of life."
)

para("Step 1: Revoke Certificate", bold=True)
para(
    "Revoke the certificate and add it to the revocation list immediately, on the day the device "
    "comes out of service — not when the hardware is eventually collected. A retired device's "
    "certificate is still a valid credential until it is revoked, and a unit sitting in a "
    "contractor's van is exactly the sort of thing that goes missing. The certificate is "
    "permanently blacklisted and is never reissued, even if the same device ID were ever reused."
)

para("Step 2: Remove from Monitoring", bold=True)
para(
    "Remove the device from the dashboard subscriber and from any alerting rules, so staff are not "
    "chasing a \"sensor offline\" warning for a sensor that was deliberately retired. Confirm the "
    "dashboard no longer expects data from it, and that no alert fires overnight after removal."
)

para("Step 3: Physical Removal", bold=True)
para(
    "Factory reset the device to wipe its stored certificate, private key and configuration before "
    "it leaves the hotel. If it is returning to Hydroficient for refurbishment, log the return in "
    "both the Device Registry and the hotel's asset list. If it has reached end of life, it is "
    "destroyed and a certificate of destruction is retained."
)

para("Step 4: Documentation", bold=True)
para(
    "Mark the device as Decommissioned in the Hydroficient Device Registry with the date, the "
    "reason, and the engineer's name; update the hotel's engineering asset list to match; update "
    "the Devices Covered table in Section 1; and retain the device's broker logs for 90 days in "
    "case a question arises after removal."
)

# ---------------------------------------------------------------------------
doc.add_heading("6. Policy Review", level=1)
para("This policy will be reviewed:")
bullet(
    "Annually — and in any case before the device certificates expire on 21 October 2027, so the "
    "review and the rotation are planned together."
)
bullet("After any security incident involving a HYDROLOGIC device at the property, within 30 days.")
bullet(
    "When new devices are added — including the planned new wing, before the fourth device is "
    "provisioned."
)
bullet(
    "Other: when a device is decommissioned; when responsibility for the system changes on either "
    "side; and when revocation list checking or automated provisioning is introduced, both of "
    "which would change Sections 2 and 4."
)
para("Next review date: 26 October 2027 — or sooner if any trigger above occurs.", bold=True)

doc.add_heading("Known gaps, carried into the next review", level=2)
para("Two limits are stated here deliberately rather than left for someone to discover:")
bullet(
    "Revocation is a manual process. This policy refers to a revocation list throughout, but the "
    "broker is not yet configured to check a Certificate Revocation List. Until it is, \"revoke\" "
    "means removing the device's trust by hand and keeping it off the network. Configuring CRL "
    "checking is the single highest-value improvement to this system and should be scheduled "
    "before the device count grows."
)
bullet(
    "A stolen but valid certificate still works. Every control here rests on the certificate "
    "proving the device's identity, so a copied key connects successfully as that device. Physical "
    "security of the plant rooms, generating keys on the device, and nightly automated identity "
    "testing are what reduce this risk; none of them is a substitute for CRL checking."
)

# ---------------------------------------------------------------------------
doc.add_heading("Signatures", level=1)
table(
    ["Role", "Signature", "Date"],
    [
        ["Prepared by: Chike Okigbo, Security Externship Engineer, Hydroficient", "Chike Okigbo", "26 Oct 2026"],
        ["Reviewed by: Maya Chen, Senior Security Engineer, Hydroficient", "", ""],
        ["Approved by: Marcus Webb, General Manager, The Grand Marina Hotel", "", ""],
    ],
    (3.9, 1.5, 1.1),
)

doc.save(OUT)
print(f"Wrote {os.path.abspath(OUT)}")
