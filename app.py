"""Mini NotebookLM: field briefing card for point-of-care CRP testing."""
import sys
from source_loader import load_source, SourceError
from prompt_builder import build_messages
from llm_client import ask_llm, LLMError
from output_writer import save_output, save_context, FormatError

SOURCE_PATH = "data/verbakel_review.md"
AUDIENCE = "sales and field teams with no science background"
DEFAULT_TASK = "Create a field briefing card for physician conversations about point-of-care CRP testing."


def main():
    print("=" * 70)
    print("MINI NOTEBOOKLM: FIELD BRIEFING CARD")
    print("Turns one source into a source-grounded briefing card.")
    print("=" * 70)

    # 1. Load the source
    try:
        source = load_source(SOURCE_PATH)
    except SourceError as e:
        print(f"\n✗ Source problem: {e}")
        sys.exit(1)

    print(f"\nSource: {source['name']} ({source['words']:,} words)")

    # 2. Get the task
    task = input(f"\nTask (Enter for default):\n> ").strip() or DEFAULT_TASK
    print(f"\nTask: {task}")

    # 3. Build the prompt and save the context as evidence
    messages = build_messages(source["name"], source["text"], task, AUDIENCE)
    save_context(messages)
    print("\n--- CONTEXT SENT TO THE MODEL (preview) ---")
    print(source["text"][:500] + " ...")
    print("(Full context saved to output/context_sent.txt)")

    # 4. Call the LLM
    print("\nAsking the model...")
    try:
        answer = ask_llm(messages)
    except LLMError as e:
        print(f"\n✗ LLM problem: {e}")
        sys.exit(1)

    # 5. Check the format and save
    try:
        path = save_output(answer)
    except FormatError as e:
        print(f"\n✗ Format problem: {e}")
        print("\n--- RAW ANSWER (not saved) ---")
        print(answer)
        sys.exit(1)

    print("\n--- BRIEFING CARD ---\n")
    print(answer)
    print(f"\n✓ Saved to {path}")


if __name__ == "__main__":
    main()