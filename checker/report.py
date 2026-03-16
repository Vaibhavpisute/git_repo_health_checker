import os
import subprocess

from checker.large_files import find_large_files
from checker.stale_branches import get_stale_branches
from checker.config_checks import run_all_checks


def is_git_repo(path):
    # simplest way to check - just look for .git folder
    return os.path.exists(os.path.join(path, ".git"))


def get_active_branch(repo_path):
    result = subprocess.run(
        ["git", "rev-parse", "--abbrev-ref", "HEAD"],
        cwd=repo_path,
        capture_output=True,
        text=True
    )
    return result.stdout.strip() or None


def get_total_commits(repo_path):
    result = subprocess.run(
        ["git", "rev-list", "--count", "HEAD"],
        cwd=repo_path,
        capture_output=True,
        text=True
    )
    val = result.stdout.strip()
    # this command fails if there are no commits yet, so we check first
    return int(val) if val.isdigit() else None


def calculate_score(large_files, stale_branches, config_issues):

    score = 100

    # lose 10 points for each large file, but maximum 30 points total
    score -= min(len(large_files) * 10, 30)

    # lose 5 points for each stale branch, but maximum 20 points total
    score -= min(len(stale_branches) * 5, 20)

    # lose points for each config problem
    for issue in config_issues:
        if issue["status"] == "FAIL":
            score -= 15
        elif issue["status"] == "WARN":
            score -= 5

    # score cannot go below 0
    return max(score, 0)


def get_health_label(score):
    if score >= 80:
        return "HEALTHY"
    elif score >= 50:
        return "NEEDS ATTENTION"
    else:
        return "UNHEALTHY"


def generate_report(repo_path, large_file_threshold_mb=1.0, stale_days=30):

    repo_path = os.path.abspath(repo_path)

    # if it is not a git repo we return early
    if not is_git_repo(repo_path):
        return {
            "repo_path": repo_path,
            "is_git_repo": False
        }

    # run all the checks
    large_files = find_large_files(repo_path, threshold_mb=large_file_threshold_mb)
    stale_branches = get_stale_branches(repo_path, stale_days=stale_days)
    config_issues = run_all_checks(repo_path)

    score = calculate_score(large_files, stale_branches, config_issues)

    return {
        "repo_path": repo_path,
        "is_git_repo": True,
        "active_branch": get_active_branch(repo_path),
        "total_commits": get_total_commits(repo_path),
        "large_files": large_files,
        "stale_branches": stale_branches,
        "config_issues": config_issues,
        "score": score,
        "max_score": 100,
        "health_label": get_health_label(score)
    }
