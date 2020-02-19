# Wiring Notes - Portable HEPA Monitor

Quick reference for all the pin connections. If you're rebuilding this,
follow these exactly. I learned the hard way that I2C addresses matter.

## Arduino Pin Connections

| Pin | Component | Notes |
|-----|-----------|-------|
| A0  | MPX5010DP output | Differential pressure sensor (analog) |
| A4 (SDA) | BME280 SDA | I2C data line |
| A5 (SCL) | BME280 SCL | I2C clock line |
| D9  | ESC signal wire | Motor speed control via Servo library |
| D13 | Built-in LED | Status indicator (blinks during calibration, solid when running) |
| 5V  | BME280 VCC, MPX5010DP VCC | Power for both sensors |
| GND | Common ground | All components share ground |

~~Originally had the pressure sensor on A1, moved it to A0 because A1 was giving
weird fluctuating readings. Might have been a bad solder joint on the breadboard.~~

## Raspberry Pi to Arduino

- USB A to USB B cable (creates /dev/ttyACM0 on the Pi)
- Serial communication at 9600 baud
- The Arduino resets when the serial connection opens, so wait 2 seconds
  before reading data (this is handled in serial_reader.py)

## Power Notes

- Arduino is powered via USB from the Raspberry Pi
- Motor and ESC need their own separate power supply!! Do NOT try to power
  the motor from the Arduino 5V pin, it will brown out and reset the Arduino
  (ask me how I know)
- BME280 and MPX5010DP both run fine on 5V from the Arduino

## BME280 I2C Details

- Address: 0x76
- Some breakout boards use 0x77 instead, check yours before you spend an hour
  debugging like I did. Run an I2C scanner sketch if you're not sure.
- Uses Adafruit BME280 library (v2.0.1) + Adafruit Unified Sensor + Adafruit BusIO
- SDA goes to Arduino A4, SCL goes to Arduino A5

## MPX5010DP Differential Pressure Sensor

- Analog output: 0-5V, connects to Arduino A0
- Transfer function from the datasheet: Vout = Vs x (0.09 x P + 0.04)
- Solving for pressure: P = (Vout/Vs - 0.04) / slope
- Range: 0-10 kPa (that's plenty for measuring pressure across a HEPA filter)
- Has two ports - one goes upstream of the filter, one downstream

## ESC Wiring

- Signal wire (usually white or yellow) goes to Arduino pin 9
- ESC power wires go to the motor
- ESC ground goes to the common ground
- ESC needs its own power supply (separate battery or wall adapter)
- Calibrate the ESC before first use!! Send neutral signal (1500us) on power-up
- The motor WILL scream at full speed if you skip calibration. Don't skip it.

## Grounding

Everything needs to share a common ground. If the grounds aren't connected
together, you'll get random noise on your sensor readings. I spent a whole
afternoon chasing ghost readings before I figured this out.
