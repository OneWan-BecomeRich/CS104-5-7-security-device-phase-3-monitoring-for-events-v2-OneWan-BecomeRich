#!/usr/bin/env python3

# Mock GPIO setup for testing
class MockRPiGPIO:
    BOARD = 'BOARD'
    IN = 'IN'
    OUT = 'OUT'
    HIGH = 1
    LOW = 0
    PUD_DOWN = 'PUD_DOWN'

    def __init__(self):
        self.pin_states = {}

    def setwarnings(self, state):
        pass

    def setmode(self, mode):
        pass

    def setup(self, pin, mode, pull_up_down=None):
        self.pin_states[pin] = self.HIGH  # fake out the sensor to show high for mock test

    def input(self, pin):
        return self.pin_states.get(pin, self.LOW)

    def set_input_state(self, pin, state):
        self.pin_states[pin] = state

# Assign mock to GPIO
GPIO = MockRPiGPIO()
GPIO.setwarnings(False) # Ignore warning for now
GPIO.setmode(GPIO.BOARD) # Use physical pin numbering
GPIO.setup(7, GPIO.IN, pull_up_down=GPIO.PUD_DOWN) # Set General Purpose Input Output (GPIO) Pin 4 (position 7) to be an input pin and set initial value to be pulled low (off) 

# For testing purposes, we'll limit the loop iterations
import time
max_iterations = 100  # Limit iterations for testing
iteration_count = 0

while iteration_count < max_iterations: # Run for a limited time to allow testing
    if GPIO.input(7) == GPIO.HIGH:
        print("Someone has pressed the alert button!")
        # For testing, we might want to break after detecting the button press
        # In a real application, you might want to continue monitoring
    time.sleep(0.01)  # Small delay to prevent excessive CPU usage
    iteration_count += 1

print("Test completed")
