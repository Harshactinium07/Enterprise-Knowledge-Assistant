import hashlib
from pathlib import Path


def calculate_file_hash(file_path: Path) -> str:

    with open(file_path, "rb") as file:

        return hashlib.file_digest(
            file,
            "sha256"
        ).hexdigest()