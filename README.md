# Smart Factory Monitor 🏭

Industry 4.0-style machine monitoring, running on an old ASUS laptop that I repurposed as a headless Ubuntu server.

Three simulated factory machines stream sensor data over **MQTT**. **Telegraf** stores it in **InfluxDB**, and **Grafana** shows a live dashboard with warning and fault limits. Everything runs in **Docker**.

![Smart Factory Monitor dashboard](dashboard.png)

## Architecture

```
Python simulator  --MQTT-->  Mosquitto  -->  Telegraf  -->  InfluxDB  -->  Grafana
 (3 machines)                (broker)       (collector)    (time-series)   (dashboard)
```

## What it does

- Simulates 3 machines (`cnc-1`, `press-2`, `conveyor-3`) that publish temperature, vibration, RPM and status every 2 seconds to `factory/<machine>/telemetry`
- Injects random overheating faults, followed by a gradual cool-down
- Status levels: **OK** below 60 °C, **WARNING** 60–75 °C, **FAULT** above 75 °C
- Grafana dashboard: live tiles coloured by status, plus a temperature trend with threshold lines, refreshing every 5 seconds

## Tech stack

| Layer | Tool |
|---|---|
| Hardware | ASUS Vivobook Go 15 (Celeron N4020, 8 GB RAM), previously unused |
| OS | Ubuntu Server 26.04 LTS, headless, managed over SSH |
| Containers | Docker + Docker Compose |
| Data source | Python simulator (`paho-mqtt`) |
| Messaging | Eclipse Mosquitto (MQTT broker) |
| Collection | Telegraf (`mqtt_consumer` → `influxdb_v2`) |
| Storage | InfluxDB 2 (time-series database) |
| Visualisation | Grafana (InfluxDB datasource provisioned automatically) |

## Run it yourself

```bash
git clone https://github.com/sarjilsajid/smart-factory-monitor.git
cd smart-factory-monitor
cp .env.example .env    # then set your own passwords and token
docker compose up -d --build
```

- Grafana: `http://<server-ip>:3000` (user `admin`)
- InfluxDB: `http://<server-ip>:8086`

## Problems I solved

- **The laptop slept when the lid closed.** I added a systemd-logind drop-in (`HandleLidSwitch=ignore`) and masked the sleep and suspend targets, so the server runs 24/7 with the lid shut.
- **No router access (rented home).** I couldn't reserve a fixed IP, so I used mDNS (Avahi) to reach the server by name as `factory-server.local`.
- **Copy-paste over SSH broke YAML indentation.** I wrote the Compose file in JSON, which is valid YAML and doesn't depend on whitespace.
- **Keeping secrets out of Git.** Passwords and tokens live in a git-ignored `.env` file; `.env.example` shows which values are needed.

## Next steps

- Grafana alert rules that send a notification when a machine hits FAULT
- Vibration analysis panel and simple anomaly detection
- Secure remote access with Tailscale
- Replace the simulator with a real sensor (e.g. an ESP32 board)

## About

Built by Sarjil, MSc Mechatronics and Robotics Engineering, University of Leeds, as a hands-on project in industrial IoT and data pipelines.
