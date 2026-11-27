"""
sensor_publisher.py
Simulated Grand Marina water sensor that publishes readings to an MQTT broker.
"""
import json
import random
import time
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

BROKER_HOST = "localhost"
BROKER_PORT = 1883
INTERVAL_SECONDS = 2


class WaterSensorMQTT:
    def __init__(self, device_id, location, broker=BROKER_HOST, port=BROKER_PORT):
        self.device_id = device_id
        self.location = location
        self.topic = f"hydroficient/grandmarina/sensors/{location}/readings"
        self.counter = 0
        # Baseline values the readings drift around
        self.base_up = 82.0
        self.base_down = 77.0
        self.base_flow = 40.0

        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2, client_id=device_id
        )
        self.client.connect(broker, port)
        self.client.loop_start()

    def get_reading(self):
        self.counter += 1
        return {
            "device_id": self.device_id,
            "location": self.location,
            "timestamp": datetime.now(timezone.utc).isoformat(),  # ISO 8601 UTC
            "counter": self.counter,
            "pressure_upstream": round(self.base_up + random.uniform(-2.0, 2.0), 1),
            "pressure_downstream": round(self.base_down + random.uniform(-2.0, 2.0), 1),
            "flow_rate": round(self.base_flow + random.uniform(-3.0, 3.0), 1),
        }

    def publish(self):
        reading = self.get_reading()
        self.client.publish(self.topic, json.dumps(reading))
        return reading

    def stop(self):
        self.client.loop_stop()
        self.client.disconnect()


def main():
    sensor = WaterSensorMQTT("GM-HYDROLOGIC-01", "main-building")
    print(f"Starting device: {sensor.device_id}")
    print(f"Location: {sensor.location}")
    print(f"Publishing to: {sensor.topic}")
    print(f"Interval: {INTERVAL_SECONDS} seconds")
    print("-" * 40)
    try:
        while True:
            r = sensor.publish()
            print(
                f"[{r['counter']}] Pressure: {r['pressure_upstream']}/"
                f"{r['pressure_downstream']} PSI, Flow: {r['flow_rate']} gal/min",
                flush=True,
            )
            time.sleep(INTERVAL_SECONDS)
    except KeyboardInterrupt:
        print("\nStopping sensor.")
    finally:
        sensor.stop()


if __name__ == "__main__":
    main()
