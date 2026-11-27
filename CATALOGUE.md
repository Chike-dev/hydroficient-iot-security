# EXTERN Files — Catalogue

**Externship:** Hydroficient IoT Cyber Defense (app.extern.com, program 659)
**Last updated:** November 7, 2026
**Drive mirror:** My Drive → *Hydroficient IoT Cyber Defense Externship*

This folder mirrors the Drive externship folder. Each project folder here matches a
project folder there, with the same files pulled down as `.docx` / `.ipynb` / `.py`.

---

## Project 1 – IoT Systems & Threat Modeling

| File | What it is |
|---|---|
| `Chibuike_O_Identification of IoT Devices in Wild.docx` | Week 1 task — spotting real IoT devices in the wild and identifying their components |
| `Chike Okigbo - Asset CIA Analysis.docx` | CIA (confidentiality / integrity / availability) analysis of Grand Marina's assets |
| `Chike Okigbo. - Asset CIA & Attack Analysis.docx` | Earlier/companion version of the CIA work, with attack analysis |
| `Grand Marina — Asset CIA & Attack Analysis.docx` | Final Grand Marina asset + attack write-up |
| `Chike_Okigbo_Threat Model.docx` | Threat model deliverable for the hotel's water monitoring system |
| `MedVault Patient Monitoring System - Threat Model.docx` | Worked example (MedVault) used as the pattern for the threat model |
| `Task_ Identify IoT Components in the Wild - Sample.docx` | Extern's sample answer for the Week 1 task |

## Project 2 – Python for IoT Security

| File | What it is |
|---|---|
| `Chike Okigbo - Sensor Generator Starter Notebook.ipynb` | **The sensor build.** Colab notebook that generates simulated water-sensor readings — the origin of the telemetry used in Projects 3 and 4 |
| `sensor_data.json` | Output from that notebook: the generated sensor readings |
| `Colab Notebooks/` | The Python course notebooks (see below) |

### Colab Notebooks/ — Python learning track

| File | What it covers |
|---|---|
| `Chike-Okigbo_Intro to Python Assignment.ipynb` | Variables, types, basic syntax |
| `chike-okigbo_Control Flow in Python.ipynb` | if/else, loops |
| `Chike-okigbo_Defining Functions in Python.ipynb` | Functions, parameters, return values |
| `Chike Okigbo_Copy of Data Structures in Python.ipynb` | Lists, dicts, sets, tuples |
| `chike-okigbo_JSON file work.ipynb` | Reading/writing JSON — directly feeds the MQTT payload work |
| `chike-okigbo_Introduction to Pandas Beginners Guide.ipynb` | DataFrames, basic analysis |
| `Chike-Okigbo_Loan Data Cleaning.ipynb` | Applied pandas: cleaning a messy dataset |
| `Untitled0.ipynb` | Scratch notebook (1.6 KB, mostly empty) |

## Project 3 – Insecure MQTT Pipeline

| File | What it is |
|---|---|
| `Chike_O - Grand Marina MQTT Topic Structure.docx` | Topic hierarchy design for the hotel's sensors (`grandmarina/...`) |
| `sensor_publisher.py` | Publisher that sends sensor readings to the broker over plain MQTT (port 1883) |
| `dashboard_subscriber.py` | Subscriber that receives and displays those readings |
| `hello_test.py` | Scratch script from the Week 3 Python setup check |
| `Insecure_Pipeline_Deliverable.docx` | The Project 3 deliverable — the working unencrypted pipeline |
| `Grand_Marina_Vulnerability_Assessment.docx` | Assessment of what that insecure pipeline exposes |
| `*(original upload).docx` | The `.docx` originally uploaded to Drive, kept alongside the Google Docs export of the same document |

## Project 4 – Securing the Pipeline (TLS)

