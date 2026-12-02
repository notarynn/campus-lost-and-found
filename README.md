# Campus Lost & Found System

A command-line Python project for recording, searching, matching, and managing lost and found campus items. Records are stored locally in CSV files.

## Requirements

- Python 3.9 or newer
- No third-party packages

## Run it

1. Download or clone this repository.
2. Open a terminal in the project folder.
3. Run:

   ```bash
   python3 main.py
   ```

The program creates `lost_items.csv` and `found_items.csv` in the current folder when records are first saved. Keep contact details private and share them only with appropriate consent. These CSV files are excluded from Git by `.gitignore`.

## Features

- Register lost and found items with generated IDs
- Search by name, category, location, or status
- Suggest possible lost/found matches using a simple score
- Update status and remove records
- Display totals, category counts, and location reports

A suggested match does not prove ownership. Verify an item before returning it.

## Team collaboration

The repository owner can invite teammates from **Settings → Collaborators → Add people**. Teammates should accept the invitation, clone the repository, create a branch for their changes, and open a pull request for review before merging.
