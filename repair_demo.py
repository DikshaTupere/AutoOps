
from pathlib import Path
import subprocess
import sys
import difflib
import shutil

BASE = Path(__file__).parent
SOURCE = BASE / "calculator.py"
BACKUP = BASE / "calculator.py.bak"


def run_tests():
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests", "-q"],
        cwd=BASE,
        capture_output=True,
        text=True
    )
    print(result.stdout)
    return result.returncode


def generate_patch():
    original = SOURCE.read_text(encoding="utf-8")

    old_line = "return a - b"
    new_line = "return a + b"

    if old_line not in original:
        print("No supported repair pattern found.")
        return None, None

    repaired = original.replace(old_line, new_line, 1)

    patch = difflib.unified_diff(
        original.splitlines(True),
        repaired.splitlines(True),
        fromfile="calculator.py (original)",
        tofile="calculator.py (proposed)"
    )

    return repaired, "".join(patch)


def main():
    print("\n===== AUTOOPS REPAIR ENGINE =====")

    print("\n[1] Checking current tests...")
    if run_tests() == 0:
        print("All tests already pass. No repair needed.")
        return

    print("\n[2] Generating proposed repair...")
    repaired, patch = generate_patch()

    if repaired is None:
        return

    print("\n[3] Proposed patch:")
    print(patch)

    approval = input(
        "\nDo you approve this repair? (yes/no): "
    ).strip().lower()

    if approval != "yes":
        print("Repair rejected. Original code unchanged.")
        return

    print("\n[4] Saving original code backup...")
    shutil.copy2(SOURCE, BACKUP)

    SOURCE.write_text(repaired, encoding="utf-8")

    print("\n[5] Verifying repaired code...")
    if run_tests() == 0:
        print("\nSUCCESS: All tests passed!")
        print("Repair verified and approved.")
    else:
        print("\nVerification failed. Restoring original code.")
        shutil.copy2(BACKUP, SOURCE)
        print("Original code restored.")


if __name__ == "__main__":
    main()
