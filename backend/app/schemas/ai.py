from pydantic import BaseModel, Field


class SentimentRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000)


class SentimentResponse(BaseModel):
    label: str
    score: float
    sentiment: int


class OCRResponse(BaseModel):
    text: str
    language: str
    used_engine: str = "tesseract"
