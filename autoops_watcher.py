
import time
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).parent

# Directories that should not be monitored
EXCLUDED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    "outputs"
}


def get_python_files():
    files = []

    for file in PROJECT.rglob("*.py"):
        relative_parts = file.relative_to(PROJECT).parts

        if any(part in EXCLUDED_DIRS for part in relative_parts):
            continue

        files.append(file)

    return files


def get_file_states():
    states = {}

    for file in get_python_files():
        try:
            states[str(file)] = file.stat().st_mtime_ns
        except OSError:
            continue

    return states


def run_autoops():
    print("\n" + "=" * 55)
    print("       AUTOOPS CHANGE DETECTED")
    print("=" * 55)

    print("\nStarting complete AutoOps workflow...\n")

    result = subprocess.run(
        [sys.executable, "main.py"],
        cwd=PROJECT
    )

    if result.returncode == 0:
        print("\nAutoOps workflow completed successfully.")
    else:
        print("\nAutoOps workflow encountered an error.")

    print("\nMonitoring for the next change...")


def main():
    print("\n========================================")
    print("       AUTOOPS DYNAMIC WATCHER")
    print("========================================")

    print("\nMonitoring all Python files in:")
    print(PROJECT)

    print("\nExcluded directories:")
    for directory in sorted(EXCLUDED_DIRS):
        print("-", directory)

    previous_states = get_file_states()

    print(f"\nCurrently monitoring {len(previous_states)} Python files.")
    print("Save, create or modify a Python file to trigger AutoOps.")
    print("Press Ctrl + C to stop.\n")

    while True:
        time.sleep(1)

        current_states = get_file_states()

        if current_states != previous_states:
            time.sleep(1)

            current_states = get_file_states()

            if current_states != previous_states:
                changed_files = (
                    set(current_states) | set(previous_states)
                )

                changed_files = [
                    file for file in changed_files
                    if current_states.get(file) != previous_states.get(file)
                ]

                print("\n[AutoOps] Detected file changes:")

                for file in changed_files:
                    print("-", Path(file).relative_to(PROJECT))

                run_autoops()

                # Refresh the snapshot after the workflow
                previous_states = get_file_states()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nAutoOps dynamic watcher stopped.")
