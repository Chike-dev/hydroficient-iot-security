# test_no_cert.py - Should be REJECTED
# A rogue device holding only the CA certificate: no client certificate, no key.
# Under Project 4 (require_certificate false) this connected successfully.
# Under Project 5 (require_certificate true) the broker should refuse it
# during the TLS handshake, before any MQTT packet is exchanged.

import paho.mqtt.client as mqtt

# Handle paho-mqtt 2.0+ API change
try:
    MQTT_CLIENT_ARGS = {"callback_api_version": mqtt.CallbackAPIVersion.VERSION1}
except AttributeError:
    MQTT_CLIENT_ARGS = {}

print("=" * 60)
print("  ROGUE DEVICE TEST - connecting with NO client certificate")
print("  Credentials held: certs/ca.pem only")
print("=" * 60)

client = mqtt.Client(client_id="rogue-device", **MQTT_CLIENT_ARGS)

# Only CA cert, NO client certificate
client.tls_set(ca_certs="certs/ca.pem")

try:
    client.connect("localhost", 8883, keepalive=60)
    client.loop_start()
    # The TCP connect can return before the broker drops the handshake,
    # so give it a moment and then confirm whether we are really connected.
    import time
    time.sleep(3)
    if client.is_connected():
        print("ERROR: Connection should have been rejected!")
    else:
        print("SUCCESS: Connection rejected - the broker dropped us during the TLS handshake")
        print("         (no client certificate was presented)")
    client.loop_stop()
except Exception as e:
    print(f"SUCCESS: Connection rejected: {type(e).__name__}: {e}")

print("=" * 60)
