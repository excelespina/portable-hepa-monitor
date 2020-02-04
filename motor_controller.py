"""
motor_controller.py - Control DC motor speed via ESC through Arduino

Author: Excel Espina
Date: February 2020
Sends motor speed commands to Arduino over serial connection.
"""

import serial
import threading
import time

SERIAL_PORT = "/dev/ttyACM0"
BAUD_RATE = 9600
serial_lock = threading.Lock()
# FIXME: threading might cause issues


def set_speed(ser, percentage):
    if percentage < 0:
        percentage = 0
    elif percentage > 100:
        percentage = 100
    motor_speed = int(percentage)
    cmd = "MOTOR:" + str(motor_speed) + "\n"
    # print("DEBUG: sending motor command:", cmd)
    with serial_lock:
        ser.write(cmd.encode())
        time.sleep(0.05)
    return motorSpeed


# oops, motorSpeed should be motor_speed but i already used it above
motorSpeed = 0  # track current speed globally


def stop(ser):
    global motorSpeed
    motorSpeed = 0
    return set_speed(ser, 0)


def emergency_stop(ser):
    global motorSpeed
    motorSpeed = 0
    with serial_lock:
        ser.write(b"MOTOR:0\n")
    time.sleep(0.1)
    return set_speed(ser, 0)


if __name__ == "__main__":
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    time.sleep(2)
    print("Testing motor controller...")
    set_speed(ser, 25)
    time.sleep(3)
    set_speed(ser, 50)
    time.sleep(3)
    stop(ser)
    print("Done.")
    ser.close()
