import os
import subprocess
import tempfile
import pytest

from checker.large_files import find_large_files
from checker.config_checks import check_gitignore, check_readme, check_env_committed
from checker.report import generate_report, is_git_repo


def make_git_repo():
    tmpdir = tempfile.mkdtemp()
    subprocess.run(["git", "init"], cwd=tmpdir, capture_output=True)
    subprocess.run(["git", "config", "user.email", "test@test.com"], cwd=tmpdir, capture_output=True)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=tmpdir, capture_output=True)
    return tmpdir


def test_is_git_repo_with_git_folder(tmp_path):
    os.makedirs(tmp_path / ".git")
    assert is_git_repo(str(tmp_path)) is True

def test_is_git_repo_without_git_folder(tmp_path):
    assert is_git_repo(str(tmp_path)) is False

def test_large_file_is_detected(tmp_path):
    big = tmp_path / "bigfile.bin"
    big.write_bytes(b"a" * (2 * 1024 * 1024))
    results = find_large_files(str(tmp_path), threshold_mb=1.0)
    assert any(f.path == "bigfile.bin" for f in results)

def test_small_file_not_detected(tmp_path):
    small = tmp_path / "small.txt"
    small.write_text("just some text")
    results = find_large_files(str(tmp_path), threshold_mb=1.0)
    assert len(results) == 0

def test_git_folder_is_skipped(tmp_path):
    git_dir = tmp_path / ".git"
    git_dir.mkdir()
    (git_dir / "somefile").write_bytes(b"x" * (5 * 1024 * 1024))
    results = find_large_files(str(tmp_path), threshold_mb=1.0)
    assert len(results) == 0

def test_missing_gitignore(tmp_path):
    result = check_gitignore(str(tmp_path))
    assert result["status"] == "FAIL"

def test_good_gitignore(tmp_path):
    (tmp_path / ".gitignore").write_text(
        "__pycache__\n*.pyc\n.env\nnode_modules\n*.log\n.DS_Store\nvenv\n.venv\ndist\nbuild\n"
    )
    result = check_gitignore(str(tmp_path))
    assert result["status"] == "PASS"

def test_partial_gitignore(tmp_path):
    (tmp_path / ".gitignore").write_text("*.log\n")
    result = check_gitignore(str(tmp_path))
    assert result["status"] == "WARN"

def test_readme_found(tmp_path):
    (tmp_path / "README.md").write_text("# hello")
    result = check_readme(str(tmp_path))
    assert result["status"] == "PASS"

def test_readme_missing(tmp_path):
    result = check_readme(str(tmp_path))
    assert result["status"] == "FAIL"

def test_report_on_non_git_dir(tmp_path):
    report = generate_report(str(tmp_path))
    assert report["is_git_repo"] is False

def test_report_on_git_repo():
    repo = make_git_repo()
    report = generate_report(repo)
    assert report["is_git_repo"] is True

def test_score_is_valid_range():
    repo = make_git_repo()
    report = generate_report(repo)
    assert 0 <= report["score"] <= 100

def test_readme_and_gitignore_both_pass():
    repo = make_git_repo()
    with open(os.path.join(repo, "README.md"), "w") as f:
        f.write("# Test")
    with open(os.path.join(repo, ".gitignore"), "w") as f:
        f.write("__pycache__\n*.pyc\n.env\nnode_modules\n*.log\n.DS_Store\nvenv\n.venv\ndist\nbuild\n")
    report = generate_report(repo)
    passed = [i for i in report["config_issues"] if i["check"] in (".gitignore", "README") and i["status"] == "PASS"]
    assert len(passed) == 2
