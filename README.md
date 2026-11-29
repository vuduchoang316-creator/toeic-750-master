# TOEIC 750+ & Giao Tiếp Master (Full-Stack Web App)

Ứng dụng web học tiếng Anh hằng ngày theo lộ trình 180 ngày từ trình độ A2 lên 750+ TOEIC và giao tiếp thực tế, gồm đầy đủ **Backend (Python FastAPI + SQLAlchemy)** và **Frontend (HTML/Tailwind/JS)**.

## Cấu trúc thư mục
```text
toeic_750_fullstack/
├── backend/
│   ├── app/
│   │   ├── main.py          # RESTful API & phục vụ giao diện web
│   │   ├── database.py      # Kết nối SQLite / MySQL
│   │   ├── models.py        # Bảng UserProgress, Vocabulary, GrammarLesson, DailyTaskLog
│   │   ├── schemas.py       # Pydantic validation
│   │   ├── seed_data.py     # Dữ liệu khởi tạo từ vựng & ngữ pháp TOEIC
│   │   └── ai_service.py    # Sinh bài học mới mỗi ngày (Gemini API + Offline fallback)
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    └── index.html           # Giao diện học tập tương tác
```

## Hướng dẫn cài đặt và chạy trên máy tính

1. Mở Terminal / PowerShell tại thư mục `toeic_750_fullstack/backend`:
   ```bash
   cd backend
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. (Tùy chọn) Tạo file `.env` từ `.env.example`:
   - Mặc định hệ thống dùng **SQLite** (`toeic_master.db`) nên chạy ngay không cần cài thêm database. Nếu muốn dùng **MySQL**, đổi `DATABASE_URL=mysql+pymysql://user:pass@localhost:3306/toeic_db`.
   - Điền `GEMINI_API_KEY` nếu muốn AI tự động tạo bài học mới vô hạn mỗi ngày (nếu bỏ trống, hệ thống vẫn chạy mượt với kho dự phòng).

3. Khởi động server:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

4. Mở trình duyệt truy cập:
   - **Trang học tiếng Anh:** `http://127.0.0.1:8000`
   - **Tài liệu API (Swagger UI):** `http://127.0.0.1:8000/docs`
