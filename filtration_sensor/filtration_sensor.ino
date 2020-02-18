/*
 * Portable HEPA Air Filtration Monitor
 * Arduino firmware for sensor reading and motor control
 * 
 * Author: Excel Espina
 * Date: March 2020
 * Class: Senior Design, Dr. Martinez
 * 
 * Reads BME280 temp/humidity/pressure and MPX5010DP differential pressure.
 * Controls DC motor via ESC. Sends data to Raspberry Pi over serial.
 * 
 * Libraries needed:
 * - Adafruit BME280 (v2.0.1)
 * - Adafruit Unified Sensor (~1.0.3)  
 * - Adafruit BusIO (~1.0.4)
 * - Servo (built-in)
 */

#include <Wire.h>
#include <Adafruit_Sensor.h>
#include <Adafruit_BME280.h>
#include <Servo.h>

// Pin definitions
#define BME_ADDR        0x76
#define ESC_PIN         9
#define PRESSURE_PIN    A0
#define LED_PIN         13

// Constants
#define BAUD_RATE       9600
#define ESC_MIN         1000
#define ESC_MAX         2000
#define ESC_NEUTRAL     1500
#define NUM_CAL_SAMPLES 10
#define READ_DELAY      500

// Air density at sea level (kg/m^3)
#define AIR_DENSITY     1.225

// Global objects
Adafruit_BME280 bme;
Servo esc;

// Calibration offsets
float temp_offset = 0.0;
float hum_offset = 0.0;
float press_offset = 0.0;

// State variables
int motor_speed = 0;  // 0-100 percent
bool bme_ok = false;
unsigned long lastReading = 0;

// String buffer for incoming serial
String inputString = "";

void setup() {
  // Start serial
  Serial.begin(BAUD_RATE);
  
  // LED pin
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);
  
  // Initialize BME280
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
  
  // Attach ESC
  esc.attach(ESC_PIN);
  esc.writeMicroseconds(ESC_NEUTRAL);
  
  // Run calibration
  calibrateSensors();
  
  // Blink LED 3 times to show calibration done
  for (int i = 0; i < 3; i++) {
    digitalWrite(LED_PIN, HIGH);
    delay(200);
    digitalWrite(LED_PIN, LOW);
    delay(200);
  }
  // Solid LED = ready
  digitalWrite(LED_PIN, HIGH);
  
  delay(1000);  // FIXME: this delay might be too long
}

void loop() {
  // Read BME280
  float tempReading = 0.0;
  float humReading = 0.0;
  float pressure_val = 0.0;
  
  if (bme_ok) {
    tempReading = bme.readTemperature() - temp_offset;
    humReading = bme.readHumidity() - hum_offset;
    pressure_val = bme.readPressure() / 100.0F - press_offset;  // Convert Pa to hPa
    // Serial.println("DEBUG: sensor reading failed");
  } else {
    tempReading = 0.0;
    humReading = 0.0;
    pressure_val = 0.0;
  }

  // Read MPX5010DP differential pressure sensor
  int rawReading = analogRead(PRESSURE_PIN);
  float voltage = rawReading * (5.0 / 1023.0);
  // MPX5010DP transfer function (solving for P from Vout)
  // Vout = Vs * (0.09 * P + 0.04) => P = (Vout/Vs - 0.04) / slope
  float pressure_kPa = (voltage / 5.0 - 0.04) / 0.18;
  
  // TODO: add overflow protection for pressure reading
  if (pressure_kPa < 0.0) {
    pressure_kPa = 0.0;
  }
  
  // Calculate airflow velocity using Bernoulli's equation
  // v = sqrt(2 * dP / rho) where dP is in Pa
  float diffPressurePa = pressure_kPa * 1000.0;
  float airflow_velocity = 0.0;
  if (diffPressurePa > 0.0) {
    airflow_velocity = sqrt(2.0 * diffPressurePa / AIR_DENSITY);
  }
  
  // Check for serial commands from Pi
  checkSerialCommands();
  
  // Send data over serial (comma separated)
  Serial.print(tempReading);
  Serial.print(",");
  Serial.print(humReading);
  Serial.print(",");
  Serial.print(pressure_val);
  Serial.print(",");
  Serial.print(pressure_kPa);
  Serial.print(",");
  Serial.println(airflow_velocity);

  /*
  // Old approach - was taking too many readings and averaging
  // caused the loop to run way too slow
  float sum = 0.0;
  for (int j = 0; j < 20; j++) {
    sum += analogRead(PRESSURE_PIN);
    delay(10);
  }
  float avgVoltage = (sum / 20.0) * (5.0 / 1023.0);
  pressure_kPa = (avgVoltage / 5.0 - 0.04) / 0.18;
  */
  
  delay(READ_DELAY);
}

void calibrateSensors() {
  float tempSum = 0.0;
  float humSum = 0.0;
  float pressSum = 0.0;
  
  // Take baseline readings
  for (int i = 0; i < NUM_CAL_SAMPLES; i++) {
    if (bme_ok) {
      tempSum += bme.readTemperature();
      humSum += bme.readHumidity();
      pressSum += bme.readPressure() / 100.0F;
    }
    delay(100);
  }
  
  // Store offsets (we want relative readings during operation)
  if (bme_ok) {
    temp_offset = tempSum / NUM_CAL_SAMPLES;
    hum_offset = humSum / NUM_CAL_SAMPLES;
    press_offset = pressSum / NUM_CAL_SAMPLES;
  }
  
  //Serial.println("Calibration complete");
  //Serial.print("Temp offset: ");
  //Serial.println(temp_offset);
}

void checkSerialCommands() {
  while (Serial.available()) {
    char inChar = (char)Serial.read();
    inputString += inChar;
    
    // Check for newline = complete command
    if (inChar == '\n') {
      // Parse MOTOR:<value> command
      if (inputString.startsWith("MOTOR:")) {
        String valueStr = inputString.substring(6);
        valueStr.trim();
        int newSpeed = valueStr.toInt();
        
        // Clamp to 0-100 range
        if (newSpeed < 0) newSpeed = 0;
        if (newSpeed > 100) newSpeed = 100;
        
        motor_speed = newSpeed;
        
        // Map 0-100 to ESC range 1000-2000 microseconds
        int esc_val = map(motor_speed, 0, 100, ESC_MIN, ESC_MAX);
        esc.writeMicroseconds(esc_val);
        
        // Serial.println("DEBUG: motor set");
      }
      
      // Clear the string for next command
      inputString = "";
    }
  }
}
