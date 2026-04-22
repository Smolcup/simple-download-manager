# Architecture Document

## Architecture Style: Client-Server (UI + Core Service)

### Components

| Component | Responsibility |
|-----------|--------------|
| GUI (Tkinter) | User interaction, progress display |
| DownloadManager | Orchestrates downloads, manages state |
| SegmentDownloader | Worker thread for HTTP range requests |
| FileAssembler | Merges downloaded segments |
| Database (SQLite) | Stores download history |

### Communication
- Threads communicate via shared memory + threading.Event
- UI updates via thread-safe callbacks (Tkinter's after())

### Thread Model
- Main thread: UI
- 1 monitor thread per download
- N worker threads per download (segment downloaders)

## Diagram
┌─────────────┐     ┌─────────────────┐     ┌──────────────┐
│   Tkinter   │────▶│ DownloadManager │────▶│  SQLite DB   │
│     GUI     │◄────│    (Main)       │◄────│   (History)  │
└─────────────┘     └────────┬────────┘     └──────────────┘
│
┌────────────┼────────────┐
▼            ▼            ▼
┌─────────┐  ┌─────────┐  ┌─────────┐
│ Worker 1│  │ Worker 2│  │ Worker 3│
│Segment 1│  │Segment 2│  │Segment 3│
└────┬────┘  └────┬────┘  └────┬────┘
└────────────┼────────────┘
▼
┌─────────────┐
│FileAssembler│
│  (Merge)    │
└─────────────┘

