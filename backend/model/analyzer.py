import os
import re
from dataclasses import dataclass
from typing import Dict, Optional


POSITIVE_WORDS = {
    "harika", "mükemmel", "güzel", "iyi", "başarılı", "mutlu", "sevinç",
    "sevindim", "memnun", "teşekkür", "love", "great", "excellent",
}
NEGATIVE_WORDS = {
    "kötü", "berbat", "üzücü", "kızgın", "mutsuz", "başarısız", "nefret",
    "sıkıcı", "korkunç", "problem", "hata", "bad", "awful", "terrible",
}


@dataclass
class AnalysisResult:
    label: str
    score: float
    word_count: int
    sentence_count: int

    def as_dict(self) -> Dict[str, object]:
        return {
            "label": self.label,
            "score": round(self.score, 4),
            "word_count": self.word_count,
            "sentence_count": self.sentence_count,
        }


class TextAnalyzer:
    def __init__(self, model_name: Optional[str] = None) -> None:
        self.model_name = model_name or os.getenv("MODEL_NAME")
        self._pipeline = None
        self._pipeline_error: Optional[str] = None

    def _load_optional_model(self) -> bool:
        if self._pipeline is not None:
            return True
        if self._pipeline_error:
            return False
        if not self.model_name:
            return False
        try:
            from transformers import pipeline

            self._pipeline = pipeline(
                "sentiment-analysis",
                model=self.model_name,
                tokenizer=self.model_name,
            )
            return True
        except Exception as exc:
            self._pipeline_error = f"{type(exc).__name__}: {exc}"
            return False

    def analyze(self, text: str) -> AnalysisResult:
        clean_text = text.strip()
        words = re.findall(r"\b[\wçğıöşü]+\b", clean_text.lower())
        sentences = [item for item in re.split(r"[.!?]+", clean_text) if item.strip()]

        if self._load_optional_model():
            try:
                prediction = self._pipeline(clean_text[:512])[0]
                raw_label = str(prediction["label"]).lower()
                score = float(prediction["score"])
                label = self._normalize_model_label(raw_label)
                return AnalysisResult(label, score, len(words), len(sentences))
            except Exception as exc:
                self._pipeline_error = f"{type(exc).__name__}: {exc}"

        positive_count = sum(word in POSITIVE_WORDS for word in words)
        negative_count = sum(word in NEGATIVE_WORDS for word in words)
        if positive_count == negative_count:
            label = "Nötr"
            confidence = 0.55
        elif positive_count > negative_count:
            label = "Olumlu"
            confidence = min(0.95, 0.60 + (positive_count - negative_count) * 0.08)
        else:
            label = "Olumsuz"
            confidence = min(0.95, 0.60 + (negative_count - positive_count) * 0.08)
        return AnalysisResult(label, confidence, len(words), len(sentences))

    @staticmethod
    def _normalize_model_label(label: str) -> str:
        normalized = label.lower()
        if "pos" in normalized or normalized in {"positive", "label_2", "5 stars"}:
            return "Olumlu"
        if "neg" in normalized or normalized in {"negative", "label_0", "1 star"}:
            return "Olumsuz"
        return "Nötr"

