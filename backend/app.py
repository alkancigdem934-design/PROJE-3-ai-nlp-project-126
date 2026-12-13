import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .model.analyzer import TextAnalyzer


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

app = FastAPI(
    title="AI NLP Project API",
    description="Metin duygu analizi için FastAPI servisi",
    version="1.0.0",
)

analyzer = TextAnalyzer()


class AnalysisRequest(BaseModel):
    text: str = Field(min_length=1, max_length=5000)


class AnalysisResponse(BaseModel):
    label: str
    score: float
    word_count: int
    sentence_count: int


@app.get("/health")
async def health() -> dict:
    return {"status": "ok", "model_configured": bool(analyzer.model_name)}


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze(request: AnalysisRequest) -> AnalysisResponse:
    text = request.text.strip()
    if not text:
        raise HTTPException(status_code=422, detail="Metin boş olamaz.")
    result = analyzer.analyze(text)
    return AnalysisResponse(**result.as_dict())

