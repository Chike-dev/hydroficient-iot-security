"""
mtls_benchmark.py - mTLS Performance Benchmark Tool

Compares one-way TLS vs mutual TLS performance for The Grand Marina.

Modes:
  connection  - Measures connection establishment time
  latency     - Measures message round-trip latency

Usage:
  python mtls_benchmark.py --mode connection --trials 20
  python mtls_benchmark.py --mode latency --count 50

Requirements:
  - Mosquitto broker running with one-way TLS on port 8883
  - Mosquitto broker running with mTLS on port 8884
  - Certificates in certs/ directory
"""

import argparse
import json
import ssl
import statistics
import time
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

# =============================================================================
# Handle paho-mqtt 2.0+ API change
# =============================================================================
try:
    MQTT_CLIENT_ARGS = {"callback_api_version": mqtt.CallbackAPIVersion.VERSION1}
except AttributeError:
    MQTT_CLIENT_ARGS = {}

# =============================================================================
# Configuration
# =============================================================================
BROKER_HOST = "localhost"
TLS_PORT = 8883       # One-way TLS broker
MTLS_PORT = 8884      # Mutual TLS broker

# Certificate paths
CA_CERT = "certs/ca.pem"
CLIENT_CERT = "certs/device-001.pem"
CLIENT_KEY = "certs/device-001-key.pem"

TOPIC = "hydroficient/benchmark/test"


# =============================================================================
# Connection Time Benchmark
# =============================================================================
# Measurement design note (added after the first run, 2026-10-21)
# -----------------------------------------------------------------------------
# The first version of this file measured all one-way TLS trials first, then all
# mTLS trials, and reported mTLS as 27% FASTER - which cannot be true, since
# mTLS adds a client Certificate + CertificateVerify message and a signature
# verification to the same handshake. Whichever side runs first pays one-off
# warm-up costs (first import of the OpenSSL code paths, first socket, CPU
# frequency ramp-up): trial 1 of the first side came in at 86.7 ms against a
# ~10 ms steady state. Two changes fix it:
#   --warmup N  discards the first N trials of EACH side, so neither side is
#               charged for cold start.
#   --order     runs the pair in either order. Running it both ways and
#               comparing is a counterbalanced design: if "whoever goes first
#               is slower" survives the swap, the difference is order, not mTLS.
# =============================================================================
def measure_connection(port, trials, label, use_mtls=False, warmup=0):
    """Measure connection establishment time against one broker."""

    print(f"Testing {label} (port {port})...")
    if warmup:
        print(f"  ({warmup} warm-up trials, discarded)")

    times = []

    tls_kwargs = {"ca_certs": CA_CERT, "cert_reqs": ssl.CERT_REQUIRED, "tls_version": ssl.PROTOCOL_TLS}
    if use_mtls:
        tls_kwargs["certfile"] = CLIENT_CERT
        tls_kwargs["keyfile"] = CLIENT_KEY

    for i in range(warmup + trials):
        measured = i >= warmup
        client = mqtt.Client(
            client_id=f"bench-{port}-{i}", **MQTT_CLIENT_ARGS
        )

        try:
            client.tls_set(**tls_kwargs)
        except FileNotFoundError as e:
            print(f"  [ERROR] Certificate not found: {e}")
            return []
        except Exception as e:
            print(f"  [ERROR] TLS setup failed: {e}")
            return []

        start = time.perf_counter()
        try:
            client.connect(BROKER_HOST, port, keepalive=10)
            client.loop_start()
            # Wait for connection (max 5 seconds)
            timeout = time.time() + 5
            while not client.is_connected() and time.time() < timeout:
                time.sleep(0.001)
            end = time.perf_counter()

            if client.is_connected():
                elapsed_ms = (end - start) * 1000
                if measured:
                    times.append(elapsed_ms)
                    print(f"  Trial {i + 1 - warmup}: {elapsed_ms:.1f} ms")
                else:
                    print(f"  Warm-up {i + 1}: {elapsed_ms:.1f} ms (discarded)")
            else:
                print(f"  Trial {i + 1 - warmup}: TIMEOUT")
        except Exception as e:
            print(f"  Trial {i + 1 - warmup}: ERROR - {e}")
        finally:
            client.loop_stop()
            client.disconnect()
            time.sleep(0.1)  # Brief pause between trials

    return times


