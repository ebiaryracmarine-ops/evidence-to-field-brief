"""Creates a 5-question quiz for the field team from the same source."""
import json
import sys

from source_loader import load_source, SourceError
from llm_client import ask_llm, LLMError

SOURCE_PATH = "data/verbakel_review.md"
AUDIENCE = "sales and field teams with no science background"
OUTPUT_JSON = "output/quiz.json"
OUTPUT_MD = "output/quiz.md"
N_QUESTIONS = 5
LETTERS = ["A", "B", "C", "D"]

QUIZ_SYSTEM_PROMPT = """You write quiz questions for field teams.
Your only knowledge is the SOURCE text the user gives you.

RULES
- Every question must be answerable from the source alone. Do not use outside knowledge.
- Write in plain words for people with no science background.
- Each question has exactly 4 options. Exactly one is correct.
- Wrong options must sound plausible but be contradicted by the source or not supported by it.
- Include at least one question about what the evidence does NOT show or what a rep should not claim.
- Include at least one question about the role of guidance on test results.
- Only ask about a number if the source states it.
- Spread the correct answers across A, B, C and D.
- The explanation says in one or two sentences why the answer is right.
- source_section is the real heading in the source that contains the answer.
- For a question about what the evidence does NOT show, make three options things the source supports and only one thing it does not support.
- Include a question about what happens in children without guidance on test results.
- Before you answer, check every question again: exactly one option is correct and the other three are wrong according to the source. All wrong options must be real claims someone could make, not neutral statements.

OUTPUT FORMAT
Return ONLY a JSON list. No text before or after it and no markdown fences.
Options are written without letters. Each item looks like this:
{"question": "...", "options": ["...", "...", "...", "..."], "correct": "A", "explanation": "...", "source_section": "..."}
"""


class QuizFormatError(Exception):
    """The model answer is not a valid quiz."""


def build_messages(source_name, source_text, audience, n_questions):
    user_message = (
        f"AUDIENCE: {audience}\n\n"
        f"TASK: Write {n_questions} multiple choice questions that test whether the field team "
        "understood the source.\n\n"
        f"SOURCE NAME: {source_name}\n\n"
        "SOURCE START\n"
        f"{source_text}\n"
        "SOURCE END"
    )
    return [
        {"role": "system", "content": QUIZ_SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ]


def parse_quiz(raw, n_questions):
    """Turn the model answer into a checked list of questions."""
    text = raw.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:]
        text = text.strip()
    try:
        quiz = json.loads(text)
    except json.JSONDecodeError as error:
        raise QuizFormatError(f"The answer is not valid JSON ({error}).")

    if not isinstance(quiz, list) or len(quiz) != n_questions:
        raise QuizFormatError(f"Expected a list of {n_questions} questions.")

    for number, item in enumerate(quiz, start=1):
        if not isinstance(item, dict):
            raise QuizFormatError(f"Question {number} is not an object.")
        for key in ("question", "options", "correct", "explanation", "source_section"):
            if key not in item:
                raise QuizFormatError(f"Question {number} is missing '{key}'.")
        options = item["options"]
        if not isinstance(options, list) or len(options) != 4:
            raise QuizFormatError(f"Question {number} must have exactly 4 options.")
        if item["correct"] not in LETTERS:
            raise QuizFormatError(f"Question {number}: 'correct' must be A, B, C or D.")
        for key in ("question", "explanation", "source_section"):
            if not str(item[key]).strip():
                raise QuizFormatError(f"Question {number}: '{key}' is empty.")
        if any(not str(option).strip() for option in options):
            raise QuizFormatError(f"Question {number} has an empty option.")
    return quiz


def quiz_to_markdown(quiz, source_name):
    lines = [f"# Field team quiz\n", f"Source: {source_name}\n"]
    for number, item in enumerate(quiz, start=1):
        lines.append(f"## Question {number}\n")
        lines.append(f"{item['question']}\n")
        for letter, option in zip(LETTERS, item["options"]):
            lines.append(f"- {letter}. {option}")
        lines.append("")
        lines.append(f"**Answer: {item['correct']}**\n")
        lines.append(f"{item['explanation']} (Source: {item['source_section']})\n")
    return "\n".join(lines)


def main():
    try:
        source = load_source(SOURCE_PATH)
    except SourceError as error:
        print(f"Source problem: {error}")
        sys.exit(1)

    print(f"Source: {source['name']} ({source['words']:,} words)")
    print(f"Asking the model for {N_QUESTIONS} quiz questions...")

    messages = build_messages(source["name"], source["text"], AUDIENCE, N_QUESTIONS)

    quiz = None
    for attempt in (1, 2):
        try:
            raw = ask_llm(messages)
        except LLMError as error:
            print(f"Model problem: {error}")
            sys.exit(1)
        try:
            quiz = parse_quiz(raw, N_QUESTIONS)
            break
        except QuizFormatError as error:
            print(f"Format problem on attempt {attempt}: {error}")
    if quiz is None:
        print("The model did not return a valid quiz. Nothing was saved.")
        sys.exit(1)

    with open(OUTPUT_JSON, "w", encoding="utf-8") as file:
        json.dump(quiz, file, indent=2, ensure_ascii=False)
    markdown = quiz_to_markdown(quiz, source["name"])
    with open(OUTPUT_MD, "w", encoding="utf-8") as file:
        file.write(markdown)

    print(f"Saved to {OUTPUT_JSON} and {OUTPUT_MD}\n")
    print(markdown)


if __name__ == "__main__":
    main()