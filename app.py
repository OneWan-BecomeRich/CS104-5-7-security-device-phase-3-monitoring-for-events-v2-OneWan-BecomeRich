import RPi.GPIO as GPIO # Import Raspberry Pi GPIO library
GPIO.setwarnings(False) # Ignore warning for now
GPIO.setmode(GPIO.BOARD) # Use physical pin numbering
GPIO.setup(7, GPIO.IN, pull_up_down=GPIO.PUD_DOWN) # Set General Purpose Input Output (GPIO) Pin 4 (position 7) to be an input pin and set initial value to be pulled low (off) 

import time

# Track the previous button state to detect button press (state change)
previous_state = GPIO.LOW
button_pressed = False

while True:
    current_state = GPIO.input(7)
    
    # Detect button press: transition from LOW to HIGH
    if current_state == GPIO.HIGH and previous_state == GPIO.LOW:
        print("Someone has pressed the alert button!")
        button_pressed = True
    
    # Update previous state for next iteration
    previous_state = current_state
    
    # Small delay to prevent excessive CPU usage and allow for proper button detection
    time.sleep(0.1)
    
    # For testing purposes, break after detecting button press once
    # Remove this condition for continuous monitoring on real hardware
    if button_pressed:
        break
        