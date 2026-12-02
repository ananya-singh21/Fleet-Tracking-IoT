# 🚛 IoT-Based Fleet Connectivity Monitoring System

A real-time fleet monitoring prototype built using **Python, MQTT, AWS IoT Core and Flask**. The system simulates GPS data from ten virtual trucks, securely transmits vehicle telemetry to AWS IoT Core, and displays live vehicle information through a web dashboard.

## 📌 Project Overview

The project demonstrates an IoT-based fleet connectivity monitoring solution for tracking vehicle locations, speeds and connectivity status.

Ten virtual trucks generate GPS readings around Solapur. These readings are transmitted to AWS IoT Core using MQTT over a secure TLS connection. A Flask backend receives the messages and provides the latest vehicle data to a web dashboard.

## ✨ Features

- Simulation of 10 virtual trucks.
- GPS coordinate and speed generation.
- MQTT communication using AWS IoT Core.
- Secure TLS-based device authentication.
- QoS 1 message publishing with acknowledgements.
- Simulated network interruption and local message buffering.
- Automatic retransmission of buffered readings after reconnection.
- Real-time fleet dashboard.
- Interactive vehicle location map using Leaflet.
- Vehicle status, speed and GPS details.
- Network alerts section.

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| IoT Cloud Platform | AWS IoT Core |
| Messaging Protocol | MQTT |
| MQTT Library | Paho MQTT |
| Backend | Flask |
| Frontend | HTML, CSS, JavaScript |
| Map Visualization | Leaflet.js |
| Map Tiles | OpenStreetMap |
| Security | TLS and X.509 Certificates |
| Development Environment | Visual Studio Code |

## 🏗️ System Architecture

```text
10 Virtual Trucks
       |
       v
Python GPS Simulator
       |
       v
MQTT over TLS (Port 8883)
       |
       v
AWS IoT Core
       |
       v
Flask MQTT Subscriber
       |
       v
Flask REST API
       |
       v
Web Dashboard
       |
       +---- Vehicle Statistics
       +---- Live GPS Map
       +---- Vehicle Details
       +---- Network Alerts
```

## 📂 Project Structure

```text
Fleet-Tracking-IoT/
│
├── simulator/
│   └── gps_simulator.py
│
├── dashboard/
│   ├── app.py
│   ├── templates/
│   │   └── index.html
│   └── static/
│       ├── style.css
│       └── script.js
│
├── certs/
│   └── aws-iot/
│       └── Local AWS certificates (not committed)
│
├── requirements.txt
└── .gitignore
```

## ⚙️ Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/ananya-singh21/Fleet-Tracking-IoT.git
cd Fleet-Tracking-IoT
```

### 2. Create a Python virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure AWS IoT Core

Before running the application:

- Create an AWS IoT Thing.
- Create and activate an X.509 device certificate.
- Configure an AWS IoT policy with the required MQTT permissions.
- Obtain your AWS IoT Core endpoint.
- Download the Amazon Root CA certificate and device certificate files.
- Place the required certificate files in the local `certs/aws-iot/` directory.
- Configure the AWS endpoint and certificate paths in the Python application files.

**Security note:** AWS private keys and certificates are not included in this repository. Never upload private keys or AWS credentials to GitHub.

### 5. Run the GPS simulator

Open the first terminal:

```bash
python simulator/gps_simulator.py
```

The simulator generates and publishes GPS readings for the virtual trucks.

### 6. Run the Flask dashboard

Open a second terminal and activate the virtual environment if needed.

Run:

```bash
python dashboard/app.py
```

### 7. Open the dashboard

Visit:

http://127.0.0.1:5000

Keep both the simulator and Flask application running during the demonstration.

## 📊 Dashboard Modules

**1. Fleet Statistics**

Displays total vehicles, online vehicles, offline vehicles and average speed.

**2. Live Fleet Location**

Displays vehicle GPS coordinates on an interactive map around Solapur.

**3. Network Alerts**

Provides a section for fleet connectivity updates.

**4. Vehicle Details**

Displays vehicle ID, latitude, longitude, speed, last updated time and connectivity status.

## 🔐 Security

The project uses AWS IoT Core X.509 certificates and TLS-secured MQTT communication. AWS IoT policies control the MQTT actions permitted for connected clients.

Sensitive certificate files, private keys and the Python virtual environment are excluded using `.gitignore`.

## 🚀 Future Enhancements

- Integration with physical GPS and IoT hardware.
- Database storage for historical vehicle telemetry.
- Geofencing and route deviation alerts.
- Advanced fleet analytics and reporting.
- User authentication and role-based access.
- Production deployment of the dashboard.

## 👩‍💻 Author

**Ananya Singh**  
B.Tech – Computer Science and Engineering  
MIT Vishwaprayag University, Solapur

---

*Developed as an IoT and Cloud Computing project.*
