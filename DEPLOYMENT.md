# Hướng Dẫn Deploy

## 🚀 Deploy lên Vercel

### Chuẩn bị

1. Tạo tài khoản trên [Vercel](https://vercel.com)
2. Có PostgreSQL database (có thể dùng [Neon](https://neon.tech), [Railway](https://railway.app), hoặc [Supabase](https://supabase.com))

### Bước 1: Cài đặt Vercel CLI

```bash
npm install -g vercel
```

### Bước 2: Login vào Vercel

```bash
vercel login
```

### Bước 3: Deploy

```bash
vercel
```

Hoặc deploy production:

```bash
vercel --prod
```

### Bước 4: Thêm Environment Variables

Trên Vercel Dashboard:

1. Vào project của bạn
2. Settings → Environment Variables
3. Thêm các biến:
   - `DATABASE_URL`: Connection string PostgreSQL của bạn
   - Ví dụ: `postgresql://user:password@host:5432/dbname`

### Bước 5: Redeploy

Sau khi thêm environment variables, trigger một deployment mới:

```bash
vercel --prod
```

---

## ☁️ Deploy lên Cloudflare Pages (với Workers)

### Chuẩn bị

1. Tạo tài khoản [Cloudflare](https://cloudflare.com)
2. Cài đặt [Wrangler CLI](https://developers.cloudflare.com/workers/wrangler/)

```bash
npm install -g wrangler
```

### Bước 1: Login

```bash
wrangler login
```

### Bước 2: Tạo wrangler.toml

File này đã có sẵn trong project.

### Bước 3: Setup Database

Cloudflare Workers tốt nhất với:
- Cloudflare D1 (SQLite)
- External PostgreSQL (Neon, Railway)

Nếu dùng PostgreSQL external, thêm vào wrangler.toml:

```toml
[vars]
DATABASE_URL = "postgresql://..."
```

### Bước 4: Deploy

```bash
wrangler publish
```

---

## 🐳 Deploy với Docker

### Chạy với Docker Compose

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Deploy lên Cloud với Docker

**DigitalOcean App Platform:**

1. Tạo App mới
2. Connect GitHub repository
3. Chọn Dockerfile
4. Thêm PostgreSQL như managed database
5. Deploy

**Google Cloud Run:**

```bash
# Build image
gcloud builds submit --tag gcr.io/PROJECT_ID/google-forms-tool

# Deploy
gcloud run deploy google-forms-tool \
  --image gcr.io/PROJECT_ID/google-forms-tool \
  --platform managed \
  --set-env-vars DATABASE_URL="postgresql://..."
```

---

## 📊 PostgreSQL Database Options

### 1. Neon (Recommended for Vercel)
- Free tier: 500MB storage
- Serverless, auto-scaling
- URL: https://neon.tech

### 2. Railway
- Free tier với $5 credit/month
- Rất dễ setup
- URL: https://railway.app

### 3. Supabase
- Free tier với 500MB database
- Cung cấp PostgreSQL + many other features
- URL: https://supabase.com

### 4. ElephantSQL
- Free tier: 20MB
- Chỉ PostgreSQL
- URL: https://www.elephantsql.com

---

## 🔧 Troubleshooting

### Lỗi: Cannot connect to database

Kiểm tra:
1. DATABASE_URL có đúng format không?
2. Database có cho phép connections từ external IPs?
3. Firewall rules có block không?

### Lỗi: Module not found

Đảm bảo `requirements.txt` có đầy đủ dependencies:

```bash
pip freeze > requirements.txt
```

### Lỗi: Static files not found

Trên Vercel, kiểm tra `vercel.json` config cho static files routing.

---

## 📝 Production Checklist

- [ ] Setup PostgreSQL database
- [ ] Add DATABASE_URL environment variable
- [ ] Test API endpoints
- [ ] Setup CORS cho production domain
- [ ] Enable HTTPS
- [ ] Setup monitoring (optional)
- [ ] Setup backup cho database (recommended)

---

## 🎯 Performance Tips

1. **Database Connection Pooling**: Thêm `?pool_size=10` vào DATABASE_URL
2. **Caching**: Implement Redis cho frequently accessed data
3. **CDN**: Dùng Cloudflare CDN cho static files

---

## 📞 Support

Nếu gặp vấn đề, check:
- Logs trên hosting platform
- Database connection status
- Environment variables configuration
