"""
dashboard_subscriber.py
Grand Marina monitoring dashboard - subscribes to all Grand Marina topics
and prints each sensor reading in a readable format.
"""
import json
from datetime import datetime

import paho.mqtt.client as mqtt

BROKER_HOST = "localhost"
BROKER_PORT = 1883
TOPIC = "hydroficient/grandmarina/#"


def on_connect(client, userdata, flags, reason_code, properties):
    print("=" * 60)
    print("GRAND MARINA WATER MONITORING DASHBOARD")
    print(f"Connected at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60, flush=True)
    client.subscribe(TOPIC)


def on_message(client, userdata, msg):
    try:
        data = json.loads(msg.payload.decode())
    except (json.JSONDecodeError, UnicodeDecodeError):
        print(f"\n[Non-JSON message on {msg.topic}]: {msg.payload!r}", flush=True)
        return

    up = data.get("pressure_upstream")
    down = data.get("pressure_downstream")
    flow = data.get("flow_rate")

    print()
    print("─" * 40)
    print(f"Location: {data.get('location', 'unknown')}")
    print(f"Device ID: {data.get('device_id', 'unknown')}")
    print(f"Time: {data.get('timestamp', 'unknown')}")
    print(f"Count: #{data.get('counter', '?')}")
    print("─" * 40)
    print(f"Pressure (upstream): {up} PSI")
    print(f"Pressure (downstream): {down} PSI")
    print(f"Flow rate: {flow} gal/min")
    if isinstance(up, (int, float)) and isinstance(down, (int, float)):
        print(f"Pressure differential: {up - down:.1f} PSI")
    print(flush=True)


def main():
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="gm-dashboard")
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(BROKER_HOST, BROKER_PORT)
    try:
        client.loop_forever()
    except KeyboardInterrupt:
        print("\nDashboard stopped.")
        client.disconnect()


if __name__ == "__main__":
    main()
