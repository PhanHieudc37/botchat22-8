# 🤖 Hướng dẫn sử dụng Bot Domain 24/7

## 📋 Tổng quan
Bot Domain 24/7 là một chương trình tự động thu thập dữ liệu domain từ website 22.cn và gửi thông báo qua Telegram khi phát hiện domain mới hoặc thay đổi giá.

## 🚀 Tính năng chính
- ✅ Thu thập domain từ 6 khoảng giá khác nhau (0-5000¥)
- ✅ Phát hiện domain mới và gửi thông báo Telegram
- ✅ Theo dõi thay đổi giá domain và gửi thông báo
- ✅ Chạy liên tục 24/7 với chu kỳ quét 5 phút
- ✅ Lưu trữ dữ liệu trong SQLite database
- ✅ Ghi log chi tiết hoạt động
- ✅ Quản lý process dễ dàng

## 📁 Cấu trúc file
```
Bot22CC/
├── bot_24_7.py          # Bot chính chạy 24/7
├── start_bot_24_7.py    # Quản lý bot (start/stop/restart)
├── cleanup_bot.py       # Dọn dẹp process
├── 22cn.py             # Script thu thập dữ liệu cơ bản
├── domain.db           # Database SQLite
├── bot_24_7.log        # File log hoạt động
└── requirements.txt    # Dependencies
```

## 🛠️ Cài đặt

### 1. Cài đặt dependencies
```bash
pip install -r requirements.txt
```

### 2. Cài đặt Playwright browsers
```bash
playwright install chromium
```

## 🎯 Cách sử dụng

### Khởi động bot
```bash
python start_bot_24_7.py start
```

### Dừng bot
```bash
python start_bot_24_7.py stop
```

### Khởi động lại bot
```bash
python start_bot_24_7.py restart
```

### Xem trạng thái
```bash
python start_bot_24_7.py status
```

### Xem log gần đây
```bash
python start_bot_24_7.py logs
```

### Dọn dẹp process
```bash
python cleanup_bot.py bot
```

## 📊 Database Schema

### Bảng `domains`
- `id`: ID tự động
- `name`: Tên domain (UNIQUE)
- `price`: Giá hiện tại
- `created_at`: Thời gian tạo
- `updated_at`: Thời gian cập nhật

### Bảng `price_history`
- `id`: ID tự động
- `domain_name`: Tên domain
- `old_price`: Giá cũ
- `new_price`: Giá mới
- `change_time`: Thời gian thay đổi

### Bảng `bot_activity`
- `id`: ID tự động
- `session_number`: Số phiên
- `domains_found`: Số domain mới tìm thấy
- `price_changes`: Số thay đổi giá
- `session_start`: Thời gian bắt đầu phiên
- `session_end`: Thời gian kết thúc phiên
- `status`: Trạng thái phiên (running/completed/error)

## 📱 Thông báo Telegram

### Thông báo khởi động
```
🤖 Bot Domain 24/7 đã khởi động
⏰ Thời gian: 2025-08-22 12:00:00
🔄 Quét mỗi: 5 phút
📊 Phiên: #1
```

### Thông báo domain mới
```
🆕 Domain mới tìm thấy (0-100¥)

1. example1.com - 88¥
2. example2.cn - 16¥
3. demo-site.org - 45¥
```

### Thông báo thay đổi giá
```
💰 Thay đổi giá domain (0-100¥)

1. example1.com
   88¥ → 95¥ 📈

2. example2.cn
   16¥ → 12¥ 📉
```

### Báo cáo phiên
```
📊 Báo cáo phiên #1
🆕 Domain mới: 5
💰 Thay đổi giá: 2
⏰ Thời gian: 12:05:00
```

## ⚙️ Cấu hình

### Thay đổi chu kỳ quét
Trong file `bot_24_7.py`, thay đổi dòng:
```python
self.wait_minutes = 5  # Quét mỗi 5 phút
```

### Thay đổi thông tin Telegram
Trong file `bot_24_7.py`, thay đổi:
```python
self.telegram_token = "YOUR_BOT_TOKEN"
self.telegram_chat_id = "YOUR_CHAT_ID"
```

### Thay đổi thông tin đăng nhập
Trong file `bot_24_7.py`, thay đổi:
```python
await self.human_like_typing(page, "#input_register", "YOUR_USERNAME")
await self.human_like_typing(page, "#input_registera", "YOUR_PASSWORD")
```

## 🔧 Xử lý sự cố

### Bot không đăng nhập được
1. Kiểm tra thông tin đăng nhập
2. Thử chạy `22cn.py` trước để test
3. Kiểm tra kết nối internet

### Bot bị lỗi và dừng
1. Kiểm tra log: `python start_bot_24_7.py logs`
2. Dọn dẹp process: `python cleanup_bot.py bot`
3. Khởi động lại: `python start_bot_24_7.py restart`

### Nhiều process bot chạy cùng lúc
```bash
python cleanup_bot.py bot
python start_bot_24_7.py start
```

### Bot không gửi được Telegram
1. Kiểm tra token và chat_id
2. Kiểm tra kết nối internet
3. Test Telegram: `python test_telegram.py`

## 📈 Monitoring

### Xem thống kê database
```python
import sqlite3

conn = sqlite3.connect('domain.db')
cursor = conn.cursor()

# Tổng số domain
cursor.execute("SELECT COUNT(*) FROM domains")
total_domains = cursor.fetchone()[0]

# Tổng số thay đổi giá
cursor.execute("SELECT COUNT(*) FROM price_history")
total_changes = cursor.fetchone()[0]

print(f"Tổng domain: {total_domains}")
print(f"Tổng thay đổi giá: {total_changes}")
```

### Export dữ liệu ra CSV
```python
import pandas as pd
import sqlite3

conn = sqlite3.connect('domain.db')
df = pd.read_sql_query("SELECT * FROM domains", conn)
df.to_csv('domains_export.csv', index=False)
```

## 🔒 Bảo mật
- Không chia sẻ token Telegram
- Không commit thông tin đăng nhập lên git
- Sử dụng file .env để lưu thông tin nhạy cảm

## 📞 Hỗ trợ
Nếu gặp vấn đề, hãy:
1. Kiểm tra log file `bot_24_7.log`
2. Chạy `python start_bot_24_7.py status`
3. Dọn dẹp và khởi động lại bot
