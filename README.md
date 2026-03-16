# Git Repo Health Checker

This is a Python project that checks a git repository and shows what problems it has. It checks things like big files, old branches, missing .gitignore file, and more. At the end it gives a score out of 100.

I made this project because I wanted to learn how git works from inside Python. I used subprocess module to run git commands from Python code.

---

## What this project does

- finds files that are too big (more than 1 MB by default)
- finds branches that have no new commits for a long time
- checks if .gitignore file is there or not
- checks if README file is there or not
- checks if .env file is accidentally saved in git (this is a security problem)
- checks if git username and email is set

all these checks give a final score from 0 to 100

---

## How to run

you need Python 3.8 and git installed on your computer

step 1 - clone the project
```
git clone https://github.com/Vaibhavpisute/git_repo_health_checker.git
cd git_repo_health_checker
```

step 2 - create virtual environment (not required but good practice)
```
python -m venv venv
source venv/bin/activate
```
on windows use this instead
```
venv\Scripts\activate
```

step 3 - install requirements
```
pip install -r requirements.txt
```

step 4 - run the tool
```
python main.py .
```

this will scan the current folder. you can also give any other repo path
```
python main.py /path/to/any/repo
```

other options
```
python main.py . --threshold 0.5       # flag files bigger than 0.5 MB
python main.py . --stale-days 14       # flag branches older than 14 days
python main.py . --json                # print output in json format
```

---

## Output example

```
Scanning /home/vaibhav/my-project...

=======================================================
       GIT REPO HEALTH CHECKER
=======================================================

Repo    : /home/vaibhav/my-project
Branch  : main
Commits : 23

Health Score: [####################----------] 65/100
Status      : NEEDS ATTENTION

--- Config Checks ---
  [OK] .gitignore: .gitignore looks good.
  [OK] README: Found README.md.
  [OK] git user.name: user.name = 'Vaibhav'
  [OK] git user.email: user.email = 'v@email.com'
  [XX] .env in git: .env is committed to git. Your secrets might be exposed!
       Fix: Run: git rm --cached .env  then add .env to your .gitignore

--- Large Files ---
  Found 1 large file(s):
    data/sample.csv  (3.2 MB)
  Tip: Add these to .gitignore or look into Git LFS.

--- Stale Branches ---
  No stale branches found.

=======================================================
```

---

## Folder structure

```
git_repo_health_checker/
├── checker/
│   ├── __init__.py
│   ├── large_files.py       # code to find big files
│   ├── stale_branches.py    # code to find old branches
│   ├── config_checks.py     # code to check .gitignore, README, .env etc
│   └── report.py            # combines all checks and calculates score
├── tests/
│   └── test_checker.py      # test cases
├── main.py                  # main file, run this
├── requirements.txt
└── .gitignore
```

---

## How score works

score starts at 100 and goes down for each problem found

| problem | points lost |
|---|---|
| each big file | -10 (maximum -30) |
| each stale branch | -5 (maximum -20) |
| missing .gitignore or .env exposed | -15 |
| small warnings like missing patterns | -5 |

| score | meaning |
|---|---|
| 80 to 100 | HEALTHY |
| 50 to 79 | NEEDS ATTENTION |
| 0 to 49 | UNHEALTHY |

---

## How to run tests

```
pytest tests/ -v
```

---

## Libraries used

- subprocess - to run git commands
- os - to read files and folders
- argparse - to take input from command line
- pytest - for testing

no extra libraries needed to just run the project, only pytest is needed for testing

---

## Things I want to add later

- check for hardcoded passwords in code files
- support for scanning github repos directly
- save report as html file
