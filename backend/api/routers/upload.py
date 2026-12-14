from pathlib import PureWindowsPath
from urllib.parse import quote
from zipfile import BadZipFile

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Depends,
    HTTPException,
)

from sqlalchemy.orm import Session
from docx.opc.exceptions import PackageNotFoundError
from groq import GroqError
from pypdf.errors import PdfReadError
from backend.database.session import get_db
from backend.services.upload_service import (
    InvalidWritingProfileError,
    InvalidWritingSampleError,
    process_document,
)
from backend.services.voice_upload_service import process_voice
from backend.api.dependecies.auth import get_current_user
from backend.database.models.user import User
from backend.repositories.profile_repositories import ProfileRepository, WritingReferenceMissingError
from backend.repositories.voice_profile_repository import VoiceProfileRepository

router = APIRouter(
    prefix="/upload",
    tags=["Upload"]
)

# Upload document
@router.post("/document")
def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return process_document(
            file_name=file.filename or "",
            file_bytes=file.file.read(),
            db=db,
            user_id=current_user.id,
        )
    except InvalidWritingSampleError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except (UnicodeDecodeError, PdfReadError, PackageNotFoundError, BadZipFile) as exc:
        raise HTTPException(status_code=422, detail="The writing sample could not be read.") from exc
    except (GroqError, InvalidWritingProfileError) as exc:
        raise HTTPException(
            status_code=502,
            detail="The writing analysis could not be completed. Try again shortly.",
        ) from exc


@router.get("/document/profile")
def document_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return ProfileRepository.get_style_profile(db, current_user.id)
    except WritingReferenceMissingError as exc:
        raise HTTPException(status_code=404, detail="Upload a writing sample to see your analysis.") from exc

# Upload voice
@router.post("/voice")
async def upload_voice(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    file_bytes = await file.read()

    return process_voice(
        file_name=file.filename,
        file_bytes=file_bytes,
        db=db,
        user_id=current_user.id
    )

@router.get("/voice/latest")
def latest_voice(
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):

    voice = VoiceProfileRepository.get_latest(
        db=db,
        user_id=user.id,
    )

    if voice is None:
        raise HTTPException(
            status_code=404,
            detail="Voice profile not found."
        )

    filename = quote(PureWindowsPath(voice.audio_path).name)
    return {"audio_path": f"/uploads/voice_reference/{filename}"}
