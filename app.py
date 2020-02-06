"""
app.py - Flask web dashboard for HEPA filtration monitor

Author: Excel Espina
Date: February 2020
Serves a web dashboard that displays live sensor data and controls the motor.
"""

from flask import Flask, render_template, jsonify, request
import threading
import time
import serial_reader
import data_logger
import motor_controller

app = Flask(__name__)

# Global sensor data (updated by background thread)
sensor_data = {
    "temp": 0.0,
    "humidity": 0.0,
    "pressure": 0.0,
    "diff_pressure": 0.0,
    "airflow": 0.0,
    "last_update": None,
}
data_lock = threading.Lock()
# FIXME: this is probably not thread safe

# shared serial connection
ser = None
ser_lock = threading.Lock()

READ_INTERVAL = 1


def read_sensor_loop():
    global ser, sensor_data

    print("read_sensor_loop started")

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
                sensor_data["diff_pressure"] = reading["diff_pressure"]
                sensor_data["airflow"] = reading.get("airflow", 0.0)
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
    # TODO: add websocket instead of polling
    with data_lock:
        data = dict(sensor_data)
    return jsonify(data)


@app.route("/motor", methods=["POST"])
def set_motor():
    global ser
    try:
        speed = int(request.form.get("speed", 0))
    except ValueError:
        speed = 0

    if ser is None:
        return jsonify({"status": "error", "message": "Serial not connected"}), 503

    if speed < 0:
        speed = 0
    elif speed > 100:
        speed = 100

    result = motor_controller.set_speed(ser, speed)
    print("Motor speed set to:", speed)
    return jsonify({"status": "ok", "speed": speed})


if __name__ == "__main__":
    sensor_thread = threading.Thread(target=read_sensor_loop, daemon=True)
    sensor_thread.start()
    print("Sensor thread started")
    print("Starting web server on http://0.0.0.0:5000")
    app.run(host="0.0.0.0", port=5000, debug=True)
