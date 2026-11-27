# Hydroficient IoT Cyber Defense Externship

Work from the **Hydroficient IoT Cyber Defense** externship (Extern program 659), completed by
**Chike Okigbo** as a junior security engineer. The scenario: securing the IoT water-monitoring
system for a fictional client, *Grand Marina*.

The eight projects build on each other — from threat modeling an IoT fleet, through standing up an
insecure MQTT telemetry pipeline, to hardening it with TLS, device identity (mTLS), replay
defenses, a real-time dashboard, and finally AI-based anomaly detection.

## Projects

| # | Project | Focus |
|---|---------|-------|
| 1 | IoT Systems & Threat Modeling | Asset/CIA analysis and a threat model for the water-monitoring system |
| 2 | Python for IoT Security | Python fundamentals and a simulated sensor-data generator |
| 3 | Insecure MQTT Pipeline | A working-but-unencrypted publish/subscribe pipeline, and its vulnerabilities |
| 4 | Securing the Pipeline (TLS) | Encrypting the MQTT pipeline with TLS |
| 5 | Enforcing Device Identity & Provisioning | Mutual TLS (mTLS), per-device certs, and identity attack simulations |
| 6 | Defeating Replay Attacks | HMAC message signing and timestamp/nonce freshness checks |
| 7 | Real-Time Security Dashboard | Live monitoring dashboard and the capstone presentation |
| 8 | AI Anomaly Detection | Machine-learning model for detecting anomalous sensor behavior |

Each project folder holds the deliverable documents, lab code, screenshots, and logs.
See [`CATALOGUE.md`](CATALOGUE.md) for a file-by-file index.

## Running the lab code

The pipelines use the [Eclipse Mosquitto](https://mosquitto.org/) MQTT broker and Python
(`paho-mqtt`, `cryptography`, `scikit-learn`). The TLS/mTLS labs rely on certificates generated
locally by the `generate_certs.py` / `generate_client_certs.py` scripts in each project.

> **Note on certificates:** Private keys (`*-key.pem`) are intentionally **not** committed — they
> are throwaway lab material for `localhost` and are excluded via `.gitignore`. Regenerate them by
> running the cert-generation script in the relevant project's `Lab Code/` folder. The
> `SHARED_SECRET` value in the replay-defense code is a lab/demo constant, not a real credential.

## About

Completed November 2026. This repository is a portfolio record of the externship and is intended
for educational and demonstration purposes.
