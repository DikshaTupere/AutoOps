
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).parent


def run_module(filename):
    print("\n" + "=" * 55)
    print("AUTOOPS RUNNING:", filename)
    print("=" * 55)

    result = subprocess.run(
        [sys.executable, filename],
        cwd=PROJECT
    )

    if result.returncode != 0:
        print("\nERROR: Could not complete", filename)
        return False

    return True


def main():
    print("\n========================================")
    print("       AUTOOPS AUTOMATED WORKFLOW")
    print("========================================")

    steps = [
        "git_evidence.py",
        "autoops_demo.py",
        "reproducibility.py",
        "repair_demo.py",
        "autoops_demo.py",
        "reproducibility.py",
        "git_evidence.py"
    ]

    for step in steps:
        completed = run_module(step)

        if not completed:
            print("\nAUTOOPS workflow stopped due to an error.")
            return

    print("\n========================================")
    print("       AUTOOPS WORKFLOW COMPLETED")
    print("========================================")

    print("Check the outputs folder for reports.")


if __name__ == "__main__":
    main()
