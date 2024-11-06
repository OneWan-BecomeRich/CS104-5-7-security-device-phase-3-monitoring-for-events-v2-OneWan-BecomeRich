# *****************************************************************************
# *                                                                           *
# *   IMPORTANT: DO NOT MODIFY THIS FILE                                      *
# *                                                                           *
# *   This testing file is provided to help you check the functionality of    *
# *   your code and understand the requirements for this assignment.          *
# *                                                                           *
# *   Please review the tests carefully to understand what is expected, but   *
# *   DO NOT make any changes to this file. Modifying this file will          *
# *   interfere with the grading system, lead to incorrect results, and       *
# *   will be flagged as cheating.                                            *
# *                                                                           *
# *   Focus on writing your own code to meet the requirements outlined in the *
# *   tests.                                                                  *
# *                                                                           *
# *****************************************************************************


import unittest
from unittest.mock import MagicMock
import sys
import subprocess
from io import StringIO
import time
import tempfile
import os

# Create a mock version of the RPi.GPIO module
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
        pass  # Ignore warnings

    def setmode(self, mode):
        pass  # Set the mode (mocked)

    def setup(self, pin, mode, pull_up_down=None):
        self.pin_states[pin] = self.LOW  # Initialize the pin to LOW

    def input(self, pin):
        return self.pin_states.get(pin, self.LOW)

    def set_input_state(self, pin, state):
        self.pin_states[pin] = state

# Function to create a temporary Python script, run it, and delete it
def create_and_run_temp_script():
    # Read the original app.py content
    with open('app.py', 'r') as f:
        original_code = f.readlines()

    # Modify the content to replace RPi.GPIO with MockRPiGPIO
    modified_code = []
    for line in original_code:
        if 'import RPi.GPIO' in line:
            modified_code.append(
                '''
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
GPIO.set_input_state(7, GPIO.HIGH)
'''
            )
        else:
            modified_code.append(line)

    # Create a temporary file to write the modified content
    with tempfile.NamedTemporaryFile('w', delete=False, suffix=".py") as temp_file:
        temp_file.writelines(modified_code)
        temp_file_path = temp_file.name

    # Execute the temporary script using subprocess
    process = subprocess.Popen(["python", temp_file_path], text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    try:
        # Wait for 2 seconds
        time.sleep(2)
        # Terminate the process
        process.terminate()
        # Capture the output
        stdout, stderr = process.communicate()
    finally:
        # Delete the temporary file
        os.remove(temp_file_path)

    return stdout

class TestApp(unittest.TestCase):

    def test_gpio_input_high(self):
        # Capture the printed output
        captured_output = create_and_run_temp_script()
        # Check the output
        self.assertIn("Someone has pressed the alert button!", captured_output)

if __name__ == '__main__':
    unittest.main()
