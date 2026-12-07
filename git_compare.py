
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
        print("Git error:", result.stderr)
        return None

    return result.stdout.strip()


def compare_commits():

    print("\n===== AUTOOPS GIT COMMIT COMPARISON =====")

    commits = run_git(["log", "--format=%h"])

    if not commits:
        print("No Git commits available.")
        return

    commit_list = commits.splitlines()

    if len(commit_list) < 2:
        print("At least two commits are required.")
        return

    newer = commit_list[0]
    older = commit_list[1]

    print("\nComparing commits:")
    print("Older commit:", older)
    print("Newer commit:", newer)

    changed_files = run_git([
        "diff", "--name-status", older, newer
    ])

    diff_summary = run_git([
        "diff", "--shortstat", older, newer
    ])

    full_diff = run_git([
        "diff", "--no-ext-diff", older, newer
    ])

    report = {
        "timestamp": datetime.now().isoformat(),
        "older_commit": older,
        "newer_commit": newer,
        "changed_files": changed_files.splitlines()
            if changed_files else [],
        "change_summary": diff_summary,
        "code_diff": full_diff
    }

    report_path = OUTPUT / "git_comparison_report.json"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\nChanged files:")
    print(changed_files or "No file changes")

    print("\nChange summary:")
    print(diff_summary or "No changes")

    print("\nFull code difference:")
    print(full_diff or "No differences")

    print("\nReport saved:", report_path)


if __name__ == "__main__":
    compare_commits()
