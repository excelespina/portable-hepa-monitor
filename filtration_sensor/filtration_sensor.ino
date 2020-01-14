/*
 * Portable HEPA Air Filtration Monitor
 * Arduino firmware for sensor reading
 * 
 * Author: Excel Espina
 * Date: January 2020
 * Class: Senior Design, Dr. Martinez
 * 
 * Reads BME280 temp/humidity/pressure and MPX5010DP differential pressure.
 * Sends data to Raspberry Pi over serial.
 * 
 * Libraries needed:
 * - Adafruit BME280 (v2.0.1)
 * - Adafruit Unified Sensor
 * - Adafruit BusIO
 */

#include <Wire.h>
#include <Adafruit_Sensor.h>
#include <Adafruit_BME280.h>

#define BME_ADDR 0x76
#define PRESSURE_PIN A0
#define BAUD_RATE 9600
#define READ_DELAY 500

Adafruit_BME280 bme;
bool bme_ok = false;
unsigned long lastReading = 0;

void setup() {
  Serial.begin(BAUD_RATE);
  pinMode(PRESSURE_PIN, INPUT);
  Wire.begin();
  
  if (!bme.begin(BME_ADDR)) {
    Serial.println("ERROR: BME280 not found!");
    bme_ok = false;
  } else {
    bme_ok = true;
  }
}

void loop() {
  float tempReading = 0.0;
  float humReading = 0.0;
  float pressure_val = 0.0;
  
  if (bme_ok) {
    tempReading = bme.readTemperature();
    humReading = bme.readHumidity();
    pressure_val = bme.readPressure() / 100.0F;
  }

  // Read MPX5010DP differential pressure
  int rawReading = analogRead(PRESSURE_PIN);
  float voltage = rawReading * (5.0 / 1023.0);
  float pressure_kPa = (voltage / 5.0 - 0.04) / 0.18;
  
  if (pressure_kPa < 0.0) {
    pressure_kPa = 0.0;
  }
  
  Serial.print(tempReading);
  Serial.print(",");
  Serial.print(humReading);
  Serial.print(",");
  Serial.print(pressure_val);
  Serial.print(",");
  Serial.println(pressure_kPa);
  
  delay(READ_DELAY);
}
