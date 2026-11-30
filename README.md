# MDnight

Clean up your Obsidian notes overnight with LLMs, for free.

## Project Goal

The goal is to build a CLI which runs overnight that can keep the notes in an Obsidian vault clean, no matter how messy the notetaker is during the day.

## How It Works

This is a Python-based CLI which uses the git repos of the configured vaults to find changed files, then runs them through an LLM hosted by a local llama.cpp server to get the edited text, which is written back into the vault, and after everything is edited, a git commit is made.

![System Diagram](/Users/davidzjx/Documents/Projects/MDnight/hw9_planning/sys-diagram.png)

## Tech Stack

- Obsidian: the notetaking aspect, has tons of plugins including gitÎ
- Markdown: well known syntax, versatile enough. Note storage format of Obsidian
- llama.cpp server: local inference, very customizable
- OpenAI-style API: llama servers use this, also makes it easier to swap in other models for testing since they’re just gonna be making the same API calls with a different endpoint.
- Local models: (no need for the speed of MoEs, but streaming weights from SSD is probably too slow)
	- Qwen3.8 27B (Q3/4): probably best model runnable locally, a bit slow but that doesn’t matter. Easy to switch to Qwen4 when that comes out.
	- Qwen3.5 9B/Gemma 4 12B (Q4/6): models with smaller footprints, worth testing in case performance is not significantly worse.
	- I lowkey kinda wanna experiment with streaming a larger MoE from SSD since speed doesn’t matter and the kinda knowledge task that this is could really benefit from a larger model with more knowledge, but that’s really unnecessary and an inference thing anyways.
- Python: easy to write scripts, lots of libraries, I know the language, performance doesn’t matter.
	- Typer: good for building simple CLIs
	- OpenAI: more easily make API calls, since I’m using llama serve
- Git: can be used to track new/changed files between runs of the program
- JSON: probably just some JSON log in addition to track progress in case of interruption

## Setup

### Project and Dependency Setup

Make sure llama.cpp 1.1.0, Python 3.15.2, and git 2.56.1 are installed (you probably don't need the newest versions since everything is built on basic functionality but just in case): 

```
brew install llama.cpp python@3.15 git
```


Clone the repo, CD to the project directory, and run:
```
git branch demo
python3.15 -m venv .venv 
source .venv/bin/activate
pip3 install -r requirements.txt
alias mdnight="python3 src/MDnight.py"
```

### Inference Setup

#### Local

Download a `.gguf` LLM if you don't have one. Qwen3.5 2B is fast and should run on basically everything, even if the quality is not great. https://huggingface.co/unsloth/Qwen3.5-2B-GGUF?show_file_info=Qwen3.5-2B-UD-Q8_K_XL.gguf

If you're using 2B, just replace the path in `models.yaml` with whereever the `.gguf` for your download is. (Absolute paths please, this is passed directly to llama)

Otherwise, just make your own entry. It's just a name, the `.gguf` path, and config options for the server. You can search them up, use the name with two dashes in front.

You probably want to lower the reasoning limit too (to ~1-2k), or else it might take *a while*.

Set `CLOUD_TESTING` to `False`

#### Cloud API

Create a `.env` under the MDnight directory with the API key as a env variable.
In `consts.py`:
- Set `CLOUD_TESTING` to `True`
- Change `TEST_MODEL` and `TEST_ENDPOINT` to whichever you want to use (some examples for GPT, Gemini, and DeepSeek are configured)
- Set the `TEST_KEY_NAME` to the env variable name

### Vault Setup

Download a demo folder at 
https://purdue0-my.sharepoint.com/:u:/g/personal/zou268_purdue_edu/IQBYrHSPwW5GS67cnK6Bp33eARkYGRpBE6TyOX1mKqDeSxo?e=ajXlqF

This was AI-generated because I didn't want to use my own notes, but I did not use AI for code. The test folder has files at various states, and should be decently representative of a real notes vault.

> Or make/use your own. If you do this, please make a commit with the message containing "MDnight" (this is the starting point), and change or add a couple of files after.

Run `mdnight add-vault test [INSERT ABSOLUTE FILE PATH]` to the base directory of the folder to track it.

Run `mdnight exclude test excluded` to add the `excluded` subdirectory to the exclusion list.

Make sure there are no nonexistant vaults in `vaults.yaml`.

### Running and Testing

Use `mdnight process-all --model [INSERT MODEL NAME]` to process the configured vault(s). Defaults to `qwen2b` by default (without the model option). If `CLOUD_TESTING` is `True`, the model here doesn't matter.

`mdnight process [INSERT VAULT NAME]` can be used to only edit a specific vault.

Please use a model you actually have installed. Otherwise llama.cpp just won't start.

Use `mdnight review test` to see the notes left by the editor, listed by file. 

## Notes

There should be a commit containing "MDnight" in every repo before the script starts. This is to make sure that it doesn't go over all 50 thousand files in the vault, only what changed since a point you define to give more flexibility.

Also if you just want to test the local inference, I'd advise either having a low reasoning limit, or just deleting everything except one file in Classes or Inbox, since it might take like half an hour otherwise.

## Roadmap
- [x] Ability to exclude certain folders within a vault from processing
- [x] Review command, which aggregates the notes of all files
- [ ] Make the cloud inference a more relevant option
- [ ] Customizable instruction prompt
- [ ] Only processing changes since last run
- [ ] Support for non-Markdown formats
- [ ] Throttling inference to reduce heat
- [ ] Confidence levels and warnings for certain changes
- [ ] Linking between files

## Demo

