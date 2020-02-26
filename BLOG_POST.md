# My Semester Project: Smart HEPA Filter Monitor

So this is the writeup for my senior design project. How I built a portable air filtration monitor using a Raspberry Pi and an Arduino. Fair warning, I'm writing this at 11pm on a Thursday and I've had a lot of coffee.

## Why This Project

The short version is that Dr. Martinez suggested I look into air quality monitoring. I've always been interested in HVAC stuff (my dad does commercial HVAC work) and when we were brainstorming ideas, monitoring a HEPA filter's performance came up. The concept is simple: as a filter gets clogged, the pressure drop increases and airflow decreases. If you can measure that differential pressure, you can tell when your filter needs replacing without just guessing based on time.

I wanted something portable, not just a bench prototype with wires everywhere. Something you could carry to different rooms and check your air filter.

## The Hardware

Here's what I ended up using:

- **Raspberry Pi 3B+** - Runs the Python code, hosts the web dashboard, stores the data.
- **Arduino Uno** - Handles real-time sensor reading and motor control.
- **BME280** - Temperature, humidity, and barometric pressure over I2C.
- **MPX5010DP** - Differential pressure sensor with two ports.
- **DC motor + ESC** - Pulls air through the filter.

The wiring story deserves its own paragraph. I spent an ENTIRE Saturday on the I2C connection. The BME280 can use address 0x76 or 0x77 depending on the breakout board. Mine was on 0x76 but I was trying 0x77 because some random tutorial said so.

## The Software Journey

I'm actually pretty proud of how the software evolved. It started really simple. First it was just the Arduino reading sensors and printing values to the serial monitor. Then I wrote a Python script that reads from the Arduino over USB serial.

Next I added CSV logging. Each day gets its own file, every reading gets timestamped.

Then came the Flask dashboard. My first time using Flask and I was honestly surprised how easy it is. The app runs on the Pi and serves a webpage that shows all the sensor readings in real time. I used XMLHttpRequest to poll the server every 2 seconds.

Motor control was the last major feature. The Pi sends commands over serial to the Arduino, which sets the ESC speed. I used threading in Python for the first time here.

## Challenges

**Serial connection dropping** - This was the worst one. The serial connection would randomly disconnect.

**ESC calibration** - The first time I sent a speed command to the ESC, the motor went to FULL SPEED and screamed. Scared the absolute daylights out of me.

## What I Learned

Tons. Way more than I expected from a one-semester project. Serial communication, Python threading, HVAC concepts, Flask web framework.

## Future Improvements

If I had more time I'd switch from CSV to SQLite, make better charts, and maybe use WebSocket instead of polling.
