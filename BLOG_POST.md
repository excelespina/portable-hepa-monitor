# My Semester Project: Smart HEPA Filter Monitor

So this is the writeup for my senior design project. How I built a portable air filtration monitor using a Raspberry Pi and an Arduino. Fair warning, I'm writing this at 11pm on a Thursday and I've had a lot of coffee.

## Why This Project

The short version is that Dr. Martinez suggested I look into air quality monitoring. I've always been interested in HVAC stuff (my dad does commercial HVAC work) and when we were brainstorming ideas, monitoring a HEPA filter's performance came up. The concept is simple: as a filter gets clogged, the pressure drop increases and airflow decreases. If you can measure that differential pressure, you can tell when your filter needs replacing without just guessing based on time.

I wanted something portable, not just a bench prototype with wires everywhere. Something you could carry to different rooms and check your air filter.

## The Hardware

Here's what I ended up using:

- **Raspberry Pi 3B+** - Runs the Python code, hosts the web dashboard, stores the data.
- **Arduino Uno** - Handles real-time sensor reading and motor control. Serial communication is way easier to debug than GPIO.
- **BME280** - Temperature, humidity, and barometric pressure over I2C. Standard sensor, lots of tutorials.
- **MPX5010DP** - Differential pressure sensor with two ports. One goes on each side of the HEPA filter. Outputs 0-5V analog.
- **DC motor + ESC** - Pulls air through the filter. The ESC lets me control motor speed from the Arduino.

The wiring story deserves its own paragraph. I spent an ENTIRE Saturday on the I2C connection. The BME280 can use address 0x76 or 0x77 depending on the breakout board. Mine was on 0x76 but I was trying 0x77 because some random tutorial said so. After an hour of "why isn't this working" and a lot of I2C scanner sketches, I figured it out. Classic. The MPX5010DP connects to analog pin A0, ESC signal wire goes to pin 9, and BME280 uses the standard I2C pins (A4 for SDA, A5 for SCL).

## The Software Journey

I'm actually pretty proud of how the software evolved. It started really simple.

First it was just the Arduino reading sensors and printing values to the serial monitor. Then I wrote a Python script (`serial_reader.py`) that reads from the Arduino over USB serial and prints the values to the terminal. That was probably a weekend's worth of work, getting the serial connection stable and parsing the comma-separated format correctly.

Next I added CSV logging. Each day gets its own file, every reading gets timestamped. I ran into a weird issue where CSV files would get corrupted if the program crashed mid-write. I never fully fixed that, just added a try/except and moved on.

Then came the big jump: the Flask dashboard. My first time using Flask and I was honestly surprised how easy it is. The app runs on the Pi and serves a webpage that shows all the sensor readings in real time. I used XMLHttpRequest to poll the server every 2 seconds and update the display. I know everyone uses fetch() now but the tutorial I found used XHR and it works fine, so I stuck with it.

The matplotlib saga deserves mention. When I first tried to generate charts on the Pi, everything crashed because there's no display. Turns out you have to call `matplotlib.use('Agg')` BEFORE importing pyplot. I spent way too long on that. There's even a commit in my git history that just says "why wont matplotlib save charts on pi" which... yeah, that was me at midnight.

Motor control was the last major feature. The Pi sends a command like `MOTOR:50` over serial to the Arduino, which sets the ESC speed. I used threading in Python for the first time here, with a Lock to make sure motor commands and sensor readings don't clash on the serial port. I'm still not 100% sure the threading is correct, but it hasn't broken yet.

## Challenges

Where do I even start.

**Serial connection dropping** - This was the worst one. The serial connection would randomly disconnect, usually when I was demoing it for someone. I added reconnection logic but it's still flaky sometimes. I think it has something to do with the USB cable length but I never proved that.

**Threading** - Never used threads in Python before this project. The concept makes sense but debugging race conditions is miserable. The FIXME comment in my motor controller is there for a reason.

**ESC calibration** - The first time I sent a speed command to the ESC, the motor went to FULL SPEED and screamed like a jet engine. Scared the absolute daylights out of me. Turns out the ESC wasn't calibrated and was interpreting my "50% speed" command as "maximum power." I now have a very healthy respect for ESC calibration procedures.

**CSV files getting huge** - After a few days of running, the CSV files would be megabytes large. I added the data directory to .gitignore but should probably implement rotation or switch to SQLite.

## What I Learned

Tons. Way more than I expected from a one-semester project.

Serial communication between Arduino and Raspberry Pi was the core skill. Baud rates, byte encoding, and designing a simple text-based protocol. The comma-separated format with a newline terminator seems obvious now but took me a few iterations.

Python threading basics. Daemon threads, Lock objects, shared state. I'm not an expert but I at least know what a race condition is now.

HVAC concepts. Differential pressure, airflow velocity, and how they relate through Bernoulli's equation. The formula is `v = sqrt(2 * dP / rho)` where dP is the pressure difference in Pascals and rho is air density (~1.225 kg/m^3 at sea level). When differential pressure across the filter increases, the filter is getting clogged and airflow is restricted. That's the whole point of the project.

Flask web framework. Routes, templates, background threads, serving JSON. Nothing too advanced but it works.

## Future Improvements

If I had more time (and the lab was still open), here's what I'd do:

- Switch from CSV to SQLite. CSV is fine for small datasets but it gets unwieldy fast.
- Better chart styling. My matplotlib charts look like... well, like default matplotlib.
- Maybe a mobile-friendly version of the dashboard. The CSS is pretty basic right now.
- WebSocket instead of polling. XMLHttpRequest every 2 seconds works but it's not elegant.
- Alert notifications when the filter needs replacing.

## Wrapping Up

With campus closing in March and everything going on with coronavirus, I had to wrap up sooner than planned. The lab shut down pretty suddenly and I couldn't get back in to do the final testing I wanted to do. Grateful I got the core functionality working before that happened, at least.

Overall I'm happy with how this turned out. The code isn't pretty and the dashboard looks like it was made by someone who just learned CSS (because it was), but it works. Sensor readings are accurate, motor control is responsive, and the data logging shows trends over time. Not bad for a semester's work.
