# Google Form Tool Generator

Ứng dụng tự động tạo tools từ link Google Form

## Tính năng
- Dán link Google Form vào form
- Tự động parse và trích xuất thông tin
- Lưu vào PostgreSQL database
- Tạo tool để quản lý và xem form

## Công nghệ
- **Backend**: Python (FastAPI)
- **Database**: PostgreSQL
- **Deploy**: Vercel/Cloudflare
- **Frontend**: HTML/CSS/JavaScript

## Cài đặt

### 1. Cài đặt dependencies
```bash
pip install -r requirements.txt
```

### 2. Setup Database
Tạo file `.env` từ `.env.example` và cập nhật thông tin database:
```bash
cp .env.example .env
```

### 3. Chạy ứng dụng locally
```bash
uvicorn api.main:app --reload
```

Truy cập: http://localhost:8000

## Deploy lên Vercel

1. Cài đặt Vercel CLI:
```bash
npm i -g vercel
```

2. Deploy:
```bash
vercel
```

3. Thêm environment variables trên Vercel dashboard:
- `DATABASE_URL`: Connection string của PostgreSQL

## Sử dụng

1. Mở web interface
2. Dán link Google Form (ví dụ: https://docs.google.com/forms/d/e/1FAIpQLSc.../viewform)
3. Nhấn "Tạo Tool"
4. Hệ thống sẽ tự động parse và tạo tool

## Cấu trúc dự án
```
├── api/
│   ├── main.py          # FastAPI main application
│   └── __init__.py
├── models/
│   ├── database.py      # Database setup
│   └── schemas.py       # SQLAlchemy models
├── utils/
│   └── form_parser.py   # Google Form parser
├── static/
│   ├── index.html       # Frontend
│   ├── style.css
│   └── app.js
├── requirements.txt
├── vercel.json
└── .env.example
```
