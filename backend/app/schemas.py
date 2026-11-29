from pydantic import BaseModel
from typing import List, Optional

class ProgressOut(BaseModel):
    current_day: int
    streak_days: int
    xp: int
    estimated_toeic: int
    last_study_date: str

    class Config:
        from_attributes = True

class VocabOut(BaseModel):
    id: int
    word: str
    phonetic: Optional[str]
    pos: Optional[str]
    meaning: str
    example_en: Optional[str]
    example_vi: Optional[str]
    word_family: Optional[str]
    topic: str
    level: str
    srs_box: int
    next_review_day: int
    mastered: bool

    class Config:
        from_attributes = True

class VocabReviewIn(BaseModel):
    vocab_id: int
    remembered: bool

class GrammarOut(BaseModel):
    id: int
    day_target: int
    title: str
    stage: str
    formula: str
    tip: str
    question: str
    options: List[str]
    correct_index: int
    explanation: str
    completed: bool

class DailyGenerateRequest(BaseModel):
    day_number: int
    topic: Optional[str] = "Office & Workplace"

class TestSubmitIn(BaseModel):
    day_number: int
    correct_count: int
    total_questions: int

class SpeakCheckIn(BaseModel):
    target_sentence: str
    user_transcript: str
