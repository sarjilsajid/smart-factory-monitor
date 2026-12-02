import json, os, random, time
import paho.mqtt.client as mqtt

BROKER = os.getenv("MQTT_HOST", "mosquitto")
MACHINES = ["cnc-1", "press-2", "conveyor-3"]
temps = {m: 45.0 for m in MACHINES}

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
while True:
    try:
        client.connect(BROKER, 1883)
        break
    except OSError:
        print("Broker not ready, retrying...", flush=True)
        time.sleep(3)
client.loop_start()

while True:
    for m in MACHINES:
        temps[m] += random.uniform(-1.0, 1.0)
        if random.random() < 0.01:
            temps[m] += 20  # sudden overheating fault
        temps[m] -= (temps[m] - 45) * 0.05  # slowly cools back to normal
        temps[m] = max(35.0, min(temps[m], 95.0))
        t = round(temps[m], 1)
        data = {
            "machine": m,
            "temperature": t,
            "vibration": round(max(0, random.uniform(0.5, 2.0) + (t - 45) * 0.05), 2),
            "rpm": int(random.gauss(1500, 30)),
            "status": "FAULT" if t > 75 else "WARNING" if t > 60 else "OK",
        }
        client.publish(f"factory/{m}/telemetry", json.dumps(data))
        print(data, flush=True)
    time.sleep(2)
