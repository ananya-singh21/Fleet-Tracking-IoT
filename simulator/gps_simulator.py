import logging
import time
import json
import random
import ssl
from datetime import datetime, timezone
import paho.mqtt.client as mqtt

# ==========================================
# AWS IoT CORE CONFIGURATION
# ==========================================

BROKER = "a4a1iqy1lbyk2-ats.iot.ap-south-1.amazonaws.com"
PORT = 8883
TOPIC_PREFIX = "fleet/solapur"

# Certificate file paths
CA_CERT = "certs/aws-iot/AmazonRootCA1.pem"
CLIENT_CERT = "certs/aws-iot/FleetSimulator.cert.pem"
PRIVATE_KEY = "certs/aws-iot/FleetSimulator.private.key"

# Create MQTT client
client = mqtt.Client(
    mqtt.CallbackAPIVersion.VERSION2,
    client_id="fleet-simulator"
)

logging.basicConfig(level=logging.DEBUG)
client.enable_logger()


# Configure secure TLS connection
client.tls_set(
    ca_certs=CA_CERT,
    certfile=CLIENT_CERT,
    keyfile=PRIVATE_KEY,
    tls_version=ssl.PROTOCOL_TLS_CLIENT
)


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Connected to AWS IoT Core successfully!")
    else:
        print("AWS IoT connection failed:", reason_code)


client.on_connect = on_connect


# ==========================================
# CREATE 10 VIRTUAL VEHICLES
# ==========================================

vehicles = []

for i in range(1, 11):
    vehicles.append({
        "vehicle_id": f"TRUCK-{i:03d}",
        "latitude": 17.6599 + random.uniform(-0.02, 0.02),
        "longitude": 75.9064 + random.uniform(-0.02, 0.02),
        "speed": random.randint(20, 60),
        "buffer": []
    })


# ==========================================
# GENERATE GPS READINGS
# ==========================================

def generate_gps_reading(vehicle):

    vehicle["latitude"] += random.uniform(-0.001, 0.001)
    vehicle["longitude"] += random.uniform(-0.001, 0.001)
    vehicle["speed"] = random.randint(20, 80)

    return {
        "vehicle_id": vehicle["vehicle_id"],
        "latitude": round(vehicle["latitude"], 6),
        "longitude": round(vehicle["longitude"], 6),
        "speed": vehicle["speed"],
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


# ==========================================
# PUBLISH GPS DATA USING MQTT QoS 1
# ==========================================

def send_data(reading, status):

    vehicle_id = reading["vehicle_id"]
    topic = f"{TOPIC_PREFIX}/{vehicle_id}"

    payload = json.dumps(reading)

    info = client.publish(
        topic,
        payload,
        qos=1
    )

    info.wait_for_publish(timeout=10)

    if not info.is_published():
        raise RuntimeError(
            f"MQTT publish failed for {vehicle_id}"
        )

    print(
        f"{status}: {vehicle_id} | "
        f"Speed: {reading['speed']} km/h | "
        f"MQTT: {topic}"
    )


# ==========================================
# CONNECT TO AWS IOT CORE
# ==========================================

print("Connecting securely to AWS IoT Core...")

try:

    client.connect(BROKER, PORT, 60)
    client.loop_start()

    # Wait for connection
    timeout = time.time() + 15

    while not client.is_connected():

        if time.time() > timeout:
            raise TimeoutError(
                "Could not connect to AWS IoT Core"
            )

        time.sleep(0.1)

    print("\nStarting Fleet GPS Simulator...")
    print("Connected to AWS IoT Core.")
    print("Simulating 10 vehicles around Solapur.")
    print("TRUCK-003 will experience network failure.")
    print("Press CTRL+C to stop.\n")

    cycle = 0

    while True:

        cycle += 1

        print(f"\n========== CYCLE {cycle} ==========")

        for vehicle in vehicles:

            vehicle_id = vehicle["vehicle_id"]

            # Simulate network failure for TRUCK-003
            is_online = not (
                vehicle_id == "TRUCK-003"
                and 3 <= cycle <= 5
            )

            reading = generate_gps_reading(vehicle)

            if not is_online:

                vehicle["buffer"].append(reading)

                print(
                    f"OFFLINE: {vehicle_id} | "
                    f"Saved in buffer | "
                    f"Buffer size: {len(vehicle['buffer'])}"
                )

            else:

                # Resend buffered readings first
                if vehicle["buffer"]:

                    print(
                        f"\nRECONNECTED: {vehicle_id}"
                    )

                    print(
                        f"Resending {len(vehicle['buffer'])} readings..."
                    )

                    for old_reading in vehicle["buffer"]:
                        send_data(old_reading, "RESENT")

                    vehicle["buffer"].clear()

                # Send current GPS reading
                send_data(reading, "LIVE")

        print("\nNext update in 3 seconds...")
        time.sleep(3)


except KeyboardInterrupt:

    print("\nFleet simulator stopped.")

except Exception as error:

    print("Error:", error)

finally:

    client.disconnect()
    client.loop_stop()

    print("AWS IoT MQTT connection closed.")