def benchmark_connection(trials=20, warmup=5, order="tls-first"):
    """Measure connection establishment time for TLS vs mTLS."""

    print("=" * 60)
    print("mTLS Benchmark: Connection Time")
    print("=" * 60)
    print(f"Running {trials} connection trials for each mode...")
    print(f"Warm-up per side: {warmup} | Order: {order}\n")

    tls_args = (TLS_PORT, trials, "One-Way TLS", False, warmup)
    mtls_args = (MTLS_PORT, trials, "Mutual TLS", True, warmup)

    if order == "mtls-first":
        mtls_times = measure_connection(*mtls_args)
        print()
        tls_times = measure_connection(*tls_args)
    else:
        tls_times = measure_connection(*tls_args)
        print()
        mtls_times = measure_connection(*mtls_args)

    # --- Display Results ---
    print()
    if tls_times and mtls_times:
        report_comparison(
            "Connection Time Comparison", "Trials", tls_times, mtls_times
        )
    else:
        print("[ERROR] Not enough successful trials to compare.")
        if not tls_times:
            print("  One-Way TLS broker (port 8883): no successful connections")
        if not mtls_times:
            print("  mTLS broker (port 8884): no successful connections")


# =============================================================================
# Shared result reporting
# =============================================================================
def report_comparison(title, unit_label, tls_values, mtls_values):
    """Print the TLS vs mTLS comparison block for either benchmark mode."""

    tls_avg = statistics.mean(tls_values)
    mtls_avg = statistics.mean(mtls_values)
    overhead_ms = mtls_avg - tls_avg
    overhead_pct = (overhead_ms / tls_avg) * 100 if tls_avg > 0 else 0
    # A negative overhead is a real possible outcome (mTLS changes the handshake,
    # not the message path), so the sign is formatted once, here. The first
    # version hardcoded a "+" and printed "+-6.3 ms".
    sign = "+" if overhead_ms >= 0 else ""

    print("=" * 60)
    print(f"  {title}")
    print("=" * 60)
    print(f"  {unit_label}: {min(len(tls_values), len(mtls_values))}")
    print()
    print("  One-Way TLS:")
    print(f"    Average: {tls_avg:.1f} ms")
    print(f"    Median: {statistics.median(tls_values):.1f} ms")
    print(f"    Min: {min(tls_values):.1f} ms | Max: {max(tls_values):.1f} ms")
    print()
    print("  Mutual TLS:")
    print(f"    Average: {mtls_avg:.1f} ms")
    print(f"    Median: {statistics.median(mtls_values):.1f} ms")
    print(f"    Min: {min(mtls_values):.1f} ms | Max: {max(mtls_values):.1f} ms")
    print()
    print(f"  Overhead: {sign}{overhead_ms:.1f} ms ({sign}{overhead_pct:.1f}%)")
    print("=" * 60)


# =============================================================================
# Message Latency Benchmark
# =============================================================================
def benchmark_latency(count=50, warmup=10, order="tls-first"):
    """Measure message publish-to-receive latency for TLS vs mTLS."""

    print("=" * 60)
    print("mTLS Benchmark: Message Latency")
    print("=" * 60)
    print(f"Sending {count} messages for each mode...")
    print(f"Warm-up per side: {warmup} messages | Order: {order}\n")

    tls_args = (TLS_PORT, count, "One-Way TLS", False, warmup)
    mtls_args = (MTLS_PORT, count, "Mutual TLS", True, warmup)

    if order == "mtls-first":
        mtls_latencies = measure_latency(*mtls_args)
        print()
        tls_latencies = measure_latency(*tls_args)
    else:
        tls_latencies = measure_latency(*tls_args)
        print()
        mtls_latencies = measure_latency(*mtls_args)

    # --- Display Results ---
    print()
    if tls_latencies and mtls_latencies:
        report_comparison(
            "Message Latency Comparison", "Messages", tls_latencies, mtls_latencies
        )
    else:
        print("[ERROR] Not enough data to compare.")


