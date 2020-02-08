/*
 * Portable HEPA Air Filtration Monitor
 * Arduino firmware for sensor reading and motor control
 * 
 * Author: Excel Espina
 * Date: February 2020
 * Class: Senior Design, Dr. Martinez
 * 
 * Reads BME280 temp/humidity/pressure and MPX5010DP differential pressure.
 * Controls DC motor via ESC. Sends data to Raspberry Pi over serial.
 * 
 * Libraries needed:
 * - Adafruit BME280 (v2.0.1)
 * - Adafruit Unified Sensor
 * - Adafruit BusIO
 * - Servo (built-in)
 */

#include <Wire.h>
#include <Adafruit_Sensor.h>
#include <Adafruit_BME280.h>
#include <Servo.h>

#define BME_ADDR        0x76
#define ESC_PIN         9
#define PRESSURE_PIN    A0
#define LED_PIN         13
#define BAUD_RATE       9600
#define ESC_MIN         1000
#define ESC_MAX         2000
#define ESC_NEUTRAL     1500
#define READ_DELAY      500
#define AIR_DENSITY     1.225

Adafruit_BME280 bme;
Servo esc;

int motor_speed = 0;
bool bme_ok = false;
unsigned long lastReading = 0;
String inputString = "";

void setup() {
  Serial.begin(BAUD_RATE);
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);
  
  Wire.begin();
  if (!bme.begin(BME_ADDR)) {
    Serial.println("ERROR: BME280 not found at 0x76!");
    // retry once
    delay(1000);
    if (!bme.begin(BME_ADDR)) {
      Serial.println("ERROR: BME280 still not found, continuing without it...");
      bme_ok = false;
    } else {
      bme_ok = true;
    }
  } else {
    bme_ok = true;
  }
  
  esc.attach(ESC_PIN);
  esc.writeMicroseconds(ESC_NEUTRAL);
  
  digitalWrite(LED_PIN, HIGH);
  delay(1000);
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

  int rawReading = analogRead(PRESSURE_PIN);
  float voltage = rawReading * (5.0 / 1023.0);
  float pressure_kPa = (voltage / 5.0 - 0.04) / 0.18;
  
  if (pressure_kPa < 0.0) {
    pressure_kPa = 0.0;
  }
  
  // Calculate airflow using Bernoulli's equation
  float diffPressurePa = pressure_kPa * 1000.0;
  float airflow_velocity = 0.0;
  if (diffPressurePa > 0.0) {
    airflow_velocity = sqrt(2.0 * diffPressurePa / AIR_DENSITY);
  }
  
  checkSerialCommands();
  
  Serial.print(tempReading);
  Serial.print(",");
  Serial.print(humReading);
  Serial.print(",");
  Serial.print(pressure_val);
  Serial.print(",");
  Serial.print(pressure_kPa);
  Serial.print(",");
  Serial.println(airflow_velocity);
  
  delay(READ_DELAY);
}

void checkSerialCommands() {
  while (Serial.available()) {
    char inChar = (char)Serial.read();
    inputString += inChar;
    if (inChar == '\n') {
      if (inputString.startsWith("MOTOR:")) {
        String valueStr = inputString.substring(6);
        valueStr.trim();
        int newSpeed = valueStr.toInt();
        if (newSpeed < 0) newSpeed = 0;
        if (newSpeed > 100) newSpeed = 100;
        motor_speed = newSpeed;
        int esc_val = map(motor_speed, 0, 100, ESC_MIN, ESC_MAX);
        esc.writeMicroseconds(esc_val);
      }
      inputString = "";
    }
  }
}
