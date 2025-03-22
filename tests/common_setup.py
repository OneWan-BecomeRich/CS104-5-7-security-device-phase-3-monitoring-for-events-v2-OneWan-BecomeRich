import subprocess
import requests
import json
import socket
import os
import platform
import sqlite3
import time
import tempfile

def check_internet_connection():
    """Check if there is an active internet connection."""
    try:
        # Try to connect to a known server (Google's public DNS server)
        socket.create_connection(("8.8.8.8", 53), timeout=5)
        return True
    except OSError:
        return False

def create_and_run_temp_script():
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

def pre_test_setup():
    test_points_awarded = {}
    test_feedback = {}
    test_response_data = None

    app_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'app.py'))
    autograding_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '.github', 'classroom', 'autograding.json'))
    test_app_path = os.path.abspath(os.path.join(os.path.dirname(__file__), 'test_app.py'))

    test_output = create_and_run_temp_script()

    if check_internet_connection():
        try:
            with open(app_path, 'r') as f:
                student_code = f.read()
            with open(test_app_path, 'r') as f:
                pytest_code = f.read()
            with open(autograding_path, 'r') as f:
                autograding_config = json.load(f)
                filtered_autograding_config = {"tests": [autograding_config["tests"][0]]}

            # Prepare the data for the POST request
            data = {
                "studentCode": student_code,
                "pytestCode": pytest_code,
                "autogradingConfig": json.dumps(filtered_autograding_config),
                "terminalOutputs": test_output
            }



            data_formatted = json.dumps(data, indent=4)

            # Send the POST request
            response = requests.post('https://autograding-api-next.vercel.app/api/autograde', json=data)
            response.raise_for_status()  # Raise an exception for HTTP errors

            # Parse the response
            test_response_data = response.json()

            # Store the points awarded for each test
            test_points_awarded.update({test['name']: test['pointsAwarded'] for test in test_response_data["tests"]})

        except (requests.exceptions.RequestException, json.JSONDecodeError) as e:
            print(f"API call failed: {e}")
            print("Proceeding without API response. Run the test again with a working API to receive more user-friendly feedback.")

    if check_internet_connection() and test_response_data:
        # Print the results in a well-formatted manner
        test_feedback = (
            "\nTest Results:\n"
            + "\n".join(
                [
                    f"Test Name: {test['name']}\nPoints Awarded: {test['pointsAwarded']}\nFeedback: {test['feedback']}\n"
                    for test in test_response_data["tests"]
                ]
            )
            + f"\nTotal Points Awarded: {test_response_data['totalPointsAwarded']}\n"
            + f"Total Points Possible: {test_response_data['totalPointsPossible'] + autograding_config["tests"][1]["points"]}\n"
            + "\nSpecific Code Feedback:\n"
            + "\n".join(
                [
                    f"{feedback['feedback']}\nRecommendation: {feedback['recommendation']}\n"
                    for feedback in test_response_data["specificCodeFeedback"]["code"]
                ]
            )
            + "\nGeneral Feedback:\n"
            + test_response_data["specificCodeFeedback"]["general"]
        )
    else:
        print("No active internet connection or API response. Run the test again with an active internet connection and a working API to receive more user-friendly feedback.")

    return test_output, test_points_awarded, test_feedback, test_response_data

def run_test(test_point_key, offline_feedback):
    test_output, test_points_awarded, test_feedback, test_response_data = pre_test_setup()

    autograding_path = os.path.abspath(
        os.path.join(os.path.dirname(__file__), '..', '.github', 'classroom', 'autograding.json'))
    # Load points from autograding.json
    with open(autograding_path, 'r') as f:
        autograding_config = json.load(f)

    # Find the points for the specific test
    test_config = autograding_config["tests"][0]
    expected_points = test_config["points"] if test_config else 0

    if check_internet_connection():
        assert test_points_awarded.get(test_point_key, 0) == expected_points, test_feedback
    else:
        assert offline_feedback in output.strip(), offline_feedback