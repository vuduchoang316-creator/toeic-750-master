from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey
from datetime import datetime, timezone
from .database import Base

class UserProgress(Base):
    __tablename__ = "user_progress"
    id = Column(Integer, primary_key=True, index=True)
    current_day = Column(Integer, default=1)
    streak_days = Column(Integer, default=0)
    xp = Column(Integer, default=0)
    estimated_toeic = Column(Integer, default=350)
    last_study_date = Column(String(20), default="")

class Vocabulary(Base):
    __tablename__ = "vocabulary"
    id = Column(Integer, primary_key=True, index=True)
    word = Column(String(100), unique=True, index=True, nullable=False)
    phonetic = Column(String(100))
    pos = Column(String(50))
    meaning = Column(String(255), nullable=False)
    example_en = Column(Text)
    example_vi = Column(Text)
    word_family = Column(String(255))
    topic = Column(String(100), default="Business")
    level = Column(String(20), default="A2-B1")
    srs_box = Column(Integer, default=0)
    next_review_day = Column(Integer, default=1)
    mastered = Column(Boolean, default=False)

class GrammarLesson(Base):
    __tablename__ = "grammar_lessons"
    id = Column(Integer, primary_key=True, index=True)
    day_target = Column(Integer, default=1)
    title = Column(String(200), nullable=False)
    stage = Column(String(50))
    formula = Column(Text)
    tip = Column(Text)
    question = Column(Text)
    options_json = Column(Text)
    correct_index = Column(Integer)
    explanation = Column(Text)
    completed = Column(Boolean, default=False)

class DailyTaskLog(Base):
    __tablename__ = "daily_task_logs"
    id = Column(Integer, primary_key=True, index=True)
    day_number = Column(Integer, index=True)
    vocab_done = Column(Boolean, default=False)
    grammar_done = Column(Boolean, default=False)
    speaking_done = Column(Boolean, default=False)
    test_score = Column(Integer, default=0)
    completed_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
