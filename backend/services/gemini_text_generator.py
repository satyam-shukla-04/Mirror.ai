import os

from dotenv import load_dotenv
from google import genai
from google.genai.types import HttpOptions
from backend.services.profile_loader import load_profile
from backend.services.prompt_builder import build_prompt
from backend.repositories.generated_text_repository import (
    GeneratedTextRepository
)

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options=HttpOptions(timeout=60000),
)


class EmptyGenerationError(RuntimeError):
    pass


def generate_text(
    db,
    user_id: int,
    prompt: str
):

    profile, examples = load_profile(
        db=db,
        user_id=user_id
    )

    full_prompt = build_prompt(
        prompt=prompt,
        profile=profile,
        examples=examples
    )

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=full_prompt
    )

    generated_content = (response.text or "").strip()
    if not generated_content:
        raise EmptyGenerationError("Gemini returned no text. Try rephrasing your prompt.")

    generated = GeneratedTextRepository.create(
        db=db,
        user_id=user_id,
        prompt=prompt,
        generated_text=generated_content
)

    return {
        "generated_text": generated.generated_text,
        "generated_text_id": generated.id
}
