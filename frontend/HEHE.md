**Cách để chạy sản phẩm này**
- Mở terminal và chạy các lệnh sau 
**chạy fontend:**
- Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
- cd  D:\PTUD\quiz-app\frontend
- npm run dev
**chạy backend**
- cd backend
- python -m ensurepip --upgrade
- python -m pip install --upgrade pip
- python -m pip install fastapi uvicorn python-multipart pydantic
- Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
- python -m uvicorn main:app --reload

**Cách thoát khỏi venv**
- deactivate 
**Nâng cấp Random câu hỏi và lưu câu hỏi vào database**
1. Cài thư viện
- pip install sqlalchemy
2. Tạo database (SQLite)
- Tạo file: database.py
---
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "sqlite:///./quiz.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()
---
3. Tạo model bảng
- Tạo file: models.py
---
from sqlalchemy import Column, Integer, String, Text
from database import Base

class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    type = Column(String)  # multiple / text
    question = Column(Text)
    options = Column(Text)  # lưu dạng JSON string
    correct_answer = Column(String)
---
4. Insert data ban đầu
- Tạo file: seed.py
--- 
import json
from database import engine, SessionLocal
from models import Base, Question

Base.metadata.create_all(bind=engine)

db = SessionLocal()

data = [
    {
        "type": "multiple",
        "question": "5 + 7 = ?",
        "options": ["10", "11", "12", "13"],
        "correct_answer": "12"
    },
    {
        "type": "text",
        "question": "Thư viện Python phổ biến nhất?",
        "options": None,
        "correct_answer": "pandas"
    }
]

for q in data:
    question = Question(
        type=q["type"],
        question=q["question"],
        options=json.dumps(q["options"]) if q["options"] else None,
        correct_answer=q["correct_answer"]
    )
    db.add(question)

db.commit()
db.close()
---
**chạy:**

- python seed.py
5. Update main.py
- FULL version chuẩn (có random + DB)

from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models import Base, Question
import json
import random

Base.metadata.create_all(bind=engine)

app = FastAPI()

# Dependency DB
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ======================
# GET QUESTIONS (RANDOM)
# ======================
@app.get("/questions")
def get_questions(db: Session = Depends(get_db)):
    questions = db.query(Question).all()

    # random 5 câu (hoặc bao nhiêu tùy anh)
    selected = random.sample(questions, min(5, len(questions)))

    result = []

    for q in selected:
        item = {
            "id": q.id,
            "type": q.type,
            "question": q.question
        }

        if q.type == "multiple":
            item["options"] = json.loads(q.options)

        result.append(item)

    return result

# ======================
# SUBMIT
# ======================
from pydantic import BaseModel
from typing import List

class UserAnswer(BaseModel):
    question_id: int
    selected_answer: str

class SubmitRequest(BaseModel):
    answers: List[UserAnswer]

@app.post("/submit")
def submit_quiz(request: SubmitRequest, db: Session = Depends(get_db)):
    correct_count = 0
    details = []

    for ans in request.answers:
        q = db.query(Question).filter(Question.id == ans.question_id).first()
        if not q:
            continue

        correct = q.correct_answer.strip().lower()
        user = ans.selected_answer.strip().lower()

        is_correct = user == correct

        if is_correct:
            correct_count += 1

        details.append({
            "question": q.question,
            "selected_answer": ans.selected_answer,
            "correct_answer": q.correct_answer,
            "is_correct": is_correct
        })

    total = len(request.answers)
    score = round((correct_count / total) * 10, 1)

    return {
        "correct_count": correct_count,
        "total_questions": total,
        "total_score": score,
        "details": details
    }
    