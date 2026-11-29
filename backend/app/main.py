import json
from datetime import date
from difflib import SequenceMatcher
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import os

from .database import engine, Base, get_db, SessionLocal
from .models import UserProgress, Vocabulary, GrammarLesson, DailyTaskLog
from .schemas import (
    ProgressOut, VocabOut, VocabReviewIn, GrammarOut,
    DailyGenerateRequest, TestSubmitIn, SpeakCheckIn
)
from .seed_data import seed_database
from .ai_service import generate_daily_ai_content

Base.metadata.create_all(bind=engine)

app = FastAPI(title="TOEIC 750+ Master Full-Stack API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()

def update_streak_and_xp(db: Session, xp_gain: int, toeic_bump: int = 0):
    progress = db.query(UserProgress).first()
    today_str = str(date.today())
    if progress.last_study_date != today_str:
        progress.streak_days += 1
        progress.last_study_date = today_str
    progress.xp += xp_gain
    progress.estimated_toeic = min(990, progress.estimated_toeic + toeic_bump)
    db.commit()
    db.refresh(progress)
    return progress

@app.get("/api/progress", response_model=ProgressOut)
def get_progress(db: Session = Depends(get_db)):
    progress = db.query(UserProgress).first()
    return progress

@app.post("/api/progress/next-day", response_model=ProgressOut)
def advance_day(db: Session = Depends(get_db)):
    progress = db.query(UserProgress).first()
    if progress.current_day < 180:
        progress.current_day += 1
    progress.xp += 50
    progress.estimated_toeic = min(990, progress.estimated_toeic + 3)
    db.commit()
    db.refresh(progress)
    return progress

@app.get("/api/vocab", response_model=list[VocabOut])
def get_vocabulary(due_only: bool = False, db: Session = Depends(get_db)):
    progress = db.query(UserProgress).first()
    query = db.query(Vocabulary)
    if due_only:
        query = query.filter(Vocabulary.next_review_day <= progress.current_day)
    return query.order_by(Vocabulary.id.desc()).all()

@app.post("/api/vocab/review")
def review_vocabulary(payload: VocabReviewIn, db: Session = Depends(get_db)):
    vocab = db.query(Vocabulary).filter(Vocabulary.id == payload.vocab_id).first()
    if not vocab:
        raise HTTPException(status_code=404, detail="Vocabulary not found")
    progress = db.query(UserProgress).first()
    srs_intervals = [1, 2, 4, 7, 15, 30]
    if payload.remembered:
        vocab.srs_box = min(len(srs_intervals) - 1, vocab.srs_box + 1)
        vocab.next_review_day = progress.current_day + srs_intervals[vocab.srs_box]
        if vocab.srs_box >= 3:
            vocab.mastered = True
        update_streak_and_xp(db, xp_gain=15, toeic_bump=1)
    else:
        vocab.srs_box = 0
        vocab.next_review_day = progress.current_day + 1
        vocab.mastered = False
        update_streak_and_xp(db, xp_gain=5, toeic_bump=0)
    db.commit()
    return {"status": "ok", "next_review_day": vocab.next_review_day, "srs_box": vocab.srs_box}

@app.get("/api/grammar", response_model=list[GrammarOut])
def get_grammar(db: Session = Depends(get_db)):
    lessons = db.query(GrammarLesson).order_by(GrammarLesson.id.desc()).all()
    result = []
    for g in lessons:
        result.append(GrammarOut(
            id=g.id,
            day_target=g.day_target,
            title=g.title,
            stage=g.stage,
            formula=g.formula,
            tip=g.tip,
            question=g.question,
            options=json.loads(g.options_json),
            correct_index=g.correct_index,
            explanation=g.explanation,
            completed=g.completed
        ))
    return result

@app.post("/api/grammar/{grammar_id}/complete")
def complete_grammar(grammar_id: int, db: Session = Depends(get_db)):
    lesson = db.query(GrammarLesson).filter(GrammarLesson.id == grammar_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")
    if not lesson.completed:
        lesson.completed = True
        update_streak_and_xp(db, xp_gain=30, toeic_bump=2)
    return {"status": "completed"}

@app.post("/api/daily-lesson/generate")
def generate_lesson(req: DailyGenerateRequest, db: Session = Depends(get_db)):
    ai_data = generate_daily_ai_content(req.day_number, req.topic)
    added_vocab = 0
    for item in ai_data.get("vocab", []):
        exists = db.query(Vocabulary).filter(Vocabulary.word == item["word"].lower()).first()
        if not exists:
            v = Vocabulary(
                word=item["word"].lower(),
                phonetic=item.get("phonetic", ""),
                pos=item.get("pos", "n"),
                meaning=item["meaning"],
                example_en=item.get("example_en", ""),
                example_vi=item.get("example_vi", ""),
                word_family=item.get("word_family", ""),
                topic=item.get("topic", req.topic),
                level=item.get("level", "B1-B2"),
                next_review_day=req.day_number
            )
            db.add(v)
            added_vocab += 1

    g_data = ai_data.get("grammar")
    if g_data:
        gl = GrammarLesson(
            day_target=req.day_number,
            title=g_data["title"],
            stage=g_data.get("stage", f"Ngày {req.day_number}"),
            formula=g_data["formula"],
            tip=g_data["tip"],
            question=g_data["question"],
            options_json=json.dumps(g_data["options"], ensure_ascii=False),
            correct_index=g_data["correct_index"],
            explanation=g_data["explanation"]
        )
        db.add(gl)

    db.commit()
    return {
        "message": f"Đã tạo bài học Ngày {req.day_number} (+{added_vocab} từ mới)",
        "dialogue": ai_data.get("dialogue", [])
    }

@app.post("/api/speaking/evaluate")
def evaluate_speaking(payload: SpeakCheckIn, db: Session = Depends(get_db)):
    clean_target = "".join(c.lower() for c in payload.target_sentence if c.isalnum() or c.isspace()).strip()
    clean_user = "".join(c.lower() for c in payload.user_transcript if c.isalnum() or c.isspace()).strip()
    ratio = SequenceMatcher(None, clean_target, clean_user).ratio()
    score = round(ratio * 100)
    if score >= 75:
        update_streak_and_xp(db, xp_gain=25, toeic_bump=1)
    return {
        "score": score,
        "feedback": "Phát âm rất chuẩn và tự nhiên!" if score >= 80 else "Khá tốt! Hãy chú ý phát âm rõ âm cuối và trọng âm."
    }

@app.post("/api/test/submit")
def submit_test(payload: TestSubmitIn, db: Session = Depends(get_db)):
    accuracy = payload.correct_count / max(1, payload.total_questions)
    toeic_gain = round(accuracy * 15)
    xp_gain = payload.correct_count * 20
    progress = update_streak_and_xp(db, xp_gain=xp_gain, toeic_bump=toeic_gain)
    log = DailyTaskLog(day_number=payload.day_number, test_score=round(accuracy * 100))
    db.add(log)
    db.commit()
    return {
        "accuracy_percent": round(accuracy * 100),
        "xp_gained": xp_gain,
        "estimated_toeic": progress.estimated_toeic
    }

frontend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../frontend"))
if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")

@app.get("/")
def serve_index():
    index_file = os.path.join(frontend_path, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return {"message": "TOEIC 750+ Master API is running. Open /docs for Swagger UI."}
