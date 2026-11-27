"""True round-trip latency: publish -> broker -> subscriber callback, timed per message."""
import json, ssl, statistics, sys, time
import paho.mqtt.client as mqtt
from paho.mqtt.client import CallbackAPIVersion

TLS = sys.argv[1].lower() == "on"
COUNT = int(sys.argv[2]) if len(sys.argv) > 2 else 50
TOPIC = "grandmarina/latency/rtt"

pending, rtts = {}, []

def on_message(client, userdata, msg):
    now = time.perf_counter()
    try:
        seq = json.loads(msg.payload)["seq"]
    except Exception:
        return
    if seq in pending:
        rtts.append((now - pending.pop(seq)) * 1000)

c = mqtt.Client(client_id=f"rtt-{'tls' if TLS else 'plain'}",
                callback_api_version=CallbackAPIVersion.VERSION2)
c.on_message = on_message
if TLS:
    c.tls_set(ca_certs="certs/ca.pem", cert_reqs=ssl.CERT_REQUIRED,
              tls_version=ssl.PROTOCOL_TLS)
c.connect("localhost", 8883 if TLS else 1883, 60)
c.loop_start()
c.subscribe(TOPIC, qos=1)
time.sleep(1.0)

print(f"{'='*50}\n  True Round-Trip Latency  (TLS: {'ON' if TLS else 'OFF'})\n"
      f"  Messages: {COUNT}\n{'='*50}\n")

for seq in range(COUNT):
    pending[seq] = time.perf_counter()
    c.publish(TOPIC, json.dumps({"seq": seq, "pressure_psi": 82.5}), qos=1)
    time.sleep(0.05)          # pacing between samples, excluded from the measurement

time.sleep(2.0)
c.loop_stop(); c.disconnect()

if rtts:
    print(f"{'='*50}\n  Results (TLS {'ON' if TLS else 'OFF'})\n{'='*50}")
    print(f"  Replies received: {len(rtts)}/{COUNT}")
    print(f"  Average RTT: {statistics.mean(rtts):.2f} ms")
    print(f"  Min RTT:     {min(rtts):.2f} ms")
    print(f"  Max RTT:     {max(rtts):.2f} ms")
    print(f"  Median RTT:  {statistics.median(rtts):.2f} ms")
    if len(rtts) > 1:
        print(f"  Std dev:     {statistics.stdev(rtts):.2f} ms")
    print(f"{'='*50}")
else:
    print("No replies received.")
