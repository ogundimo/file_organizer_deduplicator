# File Organizer and Deduplicator

This project provides two tools:
- A file organizer that groups files into folders by extension.
- A file deduplicator that finds identical files (by content hash) and can remove duplicates.

Both tools are available through a single Tkinter GUI.

## Project layout

- `src/gui.py` - Tkinter UI for organizer and deduplicator.
- `src/organizer.py` - File organization logic.
- `src/deduplicator.py` - Duplicate detection and deletion logic.
- `src/logging_utils.py` - Logging configuration.
- `docs/USAGE.md` - Detailed usage notes.
- `logs/` - Log files created at runtime.

## Requirements

- Python 3.8+
- Tkinter (usually bundled with Python on most systems)

## Run the GUI

From the project root:

```bash
python src/gui.py
```

## Notes

- Duplicate detection is based on file content hash, not filename.
- Deletion keeps the first copy in each duplicate group.
- Logs are written to `logs/app.log`.
