/*
 * Portable HEPA Air Filtration Monitor
 * Arduino firmware for sensor reading
 * 
 * Author: Excel Espina
 * Date: January 2020
 * Class: Senior Design, Dr. Martinez
 * 
 * Reads BME280 temp/humidity/pressure and sends to Pi over serial.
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
#define BAUD_RATE 9600
#define READ_DELAY 500

Adafruit_BME280 bme;
bool bme_ok = false;
unsigned long lastReading = 0;

void setup() {
  Serial.begin(BAUD_RATE);
  Wire.begin();
  
  if (!bme.begin(BME_ADDR)) {
    Serial.println("ERROR: BME280 not found!");
    bme_ok = false;
  } else {
    bme_ok = true;
  }
}

void loop() {
  if (bme_ok) {
    float temp = bme.readTemperature();
    float hum = bme.readHumidity();
    float pres = bme.readPressure() / 100.0F;
    
    Serial.print(temp);
    Serial.print(",");
    Serial.print(hum);
    Serial.print(",");
    Serial.println(pres);
  }
  delay(READ_DELAY);
}
