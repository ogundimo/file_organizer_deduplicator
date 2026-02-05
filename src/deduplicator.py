import hashlib
import logging
import os

logger = logging.getLogger(__name__)


def calculate_file_hash(file_path):
    """Calculates the hash value of a file's content."""
    hasher = hashlib.md5()
    try:
        with open(file_path, 'rb') as file:
            for chunk in iter(lambda: file.read(4096), b''):
                hasher.update(chunk)
    except OSError as exc:
        logger.warning("Skipping unreadable file %s: %s", file_path, exc)
        return None
    return hasher.hexdigest()

def find_duplicate_files(root_folder):
    """Traverses through the root folder and identifies duplicate files."""
    if not root_folder:
        raise ValueError("Root folder is required.")
    if not os.path.isdir(root_folder):
        raise NotADirectoryError(f"{root_folder} is not a valid directory.")

    duplicates = {}
    for folder_path, _, file_names in os.walk(root_folder):
        for file_name in file_names:
            file_path = os.path.join(folder_path, file_name)
            file_hash = calculate_file_hash(file_path)
            if not file_hash:
                continue
            if file_hash in duplicates:
                duplicates[file_hash].append(file_path)
            else:
                duplicates[file_hash] = [file_path]
    return duplicates

def remove_duplicate_files(duplicates):
    """Removes duplicate files from the file system."""
    deleted = []
    for file_paths in duplicates.values():
        if len(file_paths) > 1:
            logger.info("Duplicate files found: %s", file_paths)
            for file_path in file_paths[1:]:
                try:
                    os.remove(file_path)
                    deleted.append(file_path)
                    logger.info("%s has been deleted.", file_path)
                except OSError as exc:
                    logger.error("Failed to delete %s: %s", file_path, exc)
    return deleted
