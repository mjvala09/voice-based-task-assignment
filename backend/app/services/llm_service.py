from datetime import date
import os

from openai import AsyncOpenAI

from app.schemas.task import ExtractedTask


def _get_openai_client() -> AsyncOpenAI:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY environment variable is not set.")
    return AsyncOpenAI(api_key=api_key)


async def transcribe_audio(audio_bytes: bytes, filename: str = "audio.webm") -> str:
    """Transcribe audio using OpenAI Whisper with automatic language detection."""
    client = _get_openai_client()
    transcription = await client.audio.transcriptions.create(
        model="whisper-1",
        file=(filename, audio_bytes),
    )
    return transcription.text.strip()


async def extract_task_from_transcript(transcript: str) -> ExtractedTask:
    """Use OpenAI structured outputs to extract task fields from a voice transcript."""
    client = _get_openai_client()
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    today = date.today().isoformat()

    system_prompt = (
        "You extract structured task information from a user's spoken transcript.\n"
        f"Current date: {today}.\n\n"
        "Rules:\n"
        "- Extract title, assignee_name, description, priority, and due_date.\n"
        "- Never invent missing task titles or assignee names. If either is not present, return null for that field.\n"
        "- Priority must be 'low', 'medium', or 'high'. If not specified, use 'medium'.\n"
        "- Resolve relative dates like 'tomorrow' or 'Friday' using the current date.\n"
        "- Return due_date in YYYY-MM-DD format. If not specified or ambiguous, return null."
    )

    completion = await client.beta.chat.completions.parse(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": transcript},
        ],
        response_format=ExtractedTask,
    )

    parsed = completion.choices[0].message.parsed
    if parsed is None:
        raise ValueError("LLM returned an empty or unparseable structured response.")
    return parsed
