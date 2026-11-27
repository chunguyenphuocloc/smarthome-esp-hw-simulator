import os
"""
SmartHome - 99 Node Simulator
Giả lập 99 node ESP8266 gửi dữ liệu cảm biến lên MQTT
"""
import paho.mqtt.client as mqtt
import json, time, random, threading, ssl
from datetime import datetime

# ==================== CẤU HÌNH ====================
MQTT_HOST  = os.getenv("MQTT_HOST", "your-cluster.s1.eu.hivemq.cloud")
MQTT_PORT  = 8883
MQTT_USER  = os.getenv("MQTT_USER", "YOUR_MQTT_USERNAME")
MQTT_PASS  = os.getenv("MQTT_PASS", "YOUR_MQTT_PASSWORD")

NUM_NODES       = 99
PUBLISH_INTERVAL = 5   # giây

# ==================== FAKE DATA PROFILES ====================
# Mỗi node có "phòng" riêng để data thực tế hơn
ROOM_PROFILES = [
    {"room": "Living Room",  "temp_base": 28, "humi_base": 65, "light_base": 70},
    {"room": "Bedroom",      "temp_base": 26, "humi_base": 60, "light_base": 20},
    {"room": "Kitchen",      "temp_base": 32, "humi_base": 75, "light_base": 80},
    {"room": "Bathroom",     "temp_base": 29, "humi_base": 85, "light_base": 50},
    {"room": "Garden",       "temp_base": 33, "humi_base": 55, "light_base": 90},
    {"room": "Garage",       "temp_base": 35, "humi_base": 50, "light_base": 30},
    {"room": "Office",       "temp_base": 25, "humi_base": 58, "light_base": 60},
    {"room": "Storage",      "temp_base": 30, "humi_base": 70, "light_base": 10},
]

# ==================== NODE CLASS ====================
class FakeNode:
    def __init__(self, node_id: int):
        self.node_id   = f"node_{node_id:03d}"
        self.profile   = ROOM_PROFILES[node_id % len(ROOM_PROFILES)]
        self.relay1    = False
        self.relay2    = False
        self.connected = False

        # Khởi tạo MQTT client riêng cho mỗi node
        self.client = mqtt.Client(client_id=self.node_id, protocol=mqtt.MQTTv311)
        self.client.username_pw_set(MQTT_USER, MQTT_PASS)
        self.client.tls_set(cert_reqs=ssl.CERT_NONE)
        self.client.tls_insecure_set(True)
        self.client.on_connect    = self._on_connect
        self.client.on_message    = self._on_message
        self.client.on_disconnect = self._on_disconnect

    def _on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            self.connected = True
            self.client.subscribe(f"smarthome/{self.node_id}/cmd")
            self.client.publish(
                f"smarthome/{self.node_id}/status",
                json.dumps({"status": "online", "node": self.node_id, "room": self.profile["room"]})
            )
        else:
            print(f"[{self.node_id}] Connect failed rc={rc}")

    def _on_disconnect(self, client, userdata, rc):
        self.connected = False

    def _on_message(self, client, userdata, msg):
        try:
            cmd = json.loads(msg.payload.decode())
            if "relay1" in cmd: self.relay1 = bool(cmd["relay1"])
            if "relay2" in cmd: self.relay2 = bool(cmd["relay2"])
            print(f"[{self.node_id}] CMD: relay1={self.relay1} relay2={self.relay2}")
            self.publish_sensor()  # phản hồi ngay
        except Exception as e:
            print(f"[{self.node_id}] CMD error: {e}")

    def generate_sensor_data(self) -> dict:
        p = self.profile
        hour = datetime.now().hour
        # Nhiệt độ cao hơn ban ngày
        time_factor = 1.5 if 10 <= hour <= 16 else 0.5
        # PIR random, xác suất thấp
        pir = 1 if random.random() < 0.1 else 0

        return {
            "node_id":     self.node_id,
            "room":        p["room"],
            "temperature": round(p["temp_base"] + random.uniform(-1.5, 1.5) * time_factor, 1),
            "humidity":    round(min(99, max(20, p["humi_base"] + random.uniform(-5, 5))), 1),
            "light":       int(min(100, max(0, p["light_base"] + random.uniform(-10, 10)))),
            "pir":         pir,
            "relay1":      int(self.relay1),
            "relay2":      int(self.relay2),
            "timestamp":   int(time.time() * 1000),
            "real":        False  # đánh dấu node giả
        }

    def publish_sensor(self):
        if not self.connected: return
        data = self.generate_sensor_data()
        self.client.publish(
            f"smarthome/{self.node_id}/sensor",
            json.dumps(data)
        )

    def connect(self):
        try:
            self.client.connect_async(MQTT_HOST, MQTT_PORT, keepalive=60)
            self.client.loop_start()
        except Exception as e:
            print(f"[{self.node_id}] Connection error: {e}")

    def disconnect(self):
        self.client.loop_stop()
        self.client.disconnect()

# ==================== MAIN ====================
def main():
    print(f"🚀 Starting {NUM_NODES} fake nodes...")
    nodes = [FakeNode(i + 1) for i in range(NUM_NODES)]

    # Kết nối từng batch để tránh flood broker
    BATCH = 10
    for i in range(0, NUM_NODES, BATCH):
        batch = nodes[i:i+BATCH]
        for node in batch:
            node.connect()
        print(f"  ✅ Connected batch {i//BATCH + 1}/{(NUM_NODES+BATCH-1)//BATCH}")
        time.sleep(2)  # delay giữa các batch

    print(f"✅ All nodes connecting... waiting 5s for handshake")
    time.sleep(5)

    connected = sum(1 for n in nodes if n.connected)
    print(f"📊 {connected}/{NUM_NODES} nodes connected")
    print(f"📡 Publishing every {PUBLISH_INTERVAL}s... (Ctrl+C to stop)\n")

    try:
        while True:
            t0 = time.time()
            count = 0
            for node in nodes:
                if node.connected:
                    node.publish_sensor()
                    count += 1
            elapsed = time.time() - t0
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Published {count} nodes in {elapsed:.2f}s")
            time.sleep(max(0, PUBLISH_INTERVAL - elapsed))
    except KeyboardInterrupt:
        print("\n🛑 Stopping...")
        for node in nodes:
            node.disconnect()
        print("✅ Done!")

if __name__ == "__main__":
    main()
