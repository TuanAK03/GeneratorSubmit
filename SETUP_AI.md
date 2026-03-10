# 🤖 Cấu hình AI cho Google Forms Auto-Fill

## Tại sao cần AI?

Tool này sử dụng **Google Gemini AI** (100% miễn phí) để tạo câu trả lời thông minh dựa trên nội dung câu hỏi, thay vì dùng câu trả lời cứng (hard-coded).

**Ví dụ:**
- Câu hỏi: "Tên bạn là gì?" → AI trả lời: "Nguyễn Văn An"
- Câu hỏi: "Bạn có dị ứng gì không?" → AI trả lời: "Không có dị ứng"
- Câu hỏi: "Email của bạn?" → AI trả lời: "user123@gmail.com"

---

## 📝 Hướng dẫn lấy API Key MIỄN PHÍ (2 phút)

### Bước 1: Truy cập Google AI Studio
```
https://aistudio.google.com/app/apikey
```

### Bước 2: Đăng nhập
- Đăng nhập bằng tài khoản Google của bạn
- Nếu chưa có, tạo tài khoản Google miễn phí

### Bước 3: Tạo API Key
1. Bấm nút **"Create API Key"** (màu xanh)
2. Chọn project (hoặc tạo project mới)
3. API Key sẽ hiện ra (dạng: `AIzaSy...`)
4. Bấm **Copy** để copy API key

### Bước 4: Dán API Key vào file .env
1. Mở file `.env` trong thư mục project
2. Tìm dòng:
   ```
   GEMINI_API_KEY=your_api_key_here
   ```
3. Thay `your_api_key_here` bằng API key bạn vừa copy:
   ```
   GEMINI_API_KEY=AIzaSyC...your_actual_key_here
   ```
4. Lưu file

### Bước 5: Test AI
Chạy lệnh sau để kiểm tra:
```bash
python test_ai.py
```

Nếu thành công, bạn sẽ thấy:
```
[OK] AI da duoc cau hinh!
[OK] Tra loi: Nguyen Van A
```

---

## ✅ Xác nhận hoạt động

Sau khi cấu hình xong, chạy server:
```bash
python run.py
```

Mở trình duyệt: `http://localhost:8000`

Test với form Google của bạn - AI sẽ tự động tạo câu trả lời thông minh!

---

## 💡 Thông tin thêm

### Giới hạn miễn phí
- **60 requests/phút**
- **1500 requests/ngày**
- **1 triệu tokens/ngày**

→ Đủ để test và sử dụng cá nhân!

### Bảo mật
- API key là CÓ THỂ public (Google có rate limiting)
- Nhưng tốt nhất không share API key
- Mỗi người nên tạo key riêng

### Model sử dụng
- `gemini-1.5-flash-latest` - Nhanh, miễn phí
- Phiên bản mới nhất của Google

### Troubleshooting

**Lỗi: "AI CHUA DUOC CAU HINH"**
→ Kiểm tra file `.env` có GEMINI_API_KEY chưa

**Lỗi: 404 "model not found"**
→ API key không hợp lệ hoặc đã hết hạn
→ Tạo API key mới

**Lỗi: 429 "quota exceeded"**
→ Đã vượt q giới hạn miễn phí
→ Đợi 1 phút hoặc dùng API key khác

---

## 🎯 So sánh: Với AI vs Không AI

### Không dùng AI (hard-coded):
```
Câu hỏi: "Bạn có dị ứng gì không?"
Trả lời: "OK" ❌ (không đúng ngữ cảnh)
```

### Dùng AI:
```
Câu hỏi: "Bạn có dị ứng gì không?"
Trả lời: "Không có dị ứng" ✅ (thông minh, đúng ngữ cảnh)
```

---

## 📚 Link tham khảo

- Google AI Studio: https://aistudio.google.com/
- Gemini API Docs: https://ai.google.dev/
- Pricing: https://ai.google.dev/pricing
