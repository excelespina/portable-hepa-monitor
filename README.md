# Portable HEPA Air Filtration Monitor

A Raspberry Pi + Arduino project that monitors HEPA filter efficiency by tracking
differential pressure across the filter in real time. Basically what this does is
read sensors connected to an Arduino, log the data, and display it on a web dashboard
you can access from any browser on your local network.

This was my semester project for Dr. Martinez's Senior Design class.

## hardware components

- Raspberry Pi 3B+ or 4
- Arduino Uno (or Nano)
- BME280 temperature/humidity/pressure sensor
- MPX5010DP differential pressure sensor
- DC motor with Electronic Speed Controller (ESC)
- HEPA filter and housing
- USB cable (Pi to Arduino)
- Jumper wires, breadboard

## Wiring

BME280 is on I2C (address 0x76), pressure sensor on A0, ESC on pin 9.
See docs/wiring_notes.md for full details.

## software Setup

Install Python dependencies on the Raspberry Pi:

```
sudo pip3 install -r requirements.txt
```

Upload `filtration_sensor/filtration_sensor.ino` to the Arduino using the Arduino IDE.

Then run the Flask app:

```
python3 app.py
```

## How it works

The Arduino reads sensors and sends data over serial as comma-separated values.
The Raspberry Pi reads this serial stream, logs it to CSV files,
and serves it through a Flask web app.
