import logging
import os
import shutil

# Define the dictionary for file type categories
FILE_CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff"],
    "Videos": [".mp4", ".mkv", ".flv", ".avi", ".mov"],
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".ppt", ".pptx", ".xls", ".xlsx"],
    "Audio": [".mp3", ".wav", ".aac", ".flac"],
    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz"],
    "Data": [".csv", ".json", ".xml"],
    "Code": [".py",".cpp",".java", ".js"],
    "Others": []
}

logger = logging.getLogger(__name__)


def organize_files(directory):
    """Organizes files in the given directory by their file types."""
    if not directory:
        raise ValueError("Directory path is required.")
    if not os.path.isdir(directory):
        raise NotADirectoryError(f"{directory} is not a valid directory.")

    # Create folders for each category if not exist
    for category in FILE_CATEGORIES:
        folder_path = os.path.join(directory, category)
        try:
            os.makedirs(folder_path, exist_ok=True)
        except OSError as exc:
            logger.error("Failed to create folder %s: %s", folder_path, exc)
            raise

    # Move files into appropriate folders
    for filename in os.listdir(directory):
        file_path = os.path.join(directory, filename)

        # Skip if it's a directory
        if os.path.isdir(file_path):
            continue

        # Check file extension and move to corresponding folder
        file_moved = False
        for category, extensions in FILE_CATEGORIES.items():
            if any(filename.lower().endswith(ext) for ext in extensions):
                destination = os.path.join(directory, category, filename)
                try:
                    shutil.move(file_path, destination)
                except (OSError, shutil.Error) as exc:
                    logger.error("Failed to move %s to %s: %s", file_path, destination, exc)
                    raise
                file_moved = True
                break

        # Move to "Others" if no match
        if not file_moved:
            destination = os.path.join(directory, "Others", filename)
            try:
                shutil.move(file_path, destination)
            except (OSError, shutil.Error) as exc:
                logger.error("Failed to move %s to %s: %s", file_path, destination, exc)
                raise

    logger.info("Files in '%s' have been organized successfully.", directory)
