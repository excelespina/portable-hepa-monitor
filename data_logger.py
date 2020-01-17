"""
data_logger.py - Log sensor data to CSV files

Author: Excel Espina
Date: January 2020
Logs sensor readings to daily CSV files in the data/ directory.
"""

import csv
import os
from datetime import datetime

DATA_DIR = "data"
# TODO: maybe use sqlite instead of csv later


def ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)


# def log_to_file(data, filename='sensor_log.txt'):
#     # was going to use plain text but csv is better
#     pass


def log_reading(data_dict):
    ensure_data_dir()
    filepath = os.path.join(
        DATA_DIR, "sensor_data_{}.csv".format(datetime.now().strftime("%Y%m%d"))
    )
    header = ["timestamp", "temp", "humidity", "pressure", "diff_pressure", "airflow"]
    file_exists = os.path.isfile(filepath)
    timestamp = datetime.now().isoformat()
    try:
        with open(filepath, "a", newline="") as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(header)
            writer.writerow(
                [
                    timestamp,
                    data_dict.get("temp", ""),
                    data_dict.get("humidity", ""),
                    data_dict.get("pressure", ""),
                    data_dict.get("diff_pressure", ""),
                    data_dict.get("airflow", ""),
                ]
            )
    except:
        print("ERROR: Failed to write to CSV file")


def get_recent_readings(count=100):
    filepath = os.path.join(
        DATA_DIR, "sensor_data_{}.csv".format(datetime.now().strftime("%Y%m%d"))
    )
    if not os.path.isfile(filepath):
        return []
    readings = []
    try:
        with open(filepath, "r") as f:
            for row in list(csv.DictReader(f))[-count:]:
                readings.append(dict(row))
    except Exception:
        print("ERROR: Could not read CSV file")
    return readings


if __name__ == "__main__":
    # test with fake data
    fake_reading = {
        "temp": 23.5,
        "humidity": 45.2,
        "pressure": 1013.25,
        "diff_pressure": 12.34,
        "airflow": 0.85,
    }
    log_reading(fake_reading)
    print("Logged test reading. Check data/ directory.")
