from pathlib import Path

import yaml

# for quick changes
oai = ("gpt-6-luna", "https://api.openai.com/v1")
ds = ("deepseek-flash", "https://api.deepseek.com")
gem = ("gemini-3.5-flash-lite", "https://generativelanguage.googleapis.com/v1beta/openai")  # or gemini-3.8-flash

CLOUD_TESTING = True
TEST_MODEL = gem[0]
TEST_ENDPOINT = gem[1]
TEST_KEY_NAME = "GEMINI_KEY"  # The name of the enviornment variable containing the API key

MAIN_GIT_BRANCH = "main"  # the main branch of the vault repos
COMMIT_STR = "MDnight"  # a string to look for in the commit messages to base the diff off of
DEFAULT_MODEL = "qwen2b"

# llama server configs
SERVER_PORT = 9931
# note for configs, use full option names (the ones with --)
SERVER_CONFIGS = {
    "port": str(SERVER_PORT),
    "log-verbosity": "2"
}

# loads needed constant paths as objects anda configures name for review file
PROJECT_DIR = Path(__file__).resolve().parent.parent
VAULTS_FILE = PROJECT_DIR / "src" / "vaults.yaml"
MODELS_FILE = PROJECT_DIR / "src" / "models.yaml"
PROMPT_FILE = PROJECT_DIR / "src" / "sysprompt.txt"
REVIEW_FILE = "notes.json"

# Open the saved configurations
VAULTS = {}
with open(VAULTS_FILE, "r") as f:
    vault_str = yaml.safe_load(f.read())
    if vault_str is not None:
        for vault in vault_str:
            VAULTS[vault] = vault_str[vault].copy()
            VAULTS[vault]["path"] = Path(vault_str[vault]["path"])
with open(MODELS_FILE, "r") as f:
    MODEL_CONFIGS = yaml.safe_load(f.read())
with open(PROMPT_FILE, "r") as f:
    PROMPT = f.read()
