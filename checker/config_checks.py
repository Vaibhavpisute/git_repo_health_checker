import os
import subprocess

# these are patterns that should be in every .gitignore
# I made this list based on common files that should not be committed
COMMON_PATTERNS = [
    "__pycache__", "*.pyc", ".env", "node_modules",
    "*.log", ".DS_Store", "venv", ".venv", "dist", "build"
]


def check_gitignore(repo_path):

    path = os.path.join(repo_path, ".gitignore")

    # check if file exists
    if not os.path.exists(path):
        return {
            "check": ".gitignore",
            "status": "FAIL",
            "message": ".gitignore file is not found in the repo.",
            "suggestion": "Create a .gitignore file. You can use https://gitignore.io to generate one."
        }

    # read the file and check which patterns are missing
    with open(path, "r", errors="ignore") as f:
        content = f.read()

    missing = [p for p in COMMON_PATTERNS if p not in content]

    if missing:
        return {
            "check": ".gitignore",
            "status": "WARN",
            "message": f".gitignore is there but missing some patterns: {', '.join(missing[:5])}",
            "suggestion": "Add these missing patterns so unwanted files do not get committed."
        }

    return {
        "check": ".gitignore",
        "status": "PASS",
        "message": ".gitignore looks good."
    }


def check_readme(repo_path):

    # readme file can have different names, check all common ones
    for name in ["README.md", "README.txt", "README.rst", "README"]:
        if os.path.exists(os.path.join(repo_path, name)):
            return {
                "check": "README",
                "status": "PASS",
                "message": f"Found {name}."
            }

    return {
        "check": "README",
        "status": "FAIL",
        "message": "No README file found.",
        "suggestion": "Add a README.md that explains what your project does and how to run it."
    }


def check_git_user_config(repo_path):

    results = []

    # check both user.name and user.email
    for key in ["user.name", "user.email"]:
        out = subprocess.run(
            ["git", "config", key],
            cwd=repo_path,
            capture_output=True,
            text=True
        )
        value = out.stdout.strip()

        if value:
            results.append({
                "check": f"git {key}",
                "status": "PASS",
                "message": f"{key} = '{value}'"
            })
        else:
            results.append({
                "check": f"git {key}",
                "status": "WARN",
                "message": f"{key} is not set.",
                "suggestion": f"Run this command: git config --global {key} 'your value'"
            })

    return results


def check_env_committed(repo_path):

    # git ls-files checks if a file is being tracked by git
    result = subprocess.run(
        ["git", "ls-files", "--error-unmatch", ".env"],
        cwd=repo_path,
        capture_output=True,
        text=True
    )

    # returncode 0 means the file is tracked - this is a problem
    if result.returncode == 0:
        return {
            "check": ".env in git",
            "status": "FAIL",
            "message": ".env file is saved in git. This can expose your passwords and API keys!",
            "suggestion": "Run: git rm --cached .env  and then add .env to your .gitignore"
        }

    return {
        "check": ".env in git",
        "status": "PASS",
        "message": ".env is not tracked by git."
    }


def run_all_checks(repo_path):
    issues = []
    issues.append(check_gitignore(repo_path))
    issues.append(check_readme(repo_path))
    issues.extend(check_git_user_config(repo_path))
    issues.append(check_env_committed(repo_path))
    return issues
