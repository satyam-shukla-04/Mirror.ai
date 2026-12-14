import logging
import os

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.repositories.generated_voice_repository import GeneratedVoiceRepository
from backend.database.session import get_db
from backend.database.models.user import User
from backend.api.dependecies.auth import get_current_user
from backend.services.voice_generation_service import VoiceSynthesisError, generate_voice

from backend.api.schemas.voice_generate import (
    VoiceGenerateRequest,
    VoiceGenerateResponse,
)
from pathlib import Path

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/voice",
    tags=["Voice"],
)


@router.post(
    "/generate",
    response_model=VoiceGenerateResponse,
)
def generate(
    request: VoiceGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if os.getenv("MIRROR_VOICE_ENABLED", "1") != "1":
        raise HTTPException(
            status_code=503,
            detail="Voice generation is disabled on this deployment.",
        )

    try:
        voice = generate_voice(
            db=db,
            user_id=current_user.id,
            generated_text_id=request.generated_text_id,
            custom_text=request.custom_text,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except VoiceSynthesisError as exc:
        logger.exception("Voice generation failed")
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    filename = Path(voice.audio_path).name

    return VoiceGenerateResponse(
    success=True,
    message="Voice generated successfully.",
    audio_path=f"/uploads/generated_voice/{filename}",
) 


@router.get("/history")
def history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    voices = GeneratedVoiceRepository.get_history(
        db=db,
        user_id=current_user.id,
    )

    result = []

    for voice in voices:

        filename = Path(voice.audio_path).name

        result.append({
            "id": voice.id,
            "audio_path": f"/uploads/generated_voice/{filename}",
            "created_at": voice.created_at,
            "generated_text_id": voice.generated_text_id,
        })

    return result
