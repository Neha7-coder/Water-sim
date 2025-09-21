from flask import Flask, jsonify
from flask_cors import CORS
import random, datetime, csv, os

app = Flask(__name__)
CORS(app)

# --- CONFIGURATION ---
TANK_CAPACITY = 100
START_LEVEL = 20
MAX_HISTORY = 200
CSV_FILE = "readings.csv"

water_level = START_LEVEL
readings = []

# Create CSV file if not exists
if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "water_level", "capacity", "percent", "status", "alert", "inflow", "outflow", "temperature"])

# --- SIMULATION FUNCTION ---
def make_reading():
    global water_level, readings

    inflow, outflow = 0, 0

    # Random water behavior
    r = random.random()
    if r < 0.5:  # inflow
        inflow = random.randint(5, 15)
        water_level += inflow
    elif r < 0.85:  # normal outflow
        outflow = random.randint(3, 10)
        water_level -= outflow
    else:  # sudden drop / leak
        outflow = random.randint(10, 25)
        water_level -= outflow

    # Clamp water level
    water_level = max(0, min(water_level, TANK_CAPACITY))

    # Calculate percentage
    percent = round((water_level / TANK_CAPACITY) * 100, 1)

    # Determine alert and status
    alert = None
    prev = readings[-1]["water_level"] if readings else None
    if water_level == TANK_CAPACITY:
        alert = "⚠️ Overflow detected!"
        status = "Overflow"
    elif prev is not None and prev - water_level > 8:
        alert = "💧 Sudden drop / possible leakage!"
        status = "Leakage"
    elif water_level < 10:
        alert = "⚠️ Low water level!"
        status = "Low"
    else:
        status = "Safe"

    # Optional: simulated water temperature
    temperature = round(random.uniform(18, 28), 1)  # in Celsius

    ts = datetime.datetime.utcnow().isoformat() + "Z"
    rec = {
        "timestamp": ts,
        "water_level": water_level,
        "capacity": TANK_CAPACITY,
        "percent": percent,
        "status": status,
        "alert": alert,
        "inflow": inflow,
        "outflow": outflow,
        "temperature": temperature
    }

    readings.append(rec)
    if len(readings) > MAX_HISTORY:
        readings.pop(0)

    # Append to CSV
    try:
        with open(CSV_FILE, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([ts, water_level, TANK_CAPACITY, percent, status, alert or "", inflow, outflow, temperature])
    except Exception as e:
        print(f"Error writing to CSV: {e}")

    return rec

# --- ROUTES ---
@app.route("/data")
def data():
    try:
        return jsonify(make_reading())
    except Exception as e:
        # Return empty valid JSON if something fails
        return jsonify({
            "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
            "water_level": None,
            "capacity": TANK_CAPACITY,
            "percent": None,
            "status": "Error",
            "alert": f"Backend error: {str(e)}",
            "inflow": None,
            "outflow": None,
            "temperature": None
        })

@app.route("/history")
def history():
    try:
        return jsonify(readings)
    except Exception as e:
        return jsonify([])

@app.route("/")
def index():
    # Return a simple message for root access
    return jsonify({"message": "Welcome to WaterSim Backend. Use /data or /history endpoints."})

# --- MAIN ---
if __name__ == "__main__":
    app.run(debug=True, port=5000)
