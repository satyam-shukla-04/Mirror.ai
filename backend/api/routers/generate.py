from fastapi import APIRouter, Depends, HTTPException
from google.genai.errors import APIError
from httpx import RequestError
from sqlalchemy.orm import Session
from backend.api.schemas.generate import (
    GenerateRequest,
    GenerateResponse
)
from backend.database.session import get_db
from backend.repositories.profile_repositories import WritingReferenceMissingError
from backend.services.gemini_text_generator import EmptyGenerationError, generate_text

from backend.api.dependecies.auth import get_current_user
from backend.database.models.user import User

router = APIRouter(
    prefix="/generate",
    tags=["Generate"]
)

@router.post("/text", response_model=GenerateResponse)
def generate(
    request: GenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    try:
        result = generate_text(db=db, user_id=current_user.id, prompt=request.prompt)
    except WritingReferenceMissingError as exc:
        raise HTTPException(
            status_code=409,
            detail="Upload a writing sample to create your writing profile before generating text.",
        ) from exc
    except EmptyGenerationError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except APIError as exc:
        if exc.code == 429:
            raise HTTPException(
                status_code=429,
                detail="Gemini's usage limit was reached. Check the API quota or try again later.",
            ) from exc
        raise HTTPException(
            status_code=502,
            detail=f"Gemini rejected the text-generation request (HTTP {exc.code}).",
        ) from exc
    except RequestError as exc:
        raise HTTPException(
            status_code=502,
            detail="The API could not reach Gemini. Try again shortly.",
        ) from exc

    return GenerateResponse(
        success=True,
        message="Text generated successfully.",
        generated_text=result["generated_text"],
        generated_text_id=result["generated_text_id"]
    )
