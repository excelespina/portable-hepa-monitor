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
import generate_charts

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

# Airflow alert threshold (m/s)
AIRFLOW_THRESHOLD = 0.5

# how many seconds between sensor reads
READ_INTERVAL = 1


def read_sensor_loop():
    """Background thread that reads sensor data continuously."""
    global ser, sensor_data

    print("read_sensor_loop started")

    while True:
        # connect if not connected
        if ser is None:
            print("Connecting to serial...")
            ser = serial_reader.connect_serial()

        if ser is None:
            print("Failed to connect, retrying in 5 seconds...")
            time.sleep(5)
            continue

        # read sensor data
        reading = serial_reader.read_sensors(ser)

        if reading is not None:
            # update global data
            with data_lock:
                sensor_data["temp"] = reading["temp"]
                sensor_data["humidity"] = reading["humidity"]
                sensor_data["pressure"] = reading["pressure"]
                sensor_data["diff_pressure"] = reading["diff_pressure"]
                sensor_data["airflow"] = reading["airflow"]
                sensor_data["last_update"] = time.strftime("%Y-%m-%d %H:%M:%S")

            # log to csv
            data_logger.log_reading(reading)

            # check airflow threshold
            if sensor_data["airflow"] < AIRFLOW_THRESHOLD:
                print(
                    "WARNING: Low airflow detected! {:.2f} m/s".format(
                        sensor_data["airflow"]
                    )
                )
        else:
            print("No reading, serial might be disconnected")
            # try to reconnect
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
    """Main dashboard page."""
    # print("DEBUG: route hit", request.args)
    with data_lock:
        data = dict(sensor_data)
    return render_template("index.html", **data)


@app.route("/data")
def get_data():
    """Return sensor data as JSON for AJAX polling."""
    # TODO: add websocket instead of polling
    with data_lock:
        data = dict(sensor_data)
    return jsonify(data)


@app.route("/charts/")
def charts():
    """Generate and display sensor charts."""
    chart_files = generate_charts.generate_all_charts()
    chart_images = []
    for path in chart_files:
        if "static/" in path:
            url = "/" + path.split("static/")[-1]
            chart_images.append("/static/" + url)
    return render_template("charts.html", charts=chart_images)


@app.route("/motor", methods=["POST"])
def set_motor():
    """Set motor speed from web form."""
    global ser
    try:
        speed = int(request.form.get("speed", 0))
    except ValueError:
        speed = 0

    if ser is None:
        return jsonify({"status": "error", "message": "Serial not connected"}), 503

    # clamp speed
    if speed < 0:
        speed = 0
    elif speed > 100:
        speed = 100

    result = motor_controller.set_speed(ser, speed)
    print("Motor speed set to:", speed)
    return jsonify({"status": "ok", "speed": speed})


@app.route("/status")
def status():
    """Simple status endpoint to check if the server is running."""
    return jsonify({"status": "running", "serial_connected": ser is not None})


# def old_motor_route():
#     # was using GET before i learned about POST
#     speed = request.args.get('speed', 0)
#     motor_controller.set_speed(ser, int(speed))
#     return redirect('/')
#     pass


# def test_route():
#     # testing something
#     return "hello world"


if __name__ == "__main__":
    # start background sensor reading thread
    sensor_thread = threading.Thread(target=read_sensor_loop, daemon=True)
    sensor_thread.start()
    print("Sensor thread started")
    print("Starting web server on http://0.0.0.0:5000")

    # run web server
    # 0.0.0.0 so i can access from my laptop
    app.run(host="0.0.0.0", port=5000, debug=True)