def measure_latency(port, count, label, use_mtls=False, warmup=0):
    """Measure publish-subscribe latency on a specific port."""

    print(f"Testing {label} (port {port})...")
    if warmup:
        print(f"  ({warmup} warm-up messages, discarded)")

    latencies = []
    received_times = {}

    # --- Subscriber ---
    sub_client = mqtt.Client(client_id=f"bench-sub-{port}", **MQTT_CLIENT_ARGS)

    def on_message(client, userdata, msg):
        received_times[msg.payload.decode()] = time.perf_counter()

    sub_client.on_message = on_message

    tls_kwargs = {"ca_certs": CA_CERT, "cert_reqs": ssl.CERT_REQUIRED, "tls_version": ssl.PROTOCOL_TLS}
    if use_mtls:
        tls_kwargs["certfile"] = CLIENT_CERT
        tls_kwargs["keyfile"] = CLIENT_KEY

    try:
        sub_client.tls_set(**tls_kwargs)
        sub_client.connect(BROKER_HOST, port, keepalive=30)
        sub_client.subscribe(TOPIC, qos=0)
        sub_client.loop_start()
        time.sleep(0.5)  # Wait for subscription to establish
    except Exception as e:
        print(f"  [ERROR] Subscriber connection failed: {e}")
        return []

    # --- Publisher ---
    pub_client = mqtt.Client(client_id=f"bench-pub-{port}", **MQTT_CLIENT_ARGS)

    try:
        pub_client.tls_set(**tls_kwargs)
        pub_client.connect(BROKER_HOST, port, keepalive=30)
        pub_client.loop_start()
        time.sleep(0.5)
    except Exception as e:
        print(f"  [ERROR] Publisher connection failed: {e}")
        sub_client.loop_stop()
        sub_client.disconnect()
        return []

    print(f"  Connected. Publishing {warmup + count} messages ({warmup} warm-up + {count} measured)...")

    # --- Send messages and measure ---
    # The first messages through a fresh connection are the slowest (TLS
    # session just established, buffers cold), so they are sent but not
    # recorded - otherwise whichever side runs first looks slower.
    for i in range(warmup + count):
        msg_id = f"{port}-{i}-{time.perf_counter()}"
        send_time = time.perf_counter()
        pub_client.publish(TOPIC, msg_id, qos=0)

        # Wait for message to arrive (max 2 seconds)
        timeout = time.time() + 2
        while msg_id not in received_times and time.time() < timeout:
            time.sleep(0.0005)

        if msg_id in received_times and i >= warmup:
            latency_ms = (received_times[msg_id] - send_time) * 1000
            latencies.append(latency_ms)

        time.sleep(0.02)  # Small gap between messages

    # Cleanup
    pub_client.loop_stop()
    pub_client.disconnect()
    sub_client.loop_stop()
    sub_client.disconnect()

    if latencies:
        avg = statistics.mean(latencies)
        print(f"  Average latency: {avg:.1f} ms")
    else:
        print("  [ERROR] No messages received")

    return latencies


# =============================================================================
# Main
# =============================================================================
def main():
    parser = argparse.ArgumentParser(
        description="mTLS Performance Benchmark for The Grand Marina"
    )
    parser.add_argument(
        "--mode",
        choices=["connection", "latency"],
        required=True,
        help="Benchmark mode: 'connection' or 'latency'",
    )
    parser.add_argument(
        "--trials",
        type=int,
        default=20,
        help="Number of connection trials (default: 20)",
    )
    parser.add_argument(
        "--count",
        type=int,
        default=50,
        help="Number of messages for latency test (default: 50)",
    )
    parser.add_argument(
        "--warmup",
        type=int,
        default=None,
        help="Discarded warm-up trials/messages per side "
        "(default: 5 for connection, 10 for latency). 0 reproduces the "
        "original cold-start-biased run.",
    )
    parser.add_argument(
        "--order",
        choices=["tls-first", "mtls-first"],
        default="tls-first",
        help="Which broker to measure first (default: tls-first). Run both "
        "ways to cancel out order effects.",
    )

    args = parser.parse_args()

    if args.mode == "connection":
        warmup = 5 if args.warmup is None else args.warmup
        benchmark_connection(trials=args.trials, warmup=warmup, order=args.order)
    elif args.mode == "latency":
        warmup = 10 if args.warmup is None else args.warmup
        benchmark_latency(count=args.count, warmup=warmup, order=args.order)


if __name__ == "__main__":
    main()
