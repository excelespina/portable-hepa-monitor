# Portable HEPA Air Filtration Monitor

A Raspberry Pi + Arduino project that monitors HEPA filter efficiency by tracking
differential pressure across the filter in real time. Basically what this does is
read sensors connected to an Arduino, log the data, and display it on a web dashboard
you can access from any browser on your local network.

This was my semester project for Dr. Martinez's Senior Design class. The idea came from
a conversation about air quality monitoring in HVAC systems, and I thought it would be
cool to build something portable that could tell you when your filter needs replacing.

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

See [docs/wiring_notes.md](docs/wiring_notes.md) for the full pin connection table.
Quick reference: BME280 is on I2C (address 0x76), pressure sensor on A0, ESC on pin 9.

## software Setup

Install Python dependencies on the Raspberry Pi:

```
sudo pip3 install -r requirements.txt
```

Upload `filtration_sensor/filtration_sensor.ino` to the Arduino using the Arduino IDE.
You'll need these libraries installed in the Arduino IDE:
- Adafruit BME280 (v2.0.1)
- Adafruit Unified Sensor
- Adafruit BusIO
- Servo (built-in)

Then run the Flask app:

```
python3 app.py
```

## Usage

Open a browser and go to `http://<pi-ip>:5000` (replace with your Pi's IP address).
The dashboard updates every 2 seconds with new sensor readings. You can also control
the motor speed from the dashboard.

The dashboard shows:
- Current temperature and humidity
- Barometric pressure
- Differential pressure across the filter
- Estimated airflow velocity
- Motor speed control

## project structure

```
.
├── README.md                    # this file
├── BLOG_POST.md                 # writeup about the project
├── requirements.txt             # python dependencies
├── .gitignore
├── app.py                       # flask web server, main entry point
├── serial_reader.py             # reads sensor data from arduino over usb
├── data_logger.py               # logs readings to daily CSV files
├── motor_controller.py          # controls motor speed via ESC
├── generate_charts.py           # creates matplotlib charts from CSV data
├── filtration_sensor/
│   └── filtration_sensor.ino    # arduino firmware
├── templates/
│   ├── base.html                # base template with nav and footer
│   └── index.html               # dashboard with live sensor data
├── static/
│   ├── style.css                # css for the dashboard
│   ├── scripts.js               # javascript for polling updates
│   └── charts/                  # generated chart images (gitignored)
├── docs/
│   └── wiring_notes.md          # pin connections and wiring diagram
└── data/                        # CSV log files (gitignored)
```

## How it works

The Arduino reads the BME280 (temp, humidity, pressure) and MPX5010DP (differential
pressure) sensors every 500ms and sends the data over serial as comma-separated values.
The Raspberry Pi reads this serial stream in a background thread, logs it to CSV files,
and serves it through a Flask web app. Airflow velocity is calculated from differential
pressure using Bernoulli's equation: `v = sqrt(2 * dP / rho)`.

Motor speed is controlled by sending `MOTOR:<value>` commands from the Pi to the Arduino
over the same serial connection, where value is 0-100 percent.

## Acknowledgments

- Dr. Martinez for suggesting the project direction and helping with the pressure sensor
  selection
- University Sensor Lab for providing the BME280 breakout board and breadboard
- My lab partner who convinced me not to give up when the I2C wouldn't work

## License

MIT License - see LICENSE file
