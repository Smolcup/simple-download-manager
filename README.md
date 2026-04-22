# Simple Download Manager (SDM)

A multi-threaded download accelerator with pause/resume, error handling, retry logic, progress monitoring, and download history.

## Features

- **Multi-threaded downloads**: Splits files into segments and downloads them in parallel using HTTP Range requests
- **Pause / Resume**: Stop and restart downloads at any time
- **Automatic retry**: Configurable retry with exponential backoff on failure
- **Progress monitoring**: Real-time speed, percentage, and status display
- **Download history**: Persistent storage of all downloads using SQLite

## Architecture

This project follows a **Client-Server** style architecture:

- **UI Layer**: Tkinter desktop interface
- **Core Service**: Download manager with multi-threading engine
- **Persistence Layer**: SQLite database for history and state

## Installation

```bash
pip install -r requirements.txt
python -m src
```

## Project Structure
```simple-download-manager/
├── src/
│   ├── core/              # Download engine
│   │   ├── download_manager.py
│   │   ├── segment_downloader.py
│   │   └── file_assembler.py
│   ├── ui/                # Tkinter interface
│   │   └── gui.py
│   └── utils/             # Config, database, helpers
│       ├── config.py
│       ├── database.py
│       └── helpers.py
├── tests/                 # Unit tests
├── docs/                  # Architecture & technical report
│   ├── ARCHITECTURE.md
│   └── DESIGN_DECISIONS.md
├── downloads/             # Default download folder
├── requirements.txt
└── README.md
```
## Deliverables
```
[x] Architecture document (README.md + docs/ARCHITECTURE.md)
[x] Source code git repository
[ ] Demo video (5-10 minutes) — to be recorded by student
[x] Technical report (docs/DESIGN_DECISIONS.md)
```
## Usage
```
Run the application: python -m src
Paste a file URL in the URL field
Click "Add Download" to start
Monitor progress in the table
Use Pause / Cancel buttons as needed
Click "History" to view past downloads
Technologies Used
Python 3.x
requests — HTTP requests with Range support
threading — Concurrent segment downloads
tkinter — Native desktop GUI
sqlite3 — Lightweight persistent storage
```
#Demo
https://youtu.be/Bi1n7jHxyRc

