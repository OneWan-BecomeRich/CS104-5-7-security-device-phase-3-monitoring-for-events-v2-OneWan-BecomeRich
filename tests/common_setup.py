import subprocess
import requests
import json
import socket
import os
import platform
import sqlite3
import time
import tempfile
import sys
sys.path.append('..')
from central_setup.central_setup import (
    execute_logic,
    check_internet_connection,
    run_program,
    run_single_test,  # this function is called by the test files that import it from this file: common_setup.py
)

program_name = 'app.py'

def run_test(test_name, test_description, error_message):
    run_single_test(test_name, test_description, error_message, pre_test_setup)

def create_and_run_temp_script():
    try:
        app_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'app.py'))
        # Read the original app.py content
        with open(app_path, 'r') as f:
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
        process = subprocess.Popen(["python3", "-u", temp_file_path], text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    except Exception as e:
        return f"Error: {e}"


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

def logic_output_test():
    try:
        """Test if the program detects button press correctly."""
    
    except(subprocess.CalledProcessError, FileNotFoundError) as e:
        return (f"Error running the test: {e}")
    except Exception as e:
        return (f"An unexpected error occurred: {e}")
    return create_and_run_temp_script()

def pre_test_setup(test_name=None):
    test_outputs = {}
    test_points_awarded = {}
    test_feedback = ""
    test_response_data = None

    # Set the specific test output
    test_outputs["output_test"] = logic_output_test()

    app_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'app.py'))
    autograding_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '.github', 'classroom', 'autograding.json'))
    test_app_path = os.path.abspath(os.path.join(os.path.dirname(__file__), 'test_app.py'))

    if check_internet_connection():
        try:
            try:
                with open(app_path, 'r') as f:
                    student_code = f.read()
            except FileNotFoundError:
                student_code = "File not found: app.py"
            with open(test_app_path, 'r') as f:
                pytest_code = f.read()
            with open(autograding_path, 'r') as f:
                autograding_config = json.load(f)

            # Pass the logic to the central_setup module
            test_outputs, test_points_awarded, test_feedback, test_response_data = execute_logic(
                test_name, test_outputs, student_code, pytest_code, autograding_config
            )

        except (requests.exceptions.RequestException, json.JSONDecodeError) as e:
            print(f"API call failed: {e}")
            print("Proceeding without API response. Run the test again with a working API to receive more user-friendly feedback.")

    return test_outputs, test_points_awarded, test_feedback, test_response_data