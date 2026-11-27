# ESP32 & ESP8266 Custom SmartHome PCB Hardware & 99-Node MQTTS Simulator

Custom Printed Circuit Board (PCB) hardware designs for **ESP32** and **ESP8266** SmartHome nodes (schematics, 2D layouts, 3D renders, and Bills of Materials), paired with a multi-threaded **99-Node Python MQTTS Simulator** (`node_001`–`node_099`) and a **Real-Time Web Dashboard**.

> Related course portfolio: [`https://github.com/chunguyenphuocloc/internet-of-things`](https://github.com/chunguyenphuocloc/internet-of-things)

## Repository Structure (`13` files)

| Directory / File | Description |
|---|---|
| [`src/simulator_99nodes.py`](src/simulator_99nodes.py) | Spawns 99 concurrent virtual ESP8266 clients (`node_001`..`node_099`) across 8 room profiles (`Living Room`, `Bedroom`, `Kitchen`, `Bathroom`, `Garden`, `Garage`, `Office`, `Storage`) over MQTTS (port `8883`), publishing JSON telemetry every 5 s to `smarthome/<node_id>/sensor` and subscribing to `smarthome/<node_id>/cmd` |
| [`src/smarthome_dashboard.html`](src/smarthome_dashboard.html) | Single-page web dashboard using `mqtt.min.js` over Secure WebSockets (WSS) to subscribe to `smarthome/+/sensor`, display live telemetry across all 99 simulated nodes plus `node_100` (physical node slot), and send `relay1`/`relay2` JSON commands |
| [`results/esp32/`](results/esp32/) | `Schematic_32.PNG`, `PCB_32.PNG`, and `3D_ESP32.PNG` renders for the custom ESP32 SmartHome board |
| [`results/esp8266/`](results/esp8266/) | `Schematic_8266.PNG`, `PCB_8266.PNG`, and `3D_ESP8266.PNG` renders for the custom ESP8266 SmartHome board |
| [`docs/BOM_32.xlsx`](docs/BOM_32.xlsx) | Bill of Materials (BOM) spreadsheet for the ESP32 SmartHome PCB |
| [`docs/BOM_8266.xlsx`](docs/BOM_8266.xlsx) | Bill of Materials (BOM) spreadsheet for the ESP8266 SmartHome PCB |
| [`.env.example`](.env.example), [`.gitignore`](.gitignore) | Environment variable template (`MQTT_HOST`, `MQTT_PORT=8883`, `MQTT_USER`, `MQTT_PASS`) and Git ignore rules |

## Custom Hardware Designs

### 1. ESP32 SmartHome Controller Node ([`docs/BOM_32.xlsx`](docs/BOM_32.xlsx))

| Schematic Diagram | 2D PCB Layout | 3D PCB Render |
|---|---|---|
| ![ESP32 Schematic](results/esp32/Schematic_32.PNG) | ![ESP32 2D PCB](results/esp32/PCB_32.PNG) | ![ESP32 3D Render](results/esp32/3D_ESP32.PNG) |

### 2. ESP8266 SmartHome Node ([`docs/BOM_8266.xlsx`](docs/BOM_8266.xlsx))

| Schematic Diagram | 2D PCB Layout | 3D PCB Render |
|---|---|---|
| ![ESP8266 Schematic](results/esp8266/Schematic_8266.PNG) | ![ESP8266 2D PCB](results/esp8266/PCB_8266.PNG) | ![ESP8266 3D Render](results/esp8266/3D_ESP8266.PNG) |

## How to Run the 99-Node Simulator & Dashboard

1. Copy [`.env.example`](.env.example) to `.env` (or export environment variables `MQTT_HOST`, `MQTT_USER`, `MQTT_PASS`):
   ```bash
   cp .env.example .env
   ```
2. Run the 99-node simulator (`connects in batches of 20 nodes` and publishes `{node_id, room, temperature, humidity, light, pir, relay1, relay2, timestamp, real: false}` every 5 seconds):
   ```bash
   python src/simulator_99nodes.py
   ```
3. Open [`src/smarthome_dashboard.html`](src/smarthome_dashboard.html) in a browser and configure your broker WSS URL, username, and password to monitor `node_001`–`node_099` (and `node_100`).

## My Contribution

TODO
