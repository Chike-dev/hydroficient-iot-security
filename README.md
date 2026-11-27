# Jr. Security Engineer — IoT Cyber Defense Externship (Hydroficient)

> 🏆 **Top Performer** — recognized in the top 10% of participants (Extern, Nov 2026).

Hands-on security engineering work completed by **Chike Okigbo** as a junior security engineer
on the **Hydroficient IoT Cyber Defense** externship (Extern program 659).

**Background.** [Hydroficient](https://www.extern.com/externships/hydroficient-iot-cyber-defense-externship)
is a climate-technology company that builds automated systems to optimize water usage in commercial and
industrial buildings across North America. Its smart water-management platform streams sensor data
constantly, so a breach could disrupt real operations. Over an 8-week program I worked as a cybersecurity
engineer hardening that kind of system — using a **simulated hotel water-monitoring deployment** ("Grand
Marina") as the lab — and the work builds toward a Security Improvement Report: risk insights,
documentation, and design recommendations that better protect their devices and data.

**What it does, in one line:** takes an IoT water-monitoring sensor network from a wide-open,
unencrypted MQTT pipeline to a hardened, defended, and self-monitoring system — building the pipeline
first, then proving each attack against it and shipping the control that stops it.

## What this proves

This is a full defensive build, not a set of disconnected exercises. Across eight projects it
demonstrates the ability to:

- **Build** a working IoT telemetry pipeline (MQTT publishers, subscribers, and a broker) that moves
  real sensor data end to end.
- **Threat-model** that system — mapping assets, CIA impact, and attacker paths before writing defenses.
- **Protect data in transit** with TLS encryption, so readings can't be sniffed or read off the wire.
- **Enforce device identity** with mutual TLS (mTLS) and per-device certificates, so only provisioned
  devices can connect — and rogue/expired/forged devices are rejected.
- **Defeat replay and forgery** with HMAC message signing plus timestamp/counter freshness checks, so a
  captured message can't be replayed and a fake reading can't be forged without the key.
- **Detect and respond in real time** with a live monitoring dashboard that shows normal, rule-blocked,
  and AI-flagged traffic at a glance during an active attack.
- **Catch the unknown** with a machine-learning anomaly detector (Isolation Forest) that flags
  suspicious sensor behavior the fixed rules don't cover.

Each layer is validated by running the matching attack against it and capturing the evidence.

## Projects

| # | Project | What it builds / protects |
|---|---------|---------------------------|
| 1 | [IoT Systems & Threat Modeling](Project%201%20%E2%80%93%20IoT%20Systems%20%26%20Threat%20Modeling) | Asset/CIA analysis and a threat model for the water-monitoring system |
| 2 | [Python for IoT Security](Project%202%20%E2%80%93%20Python%20for%20IoT%20Security) | Python foundations and a simulated sensor-data generator (the telemetry source) |
| 3 | [Insecure MQTT Pipeline](Project%203%20%E2%80%93%20Insecure%20MQTT%20Pipeline) | A working publish/subscribe pipeline — and a documented view of everything it exposes |
| 4 | [Securing the Pipeline (TLS)](Project%204%20%E2%80%93%20Securing%20the%20Pipeline%20%28TLS%29) | Encrypts the MQTT pipeline with TLS so traffic can't be read in transit |
| 5 | [Enforcing Device Identity & Provisioning](Project%205%20%E2%80%93%20Enforcing%20Device%20Identity%20%26%20Provisioning) | Mutual TLS, per-device certs, and identity attack simulations (rogue/expired/forged) |
| 6 | [Defeating Replay Attacks](Project%206%20%E2%80%93%20Defeating%20Replay%20Attacks) | HMAC signing + freshness checks that stop replayed and forged messages |
| 7 | [Real-Time Security Dashboard](Project%207%20%E2%80%93%20Real-Time%20Security%20Dashboard) | A live attack-monitoring dashboard and the capstone presentation |
| 8 | [AI Anomaly Detection](Project%208%20%E2%80%93%20AI%20Anomaly%20Detection) | An ML model that flags anomalous sensor behavior beyond the fixed rules |

Each project folder holds the deliverable documents, lab code, screenshots, and run logs.
See [`CATALOGUE.md`](CATALOGUE.md) for a file-by-file index.

## Tech stack

Python (`paho-mqtt`, `cryptography`, `scikit-learn`, `pandas`) · [Eclipse Mosquitto](https://mosquitto.org/)
MQTT broker · TLS / mTLS (X.509) · HMAC-SHA256 · WebSocket dashboard (HTML/JS) · Isolation Forest.

## Running the lab code

The TLS/mTLS labs rely on certificates generated locally by the `generate_certs.py` /
`generate_client_certs.py` scripts in each project's `Lab Code/` folder.

> **Certificates & secrets:** Private keys (`*-key.pem`) are intentionally **not** committed — they
> are throwaway lab material for `localhost`, excluded via `.gitignore`. Regenerate them with the
> cert-generation script in the relevant project. The `SHARED_SECRET` in the replay-defense code is a
> lab/demo constant, not a real credential.

---

*Completed 2026 · a portfolio record of the externship, for educational and demonstration purposes.*
