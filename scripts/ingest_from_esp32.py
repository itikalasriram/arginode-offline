import socket
import serial
import json
import requests
import time
import argparse
from datetime import datetime

# The address of your local offline server from Step 2
SERVER_URL = "http://localhost:8000/predict_crop"

def send_to_server(data):
    """Helper function to format data and POST it to the local FastAPI server."""
    try:
        # Ensure data types are correct and provide defaults if sensors fail
        payload = {
            "N": float(data.get('N', 0)),
            "P": float(data.get('P', 0)),
            "K": float(data.get('K', 0)),
            "pH": float(data.get('pH', 7.0)),
            "temperature": float(data.get('temperature', 25.0)),
            "humidity": float(data.get('humidity', 50.0)),
            "rainfall": float(data.get('rainfall', 0.0)),
            "latitude": float(data.get('latitude', 0.0)),
            "longitude": float(data.get('longitude', 0.0)),
            # Use a timestamped name if the ESP32 doesn't send a place name
            "place_name": data.get('place_name', f"Field_{int(time.time())}")
        }
        
        print(f"📤 Sending to server: {payload['place_name']}...")
        response = requests.post(SERVER_URL, json=payload, timeout=2)
        
        if response.status_code == 200:
            res_json = response.json()
            print(f"\n[✅ SUCCESS] {datetime.now().strftime('%H:%M:%S')}")
            print(f"   📍 Location: {res_json['place_name']}")
            print(f"   🌱 PREDICTED: {res_json['predicted_crop'].upper()} (Conf: {int(res_json['confidence']*100)}%)")
            print(f"   🧴 Fertilizer: {res_json['fertilizer']}")
            print("-" * 40)
        else:
            print(f"[❌ ERROR] Server responded with {response.status_code}")
            print(response.text)
            
    except requests.exceptions.ConnectionError:
        print("[⚠️ FAIL] Could not connect to local server.")
        print("👉 Is 'python -m server.main' running in another terminal?")
    except Exception as e:
        print(f"[⚠️ FAIL] Error processing data: {e}")

def run_udp_server(port=8080):
    """Mode 1: Wi-Fi. Listens for UDP packets on the specified port."""
    print(f"📡 Starting UDP listener on 0.0.0.0:{port}...")
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    # Bind to all available network interfaces
    sock.bind(('0.0.0.0', port))

    while True:
        # Wait for data (blocking)
        data, addr = sock.recvfrom(1024)
        try:
            decoded_data = data.decode('utf-8').strip()
            print(f"📥 Received UDP from {addr[0]}: {decoded_data}")
            # Expecting JSON format from ESP32
            json_data = json.loads(decoded_data)
            send_to_server(json_data)
        except json.JSONDecodeError:
            print(f"⚠️ Received invalid JSON from {addr[0]}: {decoded_data}")
        except Exception as e:
            print(f"⚠️ UDP Error: {e}")

def run_serial_listener(port, baud=115200):
    """Mode 2: USB. Listens for JSON lines over Serial connection."""
    print(f"🔌 Connecting to Serial {port} @ {baud}...")
    while True:
        try:
            with serial.Serial(port, baud, timeout=1) as ser:
                print("✅ Serial connected. Waiting for data...")
                while True:
                    if ser.in_waiting > 0:
                        try:
                            line = ser.readline().decode('utf-8').strip()
                            # Basic filter to only try parsing lines that look like JSON
                            if line.startswith('{') and line.endswith('}'):
                                print(f"📥 Serial Data: {line}")
                                json_data = json.loads(line)
                                send_to_server(json_data)
                        except UnicodeDecodeError:
                             # Ignore noise that sometimes happens on serial connection
                             pass
                        except json.JSONDecodeError:
                             print(f"⚠️ Invalid JSON received: {line}")
                    time.sleep(0.1) # Prevent CPU hogging
        except serial.SerialException:
            print(f"❌ connection lost. Retrying in 5 seconds...")
            time.sleep(5)

if __name__ == "__main__":
    # Setup command line arguments
    parser = argparse.ArgumentParser(description="Arginode Offline Ingestor")
    parser.add_argument('--mode', choices=['udp', 'serial'], required=True, help="Ingestion mode (udp or serial)")
    parser.add_argument('--port', help="UDP port (e.g., 8080) or Serial port (e.g., COM3, /dev/ttyUSB0)")
    parser.add_argument('--baud', type=int, default=115200, help="Baud rate for serial (default 115200)")

    args = parser.parse_args()

    if args.mode == 'udp':
        # Default to port 8080 if not specified
        udp_port = int(args.port) if args.port else 8080
        run_udp_server(udp_port)
    elif args.mode == 'serial':
        if not args.port:
             print("❌ Error: Serial mode requires --port argument (e.g., --port COM3)")
             exit(1)
        run_serial_listener(args.port, args.baud)