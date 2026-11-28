import json
import sys

import typer

import processing as p
from consts import *

app = typer.Typer()


@app.command()
def process_all(model: str = typer.Option(DEFAULT_MODEL, "--model", "-m")) -> None:
    if model not in MODEL_CONFIGS:
        print(model + " is not a configured model. Use another one or add it in models.yaml.")
        sys.exit(1)
    p.process_all(model)


@app.command()
def process(vault: str, model: str = typer.Option(DEFAULT_MODEL, "--model", "-m")) -> None:
    if model not in MODEL_CONFIGS:
        print(model + " is not a configured model. Use another one or add it in models.yaml.")
        sys.exit(1)
    p.process_indiv(vault, model)


@app.command()
def review(vault: str) -> None:
    vault = Path(VAULTS[vault]["path"])
    print("Vault: " + str(vault) + "\n")
    with open(vault / REVIEW_FILE, "r") as f:
        reviews = json.load(f)
    for r in reviews:
        print(r + ": ")
        print("\t" + reviews[r])


@app.command()
def list_models() -> None:
    for model in MODEL_CONFIGS:
        print(f"{model}: {MODEL_CONFIGS[model]["llama-options"]["ctx-size"]}tk context")


@app.command()
def list_vaults() -> None:
    for v in VAULTS:
        print(f"{v}: {str(VAULTS[v]["path"])}")


@app.command()
def add_vault(name: str, path: str) -> None:
    if name not in VAULTS: VAULTS[name] = {}
    VAULTS[name]["path"] = Path(path)
    temp = {}
    for v in VAULTS:
        temp[v] = VAULTS[v].copy()
        temp[v]["path"] = str(VAULTS[v]["path"])
    with open(VAULTS_FILE, "w") as f:
        f.write(yaml.dump(temp))

@app.command()
def exclude(vault: str, path: str) -> None:
    if vault not in VAULTS:
        print(vault + "is not an added vault. Add it using add-vault or edit vaults.yaml")
    if "exclude" in VAULTS[vault]:
        VAULTS[vault]["exclude"].append(path)
    else:
        VAULTS[vault]["exclude"] = [path]
    temp = {}
    for v in VAULTS:
        temp[v] = VAULTS[v].copy()
        temp[v]["path"] = str(VAULTS[v]["path"])
    with open(VAULTS_FILE, "w") as f:
        f.write(yaml.dump(temp))


if __name__ == "__main__":
    app()
