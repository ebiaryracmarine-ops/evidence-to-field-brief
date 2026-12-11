"""Call the LLM."""
import os
from dotenv import load_dotenv
from openai import OpenAI

MODEL = "gpt-4o"


class LLMError(Exception):
    """The LLM call failed."""


def ask_llm(messages):
    """Send messages to the model and return the text."""
    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise LLMError("OPENAI_API_KEY is missing. Add it to your .env file.")

    client = OpenAI(api_key=api_key)

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0,
        )
    except Exception as e:
        raise LLMError(f"The LLM call failed ({type(e).__name__}): {e}")

    text = response.choices[0].message.content
    if not text or not text.strip():
        raise LLMError("The LLM returned an empty answer.")

    return text