| File | What it is |
|---|---|
| `Project 4 – Encryption Scavenger Hunt.docx` | Step 1 task — finding TLS/encryption in everyday systems |
| `Project 4 Lab Log – Secure Your Pipeline (TLS) – 2026-10-20.docx` | Step 2 lab log: generating certificates, configuring Mosquitto for TLS, updating the clients — including the `bind_address` config bug and its fix |
| `Project 4 - Security Experiment Worksheet - Chike Okigbo.docx` | **Submitted deliverable.** All four experiments with observations, measurements, conclusions and 8 screenshots |
| `Project 4 Lab Log – Step 3_ The Experiment Lab – 2026-10-20.docx` | Step 3 lab log: why each experiment behaves the way it does, including why the provided latency script measures its own `sleep()` |
| `Project 4 – Security Assessment Report – Grand Marina Hotel – Chike Okigbo.docx` | **Step 4 deliverable.** Business-language security assessment for the hotel GM — risks before/after, performance impact, the four tests as his own questions, recommendation and next steps, with industry context and screenshots |
| `Project 4 Lab Log – Step 4_ Analysis and Report – 2026-10-20.docx` | Step 4 lab log: the translation method, which numbers were used and why, source verification (including a correction to the course's Contec example) |
| `Lab Code/` | The working scripts, configs, certificates and experiment screenshots (see below) |

---

## Project 5 – Enforcing Device Identity & Provisioning

Unlike the earlier projects, this one is split into a folder per step, because each step has
its own lab code, evidence and lab log.

### Step 1 – The Identity Problem

| File | What it is |
|---|---|
| `Project 5 Step 1 – Identify the Gap – Chike Okigbo.docx` | **Deliverable.** What TLS alone does not solve: the broker encrypts traffic from anyone, including a device we never issued |
| `Step 1 Summary (Lecture) – The Identity Problem.docx` | Lecture summary for the step |
| `rogue_device.py` | The rogue device — connects over one-way TLS carrying no certificate of its own |
| `rogue_device_output.log`, `broker_log_during_rogue_test.log` | Client- and broker-side proof that the rogue device was accepted |

### Step 2 – Implementing mTLS

| File | What it is |
|---|---|
| `Project 5 Step 2 – mTLS Implementation Evidence – Chike Okigbo.docx` | **Deliverable.** Certificates issued per device, broker reconfigured, clients updated, rogue device now rejected |
| `Step 2 Summary (Lecture) – Implementing mTLS.docx` | Lecture summary for the step |
| `Lab Code/` | `generate_client_certs.py`, `publisher_mtls.py`, `subscriber_mtls.py`, `test_no_cert.py`, `mosquitto_mtls.conf` (+ `.bak`), numbered `.ps1` runners, and `certs/` (CA, server, device-001/002/003) |
| `Screenshots/` | `p5_s2_1..7_*.png` — certificates, broker, publisher, subscriber, the rejection, broker-side rejections, and the verified device identity; plus `rogue_device_vs_mtls.log` |

### Step 3 – Measuring the Cost

The benchmark step: what mTLS costs compared with the Project 4 one-way TLS posture.
Answer: **~+3 ms per connection, nothing measurable per message.**

| File | What it is |
|---|---|
| `Project 5 Step 3 – Benchmark and Report to Marcus – Chike Okigbo.docx` | **Submitted deliverable.** Both experiments with results tables, each run in both orders, the analysis, and the recommendation to Marcus Webb. Submitted 22 Oct 2026 |
| `Project 5 Lab Log – Step 3_ Measuring the Cost – 2026-10-21.docx` | Step 3 lab log — including why the first run claimed mTLS was *faster*, and the two measurement faults behind it |
| `Lab Code/mtls_benchmark.py` | The benchmark, extended with `--warmup` (discards cold-start trials on each side) and `--order` (runs the pair both ways), medians in the output, and one shared result formatter |
| `Lab Code/mtls_benchmark.py.bak` | The original provided script, before those fixes |
| `Lab Code/mosquitto_tls.conf`, `mosquitto_mtls_benchmark.conf` | The two brokers: one-way TLS on 8883, mutual TLS on 8884, run side by side |
| `Lab Code/1_`–`4_*.ps1` | Runners. **Both brokers log to file, not to a console** — a console-attached broker blocks on every log line, which added ~20 ms per connection and is what made the first results wrong |
| `Lab Code/certs/` | The same certificate set as Step 2 |
| `Screenshots/connection_benchmark_tls_first.log` / `_mtls_first.log` | The two corrected connection runs (+2.7 ms / +3.1 ms) |
| `Screenshots/latency_benchmark_tls_first.log` / `_mtls_first.log` | The two corrected latency runs (−0.1 ms / +0.0 ms — i.e. no measurable difference) |
| `Screenshots/connection_benchmark.log`, `latency_benchmark.log` | The original biased runs, kept on purpose as the record of the mistake |
| `Screenshots/broker_oneway_tls_8883.log`, `broker_mtls_8884.log` | Broker-side logs. The 8884 log shows every client arriving as `u'HYDROLOGIC-MainBuilding-001'` — the identity read from its certificate; the 8883 log shows the same clients with no identity at all. Regenerated 22 Oct 2026 after a broker restart truncated the originals, so the client ids differ from the lines quoted in the deliverable; the behaviour shown is identical |

### Step 4 – Verify and Document

The verification step: attack the mTLS pipeline and prove the identity controls hold.
Answer: **4 of 4 scenarios passed** — the valid device connected, and the three unauthorised
ones were refused during the TLS handshake.

Tasks 1–5 of the step's 6 are complete. Both deliverables are submitted: the Identity Attack
Simulations on 26 Oct 2026 and the Device Provisioning Policy on 27 Oct 2026, each as a Drive
link shared "anyone with the link can view". Task 6 (Project Recap — a six-question reflection
form) is outstanding.

| File | What it is |
|---|---|
| `Project 5 Step 4 – Identity Attack Simulations – Chike Okigbo.docx` | **Submitted deliverable (26 Oct 2026).** All four scenarios with filled result tables, error messages, analysis, the summary worksheet and both reflection answers, with six evidence images. Submitted as the `.docx` in Drive rather than a Google Doc, because a Google Doc could not carry the images |
| `Project 5 Step 4 – Device Provisioning Policy – The Grand Marina – Chike Okigbo.docx` | **Submitted deliverable (27 Oct 2026).** The full provisioning policy: scope and naming convention, five-step onboarding, rotation schedule and procedure, compromised-device response, decommissioning, review triggers, signatures — plus a closing section naming the policy's own two gaps. Every technical fact is read from this project's real certificates and configs, not invented. Also exists as a Google Doc in the Drive Step 4 folder |
| `Project 5 Lab Log – Step 4_ Verify and Document – 2026-10-26.docx` | Step 4 lab log — the three findings below, why the evidence comes from the broker log, what the four tests do not cover, and how the policy was sourced |
| `Step 4 Summary (Lecture) – Verify and Document.docx` | Lecture notes for the step's reading tasks, written for revision. Task 1 (the four test questions, what each error message means, CRLs and nightly identity testing), Task 3 (manual vs automated provisioning, the six certificate-lifecycle stages with tools and how each applies to The Grand Marina, the three devices, the three policy scenarios) and Task 5 (the Week 5 position summary and the Project 6 outline — replay attacks, and why mTLS proves who sent a message but nothing about when). Task 6's reflection questions are recorded at the end. **Much of the Task 3 material lives in a slide carousel and an accordion on the Extern page and is not in the page text** — it was read off the rendered page, so this doc is the only copy outside the site |
| `Lab Code/identity_tester.py` | The provided test script, downloaded from the link in the task. Read before running: talks only to `localhost:8883`, writes only into `certs/` |
| `Lab Code/1_broker_mtls.ps1`, `2_run_identity_tests.ps1` | Runners. The broker logs to a file, not a console — same reason as Step 3, and because here the broker log *is* the evidence |
| `Lab Code/3_render_evidence.py` | Renders the captured `.log` files to terminal-style PNGs. Every character in the images comes from the logs; nothing is retyped |
| `Lab Code/4_build_deliverable.py`, `5_build_lab_log.py` | Build the two `.docx` files above |
| `Lab Code/certs/` | Step 2's certificate set **copied, not shared** — `identity_tester.py` writes `wrong-ca.pem`, `wrong-device.pem` and `expired-device.pem` into `certs/`, and Step 2's evidence rests on its own copy staying untouched |
| `Screenshots/scenario_a..d_*.log`, `all_scenarios.log` | The client-side runs, captured as they ran |
| `Screenshots/broker_mtls_8883.log` | Broker side — where the real error messages are. Scenario A arrives as `u'HYDROLOGIC-MainBuilding-001'`, the identity read from its certificate |
| `Screenshots/openssl_verify_comparison.log` | The check that separates scenario C from scenario D |
| `Screenshots/p5_s4_a..f_*.png` | The six evidence images used in the deliverable |

Two things worth remembering from this step:

- **`identity_tester.py` cannot report the error the task asks you to record.** It prints
  `Connection failed with rc=-1` for scenarios B, C and D. The broker rejects the device during
  the TLS handshake, so there is no CONNACK to carry a reason code and paho's `on_connect` never
  fires. The error messages were taken from the broker log instead.
- **Scenarios C and D are indistinguishable in the broker log.** Maya's guide predicts
  `certificate has expired` for D; Mosquitto logs the same generic
  `error:0A000086 … certificate verify failed` it logs for C. An intruder and one of our own
  sensors with a stale certificate look identical. `openssl verify` against the CA gives the real
  reason — error 20 *unable to get local issuer certificate* vs error 10 *certificate has expired*.
- **Word and Google Docs paginate the same `.docx` differently.** Checked in Word it was 8 pages
  with every table whole; opened in Google's viewer it was 9, with a result table split across a
  page boundary. Fixing it needs both `cantSplit` per row *and* keep-with-next on all rows but the
  last. Capping image heights so a capture fits under its own analysis took the document from 13
  pages to 8. Checking a generated `.docx` only in the app that will not be used to read it is not
  checking it.

---

## Project 6 – Defeating Replay Attacks

Week 6 (released 28 Oct 2026). mTLS checks IDs at the door, but the subscriber never asks
whether a *message* is new. This project proves the replay gap, then (Steps 2–3) closes it
with timestamp freshness, a sequence counter and an HMAC signature. Like Project 5, it is a
folder per step.

### Step 1 – Understanding Replay Attacks

Submitted 7 Nov 2026 (all 4 substeps complete). The lab captured 5 real messages off the
Project 5 mTLS pipeline and replayed them ~56 s later; **the subscriber accepted every one as
a normal reading, no warning** — the vulnerability, proven on our own pipeline.

| File | What it is |
|---|---|
| `Project 6 Lab Log – Step 1_ Understanding Replay Attacks – 2026-11-07.docx` | **The lab log.** Objective, environment, the three parts with real output, why `on_message` has the gap, the five recorded answers, and notes (insider threat, the stdout-buffering gotcha, the other attacker modes). Carries the three evidence images; also a Google Doc (text + tables, no images) in Drive |
| `Lab Code/replay_attacker.py` | The provided attack tool (Extern-owned, downloaded from the task link). Read before running — talks only to `localhost:8883` with device-001's cert, reads/writes `captured_messages.json`. Modes: capture, replay, replay-delayed, replay-modified |
| `Lab Code/publisher_mtls.py`, `subscriber_mtls.py`, `mosquitto_mtls.conf` | Copied from Project 5 Step 2 — the pipeline under test |
| `Lab Code/certs/` | Project 5's cert set, **copied not shared** |
| `Lab Code/captured_messages.json` | The 5 messages the attacker recorded (flow 51.57/50.81/53.14/53.45/45.96 LPM) |
| `Lab Code/render_evidence.py`, `build_lab_log.py` | Render the captured `.log` files to terminal PNGs and build the lab-log `.docx` |
| `Screenshots/p6_s1_a_capture.png` / `_b_replay.png` / `_c_subscriber_accepts.png` | The three evidence images. `b` shows `captured_at` vs `replayed_at` (~56 s gap); `c` shows the subscriber accepting all five |
| `Screenshots/*.log` | Raw captured terminal output: broker, subscriber, both publisher runs, capture, replay |

Things worth remembering from this step:

- **The attacker is an insider**, not an outsider breaking TLS. It uses a real device cert, so
  mTLS passes it; the problem is purely that the subscriber never checks message freshness.
- **Redirected Python stdout is block-buffered.** The subscriber's prints were lost when it was
  killed until the run used `PYTHONUNBUFFERED=1`. Capture/replay flushed fine because they exit
  normally.
- **Drive mirror:** created `Project 6 – Defeating Replay Attacks` → `Step 1 – Understanding
  Replay Attacks`; the lab log lives there as a Google Doc (images can't be embedded via the
  connector, so the image-bearing copy is the local `.docx`).

## Lab code (Project 4)

The working code and certificates now live inside Project 4. Every path in the scripts
and configs is relative, so they run unchanged from here — verified after the move by
starting the broker and connecting a TLS client successfully.

**Run them from inside `Lab Code\`** (the `.bat` files already `cd` to their own folder):

```
EXTERN Files\Project 4 – Securing the Pipeline (TLS)\Lab Code\
├── certs\                      ca.pem, server.pem, server-key.pem, wrong-ca.pem
├── generate_certs.py           certificate chain generator
├── publisher_tls.py            TLS publisher
├── subscriber_tls.py           TLS subscriber
├── experiment_runner.py        the four experiments
├── rtt_latency.py              true round-trip latency measurement (written to replace
│                               the provided script's simulated timing)
├── mosquitto_insecure.conf     plaintext broker, port 1883
├── mosquitto_tls.conf          TLS broker, port 8883  (fixed listener line)
├── mosquitto_tls.conf.bak      original config, before the fix
├── 1_start_broker.bat / 2_start_subscriber.bat / 3_start_publisher.bat
└── screenshots\                all experiment screenshots + raw terminal logs
```

## Extern-provided reference material (in Drive, shared — not copied here)

Owned by Extern staff, so these stay as links rather than local copies:

- Sensor Generator Starter Notebook — the original template the Project 2 notebook came from
- Intro to Python / Control Flow / Defining Functions / Data Structures / Pandas — the course originals
- Task: Identify IoT Components in the Wild — Sample
- Sample: Alex's MQTT Topic Structure for MedVault
- (Sample) MedVault IoT Pipeline — Vulnerability Assessment
- Experiment Results Template (Project 4, Step 3)

## Notes

- **Project 0 – Orientation** exists on the Extern site but has no Drive folder and no files, so there is no folder for it here.
- **Drive now matches this folder step for step.** Project 5 in Drive previously had folders for Steps 1 and 2 only, with the Step 3 documents loose at the project root. `Step 3 – Measuring the Cost` and `Step 4 – Verify and Document` were created on 26 Oct 2026 and the Step 3 deliverable and lab log moved into the former.
- **The Drive Step 4 folder now holds all five documents.** The lab log and the lecture summary are Google Docs rebuilt from the local `.docx` files on 27 Oct 2026 after tasks 4 and 5 were finished; the earlier lab-log Doc was superseded by that rebuild and moved to Drive's trash.
- **Step 4's deliverable lives in Drive as the `.docx`, not as a Google Doc.** A Google Doc version was built first but could only carry the text and tables — the Drive connector cannot insert images into a document — so the `.docx` with the six evidence images embedded was uploaded instead and the Google Doc was binned. The Step 4 lab log is still a Google Doc, since it has no images.
- `Documents\Hydroficient-project\` is now empty — its contents moved here (lab code into Project 4, `hello_test.py` into Project 3). Safe to delete.
- Mosquitto installer (`mosquitto-2.1.2-install-windows-x64.exe`) is still in `Downloads` if the broker ever needs reinstalling.
- Where a document exists in Drive both as a Google Doc and as an uploaded `.docx`, both were pulled down; the one marked *(original upload)* is the uploaded file.
