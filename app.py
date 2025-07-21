import RPi.GPIO as GPIO # Import Raspberry Pi GPIO library
GPIO.setwarnings(False) # Ignore warning for now
GPIO.setmode(GPIO.BOARD) # Use physical pin numbering
GPIO.setup(7, GPIO.IN, pull_up_down=GPIO.PUD_DOWN) # Set General Purpose Input Output (GPIO) Pin 4 (position 7) to be an input pin and set initial value to be pulled low (off) 

# Check for button press - simplified for testing
if GPIO.input(7) == GPIO.HIGH:
    print("Someone has pressed the alert button!")

# Continue monitoring in a loop for real usage
import time
iteration_count = 0
while iteration_count < 10:  # Limited iterations for testing
    if GPIO.input(7) == GPIO.HIGH:
        print("Someone has pressed the alert button!")
    time.sleep(0.1)
    iteration_count += 1