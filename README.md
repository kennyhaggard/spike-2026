# Spike Git Helper

Spike Git Helper lets a team store only readable `.py` files in Git while importing and exporting LEGO Spike `.llsp3` projects locally.

## What it does

- Imports `.llsp3` files by extracting `projectbody.json["main"]` into `programs/<project>.py`
- Keeps Spike metadata in a local ignored cache so it can be reused on the same machine
- Exports `.llsp3` files from tracked `.py` files
- Generates default Spike metadata on a fresh clone when no local cache exists
- Wraps basic Git actions in a CLI and small Tkinter desktop app

## Requirements

- Python 3.10+
- Git available on `PATH` for Git features

## Run

```bash
python -m spike_git_helper
```

This launches the GUI when no CLI command is provided.

## CLI examples

```bash
python -m spike_git_helper import "/path/to/project.llsp3"
python -m spike_git_helper import "/path/to/folder/of/llsp3"
python -m spike_git_helper export --all
python -m spike_git_helper export Blue_3
python -m spike_git_helper pull
python -m spike_git_helper commit "Update run logic"
python -m spike_git_helper push
python -m spike_git_helper install-hooks
```

## Repo layout

- `programs/`: tracked Python source files
- `.spike_git_helper/`: ignored local cache, config, and generated `.llsp3` files

## Notes

- Generated `.llsp3` files default to `.spike_git_helper/exports/`
- Local cache is machine-specific and is never intended for Git
- On a first-time clone, exported projects use the Python filename as the Spike project name
