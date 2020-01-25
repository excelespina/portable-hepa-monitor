"""
app.py - Flask web dashboard for HEPA filtration monitor

Author: Excel Espina
Date: January 2020
Serves a web dashboard that displays live sensor data.
"""

from flask import Flask, render_template, jsonify
import threading
import time
import serial_reader
import data_logger

app = Flask(__name__)

# Global sensor data
sensor_data = {
    "temp": 0.0,
    "humidity": 0.0,
    "pressure": 0.0,
    "diff_pressure": 0.0,
    "last_update": None,
}
data_lock = threading.Lock()

# shared serial connection
ser = None

READ_INTERVAL = 1


def read_sensor_loop():
    global ser, sensor_data

    while True:
        if ser is None:
            print("Connecting to serial...")
            ser = serial_reader.connect_serial()

        if ser is None:
            print("Failed to connect, retrying in 5 seconds...")
            time.sleep(5)
            continue

        reading = serial_reader.read_sensors(ser)

        if reading is not None:
            with data_lock:
                sensor_data["temp"] = reading["temp"]
                sensor_data["humidity"] = reading["humidity"]
                sensor_data["pressure"] = reading["pressure"]
                sensor_data["diff_pressure"] = reading.get("diff_pressure", 0.0)
                sensor_data["last_update"] = time.strftime("%Y-%m-%d %H:%M:%S")

            data_logger.log_reading(reading)
        else:
            print("No reading, serial might be disconnected")
            try:
                ser.close()
            except:
                pass
            ser = None
            time.sleep(2)
            continue

        time.sleep(READ_INTERVAL)


@app.route("/")
def index():
    with data_lock:
        data = dict(sensor_data)
    return render_template("index.html", **data)


@app.route("/data")
def get_data():
    with data_lock:
        data = dict(sensor_data)
    return jsonify(data)


if __name__ == "__main__":
    sensor_thread = threading.Thread(target=read_sensor_loop, daemon=True)
    sensor_thread.start()
    print("Sensor thread started")
    print("Starting web server on http://0.0.0.0:5000")
    app.run(host="0.0.0.0", port=5000, debug=True)
