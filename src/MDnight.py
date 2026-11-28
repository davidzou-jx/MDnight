import json
import sys
import textwrap

import typer

import processing
from consts import *

app = typer.Typer()


@app.command()
def process_all(model: str = typer.Option(DEFAULT_MODEL, "--model", "-m")) -> None:
    """
    Edit all linked vaults
    """
    if model not in MODEL_CONFIGS:
        print(model + " is not a configured model. Use another one or add it in models.yaml.")
        sys.exit(1)
    processing.process_all(model)


@app.command()
def process(vault: str, model: str = typer.Option(DEFAULT_MODEL, "--model", "-m")) -> None:
    """
    Edit only the specified vault
    """
    if model not in MODEL_CONFIGS:
        print(model + " is not a configured model. Use another one or add it in models.yaml.")
        sys.exit(1)
    processing.process_indiv(vault, model)


@app.command()
def review(vault: str) -> None:
    """
    Review the latest editor's notes for files in the specified vault
    """
    vault = Path(VAULTS[vault]["path"])
    print("Vault: " + str(vault) + "\n")
    with open(vault / REVIEW_FILE, "r") as f:
        reviews = json.load(f)
    for r in reviews:
        print(r + ": ")
        print(textwrap.indent(reviews[r], "    "))


@app.command()
def list_models() -> None:
    """
    List all of the configured models, along with context size
    """
    for model in MODEL_CONFIGS:
        print(f"{model}: {MODEL_CONFIGS[model]["llama-options"]["ctx-size"]}tk context")


@app.command()
def list_vaults() -> None:
    """
    List all of the configured vaults and their path
    """
    for v in VAULTS:
        print(f"{v}: {str(VAULTS[v]["path"])}")


@app.command()
def add_vault(vault_name: str, path: str) -> None:
    """
    Add a vault to be tracked
    """
    if vault_name not in VAULTS: VAULTS[vault_name] = {}
    VAULTS[vault_name]["path"] = Path(path)
    # needed because yaml.dump can't handle Path
    vaults_str = {}
    for vault in VAULTS:
        vaults_str[vault] = VAULTS[vault].copy()
        vaults_str[vault]["path"] = str(VAULTS[vault]["path"])
    with open(VAULTS_FILE, "w") as f:
        f.write(yaml.dump(vaults_str))


@app.command()
def exclude(vault_name: str, path: str) -> None:
    """
    Add a subdirectory to be excluded
    """
    if vault_name not in VAULTS:
        print(vault_name + "is not an added vault. Add it using add-vault or edit vaults.yaml")
    if "exclude" in VAULTS[vault_name]:
        VAULTS[vault_name]["exclude"].append(path)
    else:
        VAULTS[vault_name]["exclude"] = [path]
    # needed because yaml.dump can't handle Path
    vaults_str = {}
    for vault in VAULTS:
        vaults_str[vault] = VAULTS[vault].copy()
        vaults_str[vault]["path"] = str(VAULTS[vault]["path"])
    with open(VAULTS_FILE, "w") as f:
        f.write(yaml.dump(vaults_str))


if __name__ == "__main__":
    app()
