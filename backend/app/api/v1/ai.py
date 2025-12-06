from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.core.config import settings
from app.schemas.ai import OCRResponse, SentimentRequest, SentimentResponse
from app.services.ocr import OCRUnavailable, extract_text
from app.services.sentiment import analyze_sentiment

router = APIRouter()


@router.post("/sentiment", response_model=SentimentResponse)
def detect_sentiment(payload: SentimentRequest):
    label, score, sentiment = analyze_sentiment(payload.text)
    return SentimentResponse(label=label, score=score, sentiment=sentiment)


@router.post("/ocr", response_model=OCRResponse)
def recognize_text(file: UploadFile = File(...)):
    content = file.file.read()
    try:
        text = extract_text(content)
    except OCRUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except Exception as exc:  # pragma: no cover - unexpected errors
        raise HTTPException(status_code=500, detail="Ошибка распознавания") from exc

    return OCRResponse(text=text.strip(), language=settings.OCR_LANG)
