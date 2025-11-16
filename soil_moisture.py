# Basic MicroPython code for Raspberry Pi Pico
from machine import ADC
import time
from pcf8574 import *

# Configure the analog input pin for the soil moisture sensor
# Connect the sensor's signal pin to GP26
sensor_pin = ADC(26)

#Use GP2 for the LED
LED_PIN = 12           # GPIO pin where LED is connected
ON_STATE = 1           # led on state value
OFF_STATE = 0          # led off state value
SOIL_MOISTURE_THRESHOLD = 13000
READ_INTERVAL = 5
RELAY_PIN = PCF8574_PIN.RELAY1_PIN

# Initialize LED on specified pin as output
led = Pin(LED_PIN, Pin.OUT)

# Initialize Relay 1 on PCF8574 I/O expander
relay = PCF8574_PIN(RELAY_PIN, PCF8574_PIN.OUT)

# ===== VARIABLE INITIALIZATION =====
current_relay_state = False  # Track whether relay is currently ON or OFF

# --- Control led blink ---
def blink_led(led_state):
    """
    Toggle LED between ON/OFF states
    """
    led.value(led_state)     # Turn LED ON/OFF (send HIGH/LOW signal)
    
    # --- soil moisture sensor read handler ---
def read_soil_moisture():
    """
    Reads soil moisture from soil moisture sensor
    Returns: soil moisture or None if reading fails
    """
    try:
        soil_moisture = sensor_pin.read_u16()

        # Check if reading was successful
        if soil_moisture is None:
            print("Failed to read soil_moisture from sensor")
            return None

        # Round to 1 decimal place for readability
        soil_moisture = round(soil_moisture, 1)
        return soil_moisture

    except Exception as error:
        print(f"Sensor Error: {error}")
        return None

# --- relay control handler ---
def control_relay_based_on_soil_moisture(soil_moisture):
    """
    Controls relay based on soil_moisture reading
    Turns relay ON if soil_moisture > threshold, OFF if soil_moisture < threshold
    """
    global current_relay_state

    if soil_moisture < SOIL_MOISTURE_THRESHOLD:
        # soil moisture is BELOW threshold - activate irrigation
        if not current_relay_state:
            print(f"{soil_moisture} < {SOIL_MOISTURE_THRESHOLD}")
            print("ACTIVATING RELAY - Turning on water pump")
            relay.toggle()  # Turn relay ON
            current_relay_state = True

            # toogle led ON
            blink_led(ON_STATE)
    else:
       # soil moisture is ABOVE threshold - deactivate irrigation
        if not current_relay_state:
            print(f"{soil_moisture} > {SOIL_MOISTURE_THRESHOLD}")
            print("ACTIVATING RELAY - Turning off water pump")
            relay.toggle()  # Turn relay OFF
            current_relay_state = False


            # toogle led OFF
            blink_led(OFF_STATE)
            
 #Modify appearance of the output to the user on the shell           
def display_status(soil_moisture):
    """
    Displays current system status on serial monitor
    """
    print("\n" + "*"*40)
    print("SMART IRRIGATION SYSTEM")
    print("*"*40)

    if soil_moisture is not None:
        print(f"Current soil_moisture: {soil_moisture}")
        print(f"soil_moisture Threshold: {SOIL_MOISTURE_THRESHOLD}")

        # Show relay status with appropriate icon
        relay_status = "ON" if current_relay_state  else "OFF"
        print(f"Relay Status: {relay_status}")

        # Show current action needed
        if soil_moisture < SOIL_MOISTURE_THRESHOLD:
            print("Action: Irrigation required")
        else:
            print("Action: Soil Moisture Standard")
    else:
        print("No sensor data available")

    print("-"*40)
    
    

def main():
    """
    Main program execution - continuously monitors soil moisture and controls relay
    """
    print("Starting soil moisture sensor Controller")
    print(f"soil moisture threshold: {SOIL_MOISTURE_THRESHOLD}")
    print(f"Reading interval: {READ_INTERVAL} seconds")
    print("Relay will activate when soil moisture < threshold")
    print("Press Ctrl+C to stop the program\n")

    reading_count = 0

    # Main control loop
    while True:
        reading_count += 1
        print(f"\nReading #{reading_count}")

        # Read sensor data
        soil_moisture = read_soil_moisture()

        # If reading successful, control relay and display status
        if soil_moisture is not None:
            soil_moisture = round(sensor_pin.read_u16(), 1)  # Get soil moisture for display

            # Control relay based on soil moisture
            control_relay_based_on_soil_moisture(soil_moisture)

            # Display current system status
            display_status(soil_moisture)
        else:
            print("Retrying sensor reading...")

        # Wait before next reading
        sleep(READ_INTERVAL)


# ===== PROGRAM EXECUTION =====
if __name__ == "__main__":
    try:
        # Start with relay OFF
        print("Initializing system...")
        if current_relay_state:  # Ensure relay starts in OFF position
            relay.toggle()
            current_relay_state = False
        print("System initialized - Relay is OFF")

        main()

    except KeyboardInterrupt:
        print("\n\nProgram stopped by user")
        # Ensure relay is turned off when program exits
        if current_relay_state:
            relay.toggle()
            print("Relay turned OFF for safety")
        print("Goodbye!")

    except Exception as e:
       print(f"\nUnexpected error: {e}")
         #Safety: Ensure relay is off on error
       if current_relay_state:
            relay.toggle()
