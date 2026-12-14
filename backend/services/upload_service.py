import json
from pathlib import Path
from uuid import uuid4

from sqlalchemy.orm import Session

from backend.database.models import Document, WritingProfile
from backend.services.document_parser import extract_text
from backend.services.groq_style_analyzer import analyze_style_with_groq


BASE_DIR = Path(__file__).resolve().parent.parent.parent
DOCUMENTS_DIR = BASE_DIR / "uploads" / "documents"
DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)


class InvalidWritingSampleError(ValueError):
    pass


class InvalidWritingProfileError(ValueError):
    pass


def process_document(file_name: str, file_bytes: bytes, db: Session, user_id: int):
    extension = Path(file_name).suffix.lower()
    if extension not in {".pdf", ".docx", ".txt"}:
        raise InvalidWritingSampleError("Upload a PDF, DOCX, or UTF-8 text file.")

    file_path = DOCUMENTS_DIR / f"writing_reference_{user_id}_{uuid4().hex}{extension}"
    try:
        file_path.write_bytes(file_bytes)
        text = extract_text(str(file_path)).strip()
        if not text:
            raise InvalidWritingSampleError("The file contains no readable text.")

        profile = analyze_style_with_groq(text)
        try:
            parsed = json.loads(profile or "")
        except json.JSONDecodeError as exc:
            raise InvalidWritingProfileError("The writing analysis returned invalid data.") from exc
        if not isinstance(parsed, dict) or not parsed:
            raise InvalidWritingProfileError("The writing analysis returned an empty profile.")

        db.add_all([
            Document(
                user_id=user_id,
                filename=file_name,
                file_path=str(file_path),
                extracted_text=text,
            ),
            WritingProfile(user_id=user_id, profile_json=json.dumps(parsed)),
        ])
        db.commit()
    except Exception:
        db.rollback()
        file_path.unlink(missing_ok=True)
        raise

    return {
        "success": True,
        "message": "Document uploaded successfully.",
        "profile_created": True,
    }
