# 🚀 Google Form Tool Generator - Quick Start

## Tính năng chính

✨ **Dán link Google Form → Tự động tạo tool**

- Parse thông tin từ Google Form URL
- Lưu vào PostgreSQL database  
- Web interface đơn giản, dễ sử dụng
- REST API với FastAPI
- Ready to deploy lên Vercel/Cloudflare

---

## 🎯 Cài đặt nhanh (Windows)

### Option 1: Tự động với PowerShell

```powershell
.\setup.ps1
```

### Option 2: Manual

```powershell
# 1. Tạo virtual environment
python -m venv venv

# 2. Activate
.\venv\Scripts\Activate.ps1

# 3. Cài đặt dependencies
pip install -r requirements.txt

# 4. Copy .env file
Copy-Item .env.example .env

# 5. Update .env với database credentials của bạn
# Ví dụ: DATABASE_URL=postgresql://user:password@localhost:5432/dbname

# 6. Khởi tạo database
python init_db.py

# 7. Chạy server
python run.py
```

Server sẽ chạy tại: **http://localhost:8000**

---

## 🐳 Sử dụng Docker (Đơn giản nhất)

```bash
# Start everything
docker-compose up -d

# View logs
docker-compose logs -f app

# Stop
docker-compose down
```

Truy cập: **http://localhost:8000**

---

## 📖 Sử dụng

### Web Interface

1. Mở http://localhost:8000
2. Dán link Google Form vào ô input
   - Ví dụ: `https://docs.google.com/forms/d/e/1FAIpQLSc.../viewform`
3. Click **"Tạo Tool"**
4. Tool sẽ được tạo tự động!

### API Endpoints

**API Documentation**: http://localhost:8000/docs

**Tạo tool mới:**
```bash
curl -X POST http://localhost:8000/api/forms \
  -H "Content-Type: application/json" \
  -d '{"form_url": "https://docs.google.com/forms/d/..."}'
```

**Lấy danh sách tools:**
```bash
curl http://localhost:8000/api/forms
```

**Validate URL:**
```bash
curl -X POST http://localhost:8000/api/validate-form \
  -H "Content-Type: application/json" \
  -d '{"form_url": "https://docs.google.com/forms/d/..."}'
```

---

## 🌐 Deploy

### Vercel (Recommended)

```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
vercel
```

**Nhớ thêm DATABASE_URL vào Environment Variables trên Vercel!**

Chi tiết: Xem [DEPLOYMENT.md](DEPLOYMENT.md)

---

## 📁 Cấu trúc dự án

```
.
├── api/                # FastAPI application
│   └── main.py         # Main API endpoints
├── models/             # Database models
│   ├── database.py     # SQLAlchemy setup
│   └── schemas.py      # Pydantic schemas
├── utils/              # Utilities
│   └── form_parser.py  # Google Form parser
├── static/             # Frontend
│   ├── index.html      # Web interface
│   ├── style.css       # Styles
│   └── app.js          # JavaScript
├── requirements.txt    # Python dependencies
├── run.py              # Run server locally
├── init_db.py          # Initialize database
├── vercel.json         # Vercel config
└── docker-compose.yml  # Docker setup
```

---

## 🔧 Database Setup

### Local PostgreSQL

```sql
CREATE DATABASE google_forms_tools;
CREATE USER formuser WITH PASSWORD 'yourpassword';
GRANT ALL PRIVILEGES ON DATABASE google_forms_tools TO formuser;
```

Update `.env`:
```
DATABASE_URL=postgresql://formuser:yourpassword@localhost:5432/google_forms_tools
```

### Cloud PostgreSQL (Free tiers)

- **Neon**: https://neon.tech (Recommended)
- **Railway**: https://railway.app
- **Supabase**: https://supabase.com
- **ElephantSQL**: https://elephantsql.com

---

## 🎓 Examples

### Supported Google Form URLs

```
✅ https://docs.google.com/forms/d/e/1FAIpQLSc.../viewform
✅ https://docs.google.com/forms/d/1FAIpQLSc.../edit
✅ https://forms.gle/abcd1234
```

### Response Example

```json
{
  "id": 1,
  "form_url": "https://docs.google.com/forms/d/e/...",
  "form_id": "1FAIpQLSc...",
  "form_title": "Customer Feedback Form",
  "form_description": "Help us improve",
  "total_questions": 5,
  "created_at": "2026-03-09T10:00:00",
  "is_active": true
}
```

---

## 🐛 Troubleshooting

**Lỗi: Cannot connect to database**
- Kiểm tra PostgreSQL có đang chạy không
- Kiểm tra DATABASE_URL trong `.env`
- Test connection: `psql $DATABASE_URL`

**Lỗi: Module not found**
- Activate virtual environment
- Reinstall: `pip install -r requirements.txt`

**Port 8000 đã được sử dụng**
- Đổi port trong `run.py`: `port=8001`

---

## 📊 Tech Stack

- **Backend**: Python 3.11, FastAPI
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy
- **Frontend**: HTML, CSS, JavaScript (Vanilla)
- **Deploy**: Vercel, Cloudflare Pages, Docker

---

## 📝 TODO / Future Features

- [ ] Authentication & Authorization
- [ ] Form response analytics
- [ ] Export data to CSV/Excel
- [ ] Email notifications
- [ ] Webhook support
- [ ] Form templates library

---

## 📄 License

MIT License - Free to use and modify

---

## 💬 Support

Issues? Questions?
- Check [DEPLOYMENT.md](DEPLOYMENT.md) for deployment help
- Review [README.md](README.md) for detailed docs
- Open an issue on GitHub

---

**Happy coding! 🎉**
