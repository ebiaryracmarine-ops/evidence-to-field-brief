"""Check the format and save the results."""
from pathlib import Path
from prompt_builder import REQUIRED_SECTIONS

OUTPUT_PATH = "output/briefing_card.md"
CONTEXT_PATH = "output/context_sent.txt"


class FormatError(Exception):
    """The output is missing required sections."""


def missing_sections(text):
    """Return the required headings that are not in the text."""
    lowered = text.lower()
    return [h for h in REQUIRED_SECTIONS if h.lower() not in lowered]


def save_context(messages, path=CONTEXT_PATH):
    """Save the exact context sent to the model, as evidence."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    text = "\n\n".join(f"[{m['role'].upper()}]\n{m['content']}" for m in messages)
    Path(path).write_text(text, encoding="utf-8")


def save_output(text, path=OUTPUT_PATH):
    """Save the card only if it has all required sections."""
    missing = missing_sections(text)
    if missing:
        raise FormatError(
            "The answer does not match the requested format. Missing sections: "
            + ", ".join(missing)
        )
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(text, encoding="utf-8")
    return path