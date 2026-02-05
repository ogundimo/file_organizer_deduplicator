# Usage Guide

## Organizer

1. Open the GUI and select the "Organizer" tab.
2. Choose the directory you want to organize.
3. Click "Organize Files".

The tool creates category folders (Images, Videos, Documents, etc.) and moves files
into the matching folder. Unknown extensions go to the "Others" folder.

## Deduplicator

1. Open the GUI and select the "Deduplicator" tab.
2. Choose the directory you want to scan.
3. Click "Find Duplicates".

Duplicate detection is based on file content hashes, not filenames.

To remove duplicates:
- Check "Delete duplicates after scan" before scanning, or
- Click "Delete Duplicates" after the scan and confirm.

Deletion keeps the first file in each duplicate group and removes the rest.

## Logging

Logs are stored in `logs/app.log` and rotated automatically.

## Error handling

- Invalid paths raise clear errors in the GUI.
- Unreadable files are skipped during hashing and logged as warnings.
- File operations log errors for troubleshooting.
