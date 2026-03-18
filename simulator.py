import requests
import time
import random

# Base URL of the Django API
BASE_URL = "http://localhost:8000/api/telemetry/"

def simulate_sensor(machine_id, base_temp):
    print(f"Starting simulation for {machine_id}...")
    temp = base_temp
    try:
        while True:
            # Simulate slight changes and occasional spikes
            # Trend slightly upwards to show RUL prediction in action
            temp += random.uniform(-0.2, 0.4) 
            vibration = random.uniform(0.1, 0.4)
            
            # Reset if too high just for simulation infinite loop
            if temp > 110:
                temp = base_temp
                print(f"[{machine_id}] Resetting temperature for simulation.")

            # Occasional anomaly
            if random.random() > 0.98:
                temp += random.uniform(5, 10)
                vibration += random.uniform(0.5, 1.0)
                print(f"[{machine_id}] ANOMALY DETECTED!")

            data = {
                "machine_id": machine_id,
                "temperature": float(f"{temp:.2f}"),
                "vibration": float(f"{vibration:.3f}"),
                "pressure": float(f"{random.uniform(95, 105):.1f}")
            }
            
            try:
                response = requests.post(BASE_URL, json=data)
                if response.status_code == 201:
                    print(f"[{machine_id}] Sent: Temp={temp:.1f}C, Vib={vibration:.3f}")
                else:
                    print(f"[{machine_id}] Failed: {response.text}")
            except Exception as e:
                print(f"[{machine_id}] Connection Error. Is the Django server running?")
                
            time.sleep(5)
    except KeyboardInterrupt:
        print("Simulation stopped.")

if __name__ == "__main__":
    import sys
    mid = sys.argv[1] if len(sys.argv) > 1 else "M-101"
    btemp = float(sys.argv[2]) if len(sys.argv) > 2 else 75.0
    simulate_sensor(mid, btemp)
