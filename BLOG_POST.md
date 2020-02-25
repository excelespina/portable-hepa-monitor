# My Semester Project: Smart HEPA Filter Monitor

So this is the writeup for my senior design project. How I built a portable air filtration monitor using a Raspberry Pi and an Arduino.

## Why This Project

The short version is that Dr. Martinez suggested I look into air quality monitoring. I've always been interested in HVAC stuff (my dad does commercial HVAC work) and when we were brainstorming ideas, monitoring a HEPA filter's performance came up. The concept is simple: as a filter gets clogged, the pressure drop increases and airflow decreases.

## The Hardware

- **Raspberry Pi 3B+** - Runs the Python code, hosts the web dashboard
- **Arduino Uno** - Handles real-time sensor reading
- **BME280** - Temperature, humidity, and pressure over I2C
- **MPX5010DP** - Differential pressure sensor

## What I Learned So Far

Serial communication between Arduino and Raspberry Pi was the main thing. Getting the comma-separated format right took a few tries. I2C addresses are confusing - spent way too long debugging why the BME280 wouldn't respond.

Still working on getting everything polished for the presentation.
