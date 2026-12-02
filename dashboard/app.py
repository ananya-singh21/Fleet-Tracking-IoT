
import json
import ssl
import threading
from pathlib import Path

from flask import Flask, render_template, jsonify
import paho.mqtt.client as mqtt

app = Flask(__name__)

# ==========================================
# AWS IOT CORE CONFIGURATION
# ==========================================

AWS_ENDPOINT = "a4a1iqy1lbyk2-ats.iot.ap-south-1.amazonaws.com"
AWS_PORT = 8883
MQTT_TOPIC = "fleet/solapur/#"

# Certificate paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
CERT_DIR = PROJECT_DIR / "certs" / "aws-iot"

# Store latest data from each truck
truck_data = {}
mqtt_connected = False


# ==========================================
# MQTT CALLBACKS
# ==========================================

def on_connect(client, userdata, flags, reason_code, properties):
    global mqtt_connected

    if reason_code == 0:
        mqtt_connected = True
        print("Dashboard connected to AWS IoT Core!")

        client.subscribe(MQTT_TOPIC, qos=1)
        print("Subscribed to:", MQTT_TOPIC)

    else:
        mqtt_connected = False
        print("AWS MQTT connection failed:", reason_code)


def on_disconnect(client, userdata, disconnect_flags, reason_code, properties):
    global mqtt_connected

    mqtt_connected = False
    print("Dashboard disconnected from AWS IoT Core")


def on_message(client, userdata, message):
    try:
        reading = json.loads(message.payload.decode())
        vehicle_id = reading["vehicle_id"]

        truck_data[vehicle_id] = reading

        print("Received GPS data:", vehicle_id)

    except Exception as error:
        print("Message processing error:", error)


# ==========================================
# START AWS MQTT SUBSCRIBER
# ==========================================

def start_mqtt():

    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        client_id="fleet-dashboard"
    )

    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_message = on_message

    # Secure TLS connection to AWS IoT Core
    client.tls_set(
        ca_certs=str(CERT_DIR / "AmazonRootCA1.pem"),
        certfile=str(CERT_DIR / "FleetSimulator.cert.pem"),
        keyfile=str(CERT_DIR / "FleetSimulator.private.key"),
        cert_reqs=ssl.CERT_REQUIRED,
        tls_version=ssl.PROTOCOL_TLS_CLIENT
    )

    print("Connecting dashboard to AWS IoT Core...")

    client.connect(AWS_ENDPOINT, AWS_PORT, 60)
    client.loop_forever()


# ==========================================
# FLASK ROUTES
# ==========================================

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/trucks")
def get_trucks():
    return jsonify({
        "connected": mqtt_connected,
        "trucks": list(truck_data.values())
    })


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    mqtt_thread = threading.Thread(
        target=start_mqtt,
        daemon=True
    )

    mqtt_thread.start()

    app.run(
        debug=True,
        use_reloader=False
    )
