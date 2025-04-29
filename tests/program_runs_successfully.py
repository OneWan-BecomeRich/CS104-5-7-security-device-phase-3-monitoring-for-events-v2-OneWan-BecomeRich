
import pytest
from common_setup import run_test

def test_program_runs_successfully():
    run_test("Program runs successfully", "The program should output: `Someone has pressed the alert button!` when a the button is clicked", "The program doesn't output `Someone has pressed the alert button!` when a the button is clicked")

if __name__ == '__main__':
    pytest.main()