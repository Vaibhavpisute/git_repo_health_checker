import subprocess
from datetime import datetime, timezone


# this class stores information about one stale branch
class StaleBranch:
    def __init__(self, name, last_commit_date, days_old, is_merged):
        self.name = name
        self.last_commit_date = last_commit_date
        self.days_since_commit = days_old
        self.is_merged = is_merged


def get_stale_branches(repo_path, stale_days=30):

    stale = []

    # run git command to get all branch names
    result = subprocess.run(
        ["git", "branch", "--format=%(refname:short)"],
        cwd=repo_path,
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        # if command failed, repo probably has no branches yet
        return []

    # make a list of branch names from the output
    branches = [b.strip() for b in result.stdout.strip().splitlines() if b.strip()]

    # get branches that are already merged into current branch
    merged_result = subprocess.run(
        ["git", "branch", "--merged", "HEAD", "--format=%(refname:short)"],
        cwd=repo_path,
        capture_output=True,
        text=True
    )
    merged_set = set(merged_result.stdout.strip().splitlines())

    now = datetime.now(timezone.utc)

    for branch in branches:

        # we never flag main or master as stale
        if branch in ("main", "master"):
            continue

        # get date of last commit on this branch
        date_result = subprocess.run(
            ["git", "log", "-1", "--format=%ci", branch],
            cwd=repo_path,
            capture_output=True,
            text=True
        )

        raw_date = date_result.stdout.strip()
        days_old = None

        if raw_date:
            try:
                last_date = datetime.fromisoformat(raw_date)
                if last_date.tzinfo is None:
                    last_date = last_date.replace(tzinfo=timezone.utc)
                # calculate how many days since last commit
                days_old = (now - last_date).days
            except ValueError:
                pass

        is_merged = branch in merged_set

        # branch is stale if it is old enough OR already merged
        if is_merged or (days_old is not None and days_old >= stale_days):
            stale.append(StaleBranch(
                name=branch,
                last_commit_date=raw_date or "unknown",
                days_old=days_old,
                is_merged=is_merged
            ))

    # sort so oldest branch comes first
    stale.sort(key=lambda b: b.days_since_commit or 0, reverse=True)
    return stale
