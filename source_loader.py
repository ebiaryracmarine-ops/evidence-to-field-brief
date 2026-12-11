"""Load and clean the source file."""
import re
from pathlib import Path

MIN_CHARS = 500


class SourceError(Exception):
    """The source is missing or has no usable text."""


def clean_text(text):
    """Remove extra spaces and blank lines."""
    text = text.replace("\r\n", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def load_source(path):
    """Return the source name, cleaned text and word count."""
    file_path = Path(path)

    if not file_path.exists():
        raise SourceError(
            f"Source file not found: {file_path}. "
            "Check that the file is in the data folder and the name is correct."
        )

    text = clean_text(file_path.read_text(encoding="utf-8", errors="ignore"))

    if len(text) < MIN_CHARS:
        raise SourceError(
            f"The source file {file_path.name} has no usable text "
            f"({len(text)} characters). Paste the paper text into the file."
        )

    return {"name": file_path.name, "text": text, "words": len(text.split())}