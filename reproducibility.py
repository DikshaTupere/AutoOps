
import subprocess
import sys
import json
from pathlib import Path
from datetime import datetime

BASE = Path(__file__).parent
OUTPUT = BASE / "outputs"
OUTPUT.mkdir(exist_ok=True)


def run_tests():
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests", "-q"],
        cwd=BASE,
        capture_output=True,
        text=True
    )

    return result.returncode, result.stdout + result.stderr


def check_reproducibility(repeats=3):
    print("\n===== AUTOOPS REPRODUCIBILITY CHECKER =====")

    results = []

    for attempt in range(1, repeats + 1):
        print(f"\nRunning test attempt {attempt}...")

        exit_code, logs = run_tests()

        status = "PASS" if exit_code == 0 else "FAIL"
        results.append(status)

        print("Result:", status)

    passed = results.count("PASS")
    failed = results.count("FAIL")

    if passed == repeats:
        diagnosis = "All test runs passed."
        classification = "STABLE PASS"

    elif failed == repeats:
        diagnosis = "The failure occurred in every test run."
        classification = "REPRODUCIBLE FAILURE"

    else:
        diagnosis = (
            "Test outcomes changed between runs. "
            "Possible flaky or inconsistent behaviour."
        )
        classification = "INCONSISTENT FAILURE"

    report = {
        "timestamp": datetime.now().isoformat(),
        "total_runs": repeats,
        "results": results,
        "passed_runs": passed,
        "failed_runs": failed,
        "classification": classification,
        "diagnosis": diagnosis
    }

    report_path = OUTPUT / "reproducibility_report.json"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\n===== REPRODUCIBILITY RESULT =====")
    print("Results:", results)
    print("Classification:", classification)
    print("Diagnosis:", diagnosis)
    print("Report saved:", report_path)


if __name__ == "__main__":
    check_reproducibility()
