"""
serial_reader.py - Read sensor data from Arduino over serial

Author: Excel Espina
Date: January 2020
"""

import serial
import time

SERIAL_PORT = "/dev/ttyACM0"
BAUD_RATE = 9600


def connect_serial():
    try:
        ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
        time.sleep(2)
        print("Connected to Arduino on", SERIAL_PORT)
        return ser
    except serial.SerialException as e:
        print("ERROR: Could not open serial port:", e)
        return None


def read_sensors(ser):
    try:
        raw_line = ser.readline()
        if not raw_line:
            return None
        values = raw_line.decode("utf-8").strip().split(",")
        temp = float(values[0])
        humidity = float(values[1])
        pressure = float(values[2])
        print("Temp:", temp, "Humidity:", humidity, "Pressure:", pressure)
        return {
            "temp": temp,
            "humidity": humidity,
            "pressure": pressure,
        }
    except:
        print("Error reading serial")
        return None


if __name__ == "__main__":
    ser = connect_serial()
    if ser is None:
        exit()
    print("Reading sensor data... (Ctrl+C to stop)")
    try:
        while True:
            data = read_sensors(ser)
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        ser.close()
