from datetime import datetime
from pathlib import Path
from threading import Lock
from typing import Optional

from backend.database.models import GeneratedText

from backend.services.omnivoice_service import OmniVoiceService

from backend.repositories.profile_repositories import ProfileRepository
from backend.repositories.generated_text_repository import GeneratedTextRepository
from backend.repositories.generated_voice_repository import GeneratedVoiceRepository


UPLOAD_DIR = Path("uploads/generated_voice")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
voice_generation_lock = Lock()


class VoiceSynthesisError(RuntimeError):
    pass


def generate_voice(
    db,
    user_id: int,
    generated_text_id: Optional[int] = None,
    custom_text: Optional[str] = None,
):
    """
    Generate cloned speech using either:
    1. Existing generated text
    2. Custom text entered by the user
    """

    # ---------------------------------
    # Load latest voice profile
    # ---------------------------------

    try:
        voice_profile = ProfileRepository.get_voice_profile(db=db, user_id=user_id)
    except LookupError as exc:
        raise LookupError("Upload a reference voice before generating audio.") from exc

    reference_audio = voice_profile.audio_path

    if not Path(reference_audio).is_file():
        raise LookupError("Reference audio file is missing. Upload the sample again.")

    # ---------------------------------
    # Decide which text to use
    # ---------------------------------

    if generated_text_id is not None:

        generated = GeneratedTextRepository.get_by_id(
            db=db,
            text_id=generated_text_id,
        )

        if generated is None or generated.user_id != user_id:
            raise LookupError("Generated text was not found for this account.")

    elif custom_text:

        generated = GeneratedText(
            user_id=user_id,
            prompt="Custom Voice Input",
            generated_text=custom_text,
        )

    else:

        raise ValueError(
            "Please provide generated_text_id or custom_text."
        )

    # ---------------------------------
    # Output filename
    # ---------------------------------

    filename = (
        f"user_{user_id}_"
        f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.wav"
    )

    output_path = UPLOAD_DIR / filename

    # ---------------------------------
    # Generate cloned voice
    # ---------------------------------

    try:
        with voice_generation_lock:
            OmniVoiceService.generate(
                text=generated.generated_text,
                reference_audio=str(reference_audio),
                output_path=str(output_path),
            )
    except (OSError, RuntimeError, ValueError) as exc:
        output_path.unlink(missing_ok=True)
        raise VoiceSynthesisError("OmniVoice could not generate audio from this sample.") from exc

    # ---------------------------------
    # Save generated voice
    # ---------------------------------

    try:
        if generated_text_id is None:
            db.add(generated)
            db.flush()
        return GeneratedVoiceRepository.create(
            db=db,
            user_id=user_id,
            generated_text_id=generated.id,
            audio_path=str(output_path),
        )
    except Exception:
        db.rollback()
        output_path.unlink(missing_ok=True)
        raise
