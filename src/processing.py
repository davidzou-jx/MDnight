import json
import os
from datetime import datetime as dt
from re import match

from dotenv import load_dotenv
from openai import OpenAI

from git_utils import *
from server import *


def get_edited(text: str, model: str):
    """
    Returns the edited version of the given text.
    """
    if text is None: return None
    # sets up the client and models depending on if config is doing testing or not
    if CLOUD_TESTING: load_dotenv()
    client = OpenAI(base_url=f"http://localhost:{SERVER_PORT}/v1" if not CLOUD_TESTING else TEST_ENDPOINT,
                    api_key="unnecessary" if not CLOUD_TESTING else os.getenv(TEST_KEY_NAME))
    model = model if not CLOUD_TESTING else TEST_MODEL
    response = client.chat.completions.create(model=model, messages=[
        {"role": "system", "content": PROMPT},
        {"role": "user", "content": text}])
    return str(response.choices[0].message.content)  # reasoning already in diff field


def process_vault(vault_name: str, model: str):
    """
    Goes through all changed files, gets the edited version, then writes back to vault.
    Also process editor's notes and makes before and after commits.
    """
    vault = Path(VAULTS[vault_name]["path"])
    # for reference when making commits
    changed = changed_files(vault)
    old = get_text(vault)
    # dont move before or else it breaks git diff
    make_commit(vault, COMMIT_STR + ": before edits at " + dt.now().strftime("%Y-%m-%d"), changed)
    reviews = {}
    for file in old:
        if file_excluded(vault_name, file):
            continue
        new = get_edited(old[file], model)
        with open(vault / file, "w") as f:
            f.write(new)
        reviews = populate_review(file, new, reviews)  # updates review with the file added
        print(file + " done")
        # no need for context reset, llama is stateless and manages memory itself
    with open(vault / REVIEW_FILE, "w") as f:
        json.dump(reviews, f, indent=4)
    make_commit(vault, COMMIT_STR + ": after edits at " + dt.now().strftime("%Y-%m-%d"), changed)


def process_all(model: str):
    """
    Starts and ends server, and processes all configured vaults.
    """
    if not CLOUD_TESTING: start_server(model)
    for vault_name in VAULTS:
        process_vault(vault_name, model)
    if not CLOUD_TESTING: end_server()


def process_indiv(vault_name: str, model: str):
    """
    Starts and ends server, and processes just the named vault.
    """
    if not CLOUD_TESTING: start_server(model)
    process_vault(vault_name, model)
    if not CLOUD_TESTING: end_server()


def get_notes(text: str):
    """
    Extracts and returns the notes from the given markdown text.
    """
    lines = text.split("\n")
    result = ""
    found = False
    for l in lines:
        if match(r">\s*\[!caution]", l):
            found = True
            continue
        if found:
            if l.startswith("> "):
                result += l[2:] + "\n"
            else:
                break
    if not found:
        return None
    else:
        return result


def populate_review(file_path: str, text: str, reviews: dict) -> dict[str, str]:
    """
    Returns the reviews dict with the notes from the given file added (if it has notes)
    """
    n = get_notes(text)
    if n is not None:
        reviews[file_path] = n
    return reviews


def file_excluded(vault_name: str, file: str):
    """
    Check if the given path is configured as excluded for the vault.
    """
    if "exclude" in VAULTS[vault_name]:
        exclusions = VAULTS[vault_name]["exclude"]
        for e in exclusions:
            if Path(file).is_relative_to(Path(e)):
                return True
    return False
