import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq

load_dotenv()


def get_llm():
    provider = os.getenv("LLM_PROVIDER", "groq").lower()

    if provider == "gemini":
        api_key = os.getenv("GOOGLE_API_KEY")

        if not api_key:
            raise ValueError(
                "GOOGLE_API_KEY is not configured in the .env file."
            )

        return ChatGoogleGenerativeAI(
            model=os.getenv("GEMINI_MODEL", "gemini-3.6-flash"),
            google_api_key=api_key,
        )

    if provider == "groq":
        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError(
                "GROQ_API_KEY is not configured in the .env file."
            )

        return ChatGroq(
            model=os.getenv(
                "GROQ_MODEL",
                "openai/gpt-oss-120b",
            ),
            groq_api_key=api_key,
        )

    raise ValueError(
        f"Unsupported LLM provider: {provider}. "
        "Use 'gemini' or 'groq'."
    )


def invoke_llm(prompt):
    try:
        return get_llm().invoke(prompt)

    except Exception as exc:
        error_text = str(exc).lower()

        if (
            "resource_exhausted" in error_text
            or "quota exceeded" in error_text
            or "rate limit" in error_text
            or "429" in error_text
        ):
            raise RuntimeError(
                "LLM quota or rate limit reached. "
                "Please try again later or switch LLM_PROVIDER."
            ) from exc

        raise