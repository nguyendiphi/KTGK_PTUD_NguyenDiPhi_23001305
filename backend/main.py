from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict

# Dữ liệu câu hỏi đầy đủ (chỉ lưu ở backend, không lộ đáp án cho frontend)
FULL_QUESTIONS = [
    {
        "id": 1,
        "type": "multiple",
        "question": "React là thư viện của ngôn ngữ nào?",
        "options": ["Python", "JavaScript", "Java", "C#"],
        "correct_answer": "JavaScript"
    },
    {
        "id": 2,
        "type": "multiple",
        "question": "FastAPI được viết bằng ngôn ngữ nào?",
        "options": ["JavaScript", "Java", "Python", "PHP"],
        "correct_answer": "Python"
    },
    {
        "id": 3,
        "type": "multiple",
        "question": "Cú pháp nào dùng để khai báo biến không thay đổi trong JavaScript?",
        "options": ["var", "let", "const", "static"],
        "correct_answer": "const"
    },
    {
        "id": 4,
        "type": "multiple",
        "question": "SQL là viết tắt của cụm từ nào?",
        "options": ["Structured Query Language", "Simple Query Language", "Standard Query Language", "System Query Language"],
        "correct_answer": "Structured Query Language"
    },
    {
        "id": 5,
        "type": "multiple",
        "question": "HTTP status code 404 có nghĩa là gì?",
        "options": ["Lỗi server", "Truy cập bị cấm", "Không tìm thấy tài nguyên", "Yêu cầu không hợp lệ"],
        "correct_answer": "Không tìm thấy tài nguyên"
    },

    # ===== TÍNH TOÁN =====
    {
        "id": 6,
        "type": "multiple",
        "question": "5 + 7 = ?",
        "options": ["10", "11", "12", "13"],
        "correct_answer": "12"
    },
    {
        "id": 7,
        "type": "multiple",
        "question": "9 x 3 = ?",
        "options": ["18", "21", "27", "30"],
        "correct_answer": "27"
    },
    {
        "id": 8,
        "type": "multiple",
        "question": "15 - 4 = ?",
        "options": ["9", "10", "11", "12"],
        "correct_answer": "11"
    },

    # ===== TRUE / FALSE =====
    {
        "id": 9,
        "type": "multiple",
        "question": "Machine Learning là một nhánh của Data Science?",
        "options": ["True", "False"],
        "correct_answer": "True"
    },
    {
        "id": 10,
        "type": "multiple",
        "question": "Pandas dùng để vẽ đồ thị?",
        "options": ["True", "False"],
        "correct_answer": "False"
    },

    # ===== OPEN QUESTION =====
    {
        "id": 11,
        "type": "text",
        "question": "Thư viện Python phổ biến nhất dùng trong Data Science là gì?",
        "correct_answer": "pandas"
    },
    {
        "id": 12,
        "type": "text",
        "question": "Thuật toán học máy nào dùng cho bài toán phân loại?",
        "correct_answer": "logistic regression"
    }
]

# Khởi tạo app
app = FastAPI(title="Quiz App API")

# Cấu hình CORS cho phép frontend gọi API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Định nghĩa cấu trúc dữ liệu nhận từ frontend
class UserAnswer(BaseModel):
    question_id: int
    selected_answer: str

class SubmitRequest(BaseModel):
    answers: List[UserAnswer]

# Endpoint 1: Lấy danh sách câu hỏi (ẩn đáp án đúng)
@app.get("/questions")
def get_questions():
    result = []

    for q in FULL_QUESTIONS:
        item = {
            "id": q["id"],
            "type": q["type"],
            "question": q["question"]
        }

        if q["type"] == "multiple":
            item["options"] = q["options"]

        result.append(item)

    return result

# Endpoint 2: Nộp bài và chấm điểm
@app.post("/submit")
def submit_quiz(request: SubmitRequest):
    correct_count = 0
    total_questions = len(FULL_QUESTIONS)
    details = []

    question_map = {q["id"]: q for q in FULL_QUESTIONS}

    for user_ans in request.answers:
        q = question_map.get(user_ans.question_id)
        if not q:
            continue

        correct = str(q["correct_answer"]).strip().lower()
        user = str(user_ans.selected_answer).strip().lower()

        is_correct = user == correct

        if is_correct:
            correct_count += 1

        details.append({
    "question_id": q["id"],
    "question": q["question"],
    "selected_answer": user_ans.selected_answer,
    "correct_answer": q["correct_answer"],
    "is_correct": is_correct
})
    # Tính điểm (tối đa 10 điểm, mỗi câu đúng được 2 điểm nếu có 5 câu)
    score = round((correct_count / total_questions) * 10, 1)

    return {
        "correct_count": correct_count,
        "total_questions": total_questions,
        "total_score": score,
        "details": details
    }