"""
data_logger.py - Log sensor data to CSV files

Author: Excel Espina
Date: January 2020
"""

import csv
import os
from datetime import datetime

DATA_DIR = "data"


def ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)


def log_reading(data_dict):
    ensure_data_dir()
    filepath = os.path.join(
        DATA_DIR, "sensor_data_{}.csv".format(datetime.now().strftime("%Y%m%d"))
    )
    header = ["timestamp", "temp", "humidity", "pressure"]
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
                ]
            )
    except:
        print("ERROR: Failed to write to CSV file")
