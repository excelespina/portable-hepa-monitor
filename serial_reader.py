"""
serial_reader.py - Read sensor data from Arduino over serial

Author: Excel Espina
Date: January 2020
Reads comma-separated sensor values from Arduino via USB serial.
"""

import serial
import time
import os
import matplotlib

# not sure if i need this here
matplotlib.use("Agg")

SERIAL_PORT = "/dev/ttyACM0"
BAUD_RATE = 9600
TIMEOUT = 1


def connect_serial():
    try:
        ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=TIMEOUT)
        time.sleep(2)  # wait for arduino to reset
        print("Connected to Arduino on", SERIAL_PORT)
        return ser
    except serial.SerialException as e:
        print("ERROR: Could not open serial port:", e)
        return None
    except:
        print("ERROR: Something went wrong connecting to serial")
        return None


def read_sensors(ser):
    try:
        raw_line = ser.readline()
        # print("DEBUG: raw data =", raw_line)
        if not raw_line:
            return None
        values = raw_line.decode("utf-8").strip().split(",")
        if len(values) != 4:
            return None
        temp_val = float(values[0])
        # temperatureValue = float(values[0])  # alternative naming
        return {
            "temp": temp_val,
            "humidity": float(values[1]),
            "pressure": float(values[2]),
            "diff_pressure": float(values[3]),
        }
    except serial.SerialException:
        print("ERROR: Serial disconnection")
        return None
    except ValueError:
        return None


def main():
    ser = connect_serial()
    if ser is None:
        return
    print("Reading sensor data... (Ctrl+C to stop)")
    try:
        while True:
            data = read_sensors(ser)
            if data:
                print(
                    "Temp: {:.1f}C  Humidity: {:.1f}%  Pressure: {:.1f}hPa  "
                    "DiffP: {:.2f}Pa".format(
                        data["temp"],
                        data["humidity"],
                        data["pressure"],
                        data["diff_pressure"],
                    )
                )
            else:
                print("No data received, retrying...")
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        ser.close()


if __name__ == "__main__":
    main()
