import argparse
import json
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from checker.report import generate_report


def print_report(report):

    if not report["is_git_repo"]:
        print(f"\nError: '{report['repo_path']}' is not a git repository.")
        print("Run 'git init' to make it a git repo first.")
        return

    score = report["score"]
    label = report["health_label"]

    print("\n" + "="*55)
    print("       GIT REPO HEALTH CHECKER")
    print("="*55)

    print(f"\nRepo    : {report['repo_path']}")
    print(f"Branch  : {report['active_branch'] or 'N/A'}")
    print(f"Commits : {report['total_commits'] if report['total_commits'] is not None else 'N/A'}")

    # draw a simple progress bar using # symbols
    filled = int((score / 100) * 30)
    bar = "#" * filled + "-" * (30 - filled)
    print(f"\nHealth Score: [{bar}] {score}/100")
    print(f"Status      : {label}")

    print("\n--- Config Checks ---")
    for issue in report["config_issues"]:
        # [OK] = pass, [!!] = warning, [XX] = fail
        icon = {"PASS": "[OK]", "WARN": "[!!]", "FAIL": "[XX]"}.get(issue["status"], "[??]")
        print(f"  {icon} {issue['check']}: {issue['message']}")
        if issue.get("suggestion"):
            print(f"       Fix: {issue['suggestion']}")

    print("\n--- Large Files ---")
    if not report["large_files"]:
        print("  No large files found.")
    else:
        print(f"  Found {len(report['large_files'])} large file(s):")
        for f in report["large_files"]:
            print(f"    {f.path}  ({f.size_mb} MB)")
        print("  Tip: Add these to .gitignore or look into Git LFS.")

    print("\n--- Stale Branches ---")
    if not report["stale_branches"]:
        print("  No stale branches found.")
    else:
        print(f"  Found {len(report['stale_branches'])} stale branch(es):")
        for b in report["stale_branches"]:
            age = f"{b.days_since_commit} days old" if b.days_since_commit else "unknown age"
            merged = " (already merged)" if b.is_merged else ""
            print(f"    {b.name} - {age}{merged}")
        print("  Tip: Delete with: git branch -d <branch-name>")

    print("\n" + "="*55 + "\n")


def main():
    parser = argparse.ArgumentParser(description="Check the health of a git repository")
    parser.add_argument("repo", nargs="?", default=".", help="path to the repo folder (default is current folder)")
    parser.add_argument("--threshold", type=float, default=1.0, help="file size in MB to consider large (default 1.0)")
    parser.add_argument("--stale-days", type=int, default=30, help="how many days without commits to flag a branch (default 30)")
    parser.add_argument("--json", action="store_true", help="show output as JSON")
    args = parser.parse_args()

    repo_path = os.path.abspath(args.repo)

    if not os.path.isdir(repo_path):
        print(f"Error: '{repo_path}' folder does not exist.")
        sys.exit(1)

    print(f"Scanning {repo_path}...")

    report = generate_report(
        repo_path=repo_path,
        large_file_threshold_mb=args.threshold,
        stale_days=args.stale_days
    )

    if args.json:
        output = {
            "repo_path": report["repo_path"],
            "is_git_repo": report["is_git_repo"],
            "score": report.get("score"),
            "health_label": report.get("health_label"),
            "active_branch": report.get("active_branch"),
            "total_commits": report.get("total_commits"),
            "large_files": [
                {"path": f.path, "size_mb": f.size_mb}
                for f in report.get("large_files", [])
            ],
            "stale_branches": [
                {"name": b.name, "days_since_commit": b.days_since_commit, "is_merged": b.is_merged}
                for b in report.get("stale_branches", [])
            ],
            "config_issues": report.get("config_issues", [])
        }
        print(json.dumps(output, indent=2))
    else:
        print_report(report)

    # if score is less than 80 we exit with code 1
    # this is useful when running in CI/CD pipelines
    sys.exit(0 if report.get("score", 0) >= 80 else 1)


if __name__ == "__main__":
    main()
