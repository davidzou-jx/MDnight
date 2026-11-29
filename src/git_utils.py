from git import Repo

from consts import *


def changed_files(vault: Path) -> list[str]:
    """
    returns list of added/modified files since last run by looking at COMMIT_STR
    """
    repo = Repo(vault)
    commits = repo.iter_commits(MAIN_GIT_BRANCH)
    latest = None
    # finds the latest commit done by the program
    for commit in commits:
        if COMMIT_STR in str(commit.message):
            if (COMMIT_STR+": before edits") in str(commit.message):
                continue
            latest = commit
            break
    # to give more flexibility on the starting point for a vault,
    if latest is None: print("No commit found, manually create one containing " + COMMIT_STR)
    diffs = latest.diff(None, diff_filter="AMR")  # compares last run with current state
    file_paths = []
    for diff in diffs:
        path = diff.b_path
        if path.endswith(".md"):  # only handling markdown for now
            file_paths.append(path)
    return file_paths


def get_text(vault: Path) -> dict[str, str]:
    """
    returns a dict of file paths mapped to the text content
    """
    files = changed_files(vault)
    text = {}
    for file in files:
        with open(vault / file) as f:
            text[file] = f.read()
    return text


def make_commit(vault: Path, message: str, files: list) -> None:
    repo = Repo(vault)
    for file in files:
        repo.index.add(file)
    repo.index.commit(message)
