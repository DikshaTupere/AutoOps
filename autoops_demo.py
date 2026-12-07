
import subprocess
import sys
import json
import re
from pathlib import Path
from datetime import datetime

PROJECT_DIR = Path(__file__).parent
OUTPUT_DIR = PROJECT_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)


def run_tests():
    print("\n[1] Executing Python tests...")

    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests", "-q"],
        cwd=PROJECT_DIR,
        capture_output=True,
        text=True
    )

    logs = result.stdout + "\n" + result.stderr

    print(logs)

    return result.returncode, logs


def diagnose_failure(return_code, logs):
    print("\n[2] Analysing test results...")

    if return_code == 0:
        return {
            "status": "PASS",
            "category": "No failure detected",
            "diagnosis": "All tests passed."
        }

    if "AssertionError" in logs or "assert" in logs:
        category = "Possible source-code regression"
        diagnosis = (
            "An assertion failed. The actual output "
            "does not match the expected output."
        )
        suggestion = (
            "Inspect the function involved in the failed "
            "test and compare its output with the expected value."
        )

    elif "ModuleNotFoundError" in logs:
        category = "Environment or dependency failure"
        diagnosis = "A required Python module could not be found."
        suggestion = "Check whether the required package is installed."

    else:
        category = "Unknown failure"
        diagnosis = "The failure needs further investigation."
        suggestion = "Inspect the complete test logs."

    return {
        "status": "FAIL",
        "category": category,
        "diagnosis": diagnosis,
        "suggestion": suggestion
    }


def generate_report(return_code, logs, diagnosis):
    report = {
        "project": "AutoOps",
        "timestamp": datetime.now().isoformat(),
        "test_exit_code": return_code,
        "test_logs": logs,
        "diagnosis": diagnosis
    }

    report_path = OUTPUT_DIR / "diagnosis_report.json"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\n[3] Diagnosis Report")
    print("----------------------------")
    print("Status:", diagnosis["status"])
    print("Category:", diagnosis["category"])
    print("Diagnosis:", diagnosis["diagnosis"])

    if "suggestion" in diagnosis:
        print("Suggestion:", diagnosis["suggestion"])

    print("\nReport saved at:", report_path)


def main():
    print("===================================")
    print("       AUTOOPS DIAGNOSIS ENGINE")
    print("===================================")

    return_code, logs = run_tests()

    diagnosis = diagnose_failure(return_code, logs)

    generate_report(return_code, logs, diagnosis)


if __name__ == "__main__":
    main()
