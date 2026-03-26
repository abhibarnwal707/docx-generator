from pathlib import Path


def sanitize_filename(filename: str) -> str:
    return Path(filename).name.replace(" ", "_")
