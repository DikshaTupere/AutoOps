
import subprocess
import json
from pathlib import Path
from datetime import datetime

PROJECT = Path(__file__).parent
OUTPUT = PROJECT / "outputs"
OUTPUT.mkdir(exist_ok=True)


def run_git(command):
    result = subprocess.run(
        ["git"] + command,
        cwd=PROJECT,
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        return "Not available"

    return result.stdout.strip()


def collect_git_evidence():

    evidence = {
        "timestamp": datetime.now().isoformat(),
        "branch": run_git(["branch", "--show-current"]),
        "latest_commit": run_git(["rev-parse", "HEAD"]),
        "latest_commit_message": run_git(
            ["log", "-1", "--pretty=%s"]
        ),
        "modified_files": run_git(
            ["diff", "--name-only"]
        ).splitlines(),
        "untracked_files": run_git(
            ["ls-files", "--others", "--exclude-standard"]
        ).splitlines(),
        "staged_files": run_git(
            ["diff", "--cached", "--name-only"]
        ).splitlines(),
        "working_tree_status": run_git(["status", "--short"])
    }

    report_path = OUTPUT / "git_evidence.json"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(evidence, file, indent=4)

    print("\n===== AUTOOPS GIT EVIDENCE =====")
    print("Branch:", evidence["branch"])
    print("Latest commit:", evidence["latest_commit"])
    print("Commit message:", evidence["latest_commit_message"])
    print("Modified files:", evidence["modified_files"])
    print("Untracked files:", evidence["untracked_files"])
    print("Staged files:", evidence["staged_files"])
    print("Report saved:", report_path)


if __name__ == "__main__":
    collect_git_evidence()
