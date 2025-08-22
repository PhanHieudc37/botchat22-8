import sqlite3
import asyncio
import aiohttp
from datetime import datetime

# Cấu hình Telegram
TELEGRAM_TOKEN = "7581650289:AAFpcYzuxp1grrOKjZBV1HBx9AImvyilIt8"
TELEGRAM_CHAT_ID = "7159305763"
TELEGRAM_API_URL = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"

def init_test_database():
    """Khởi tạo database test"""
    conn = sqlite3.connect('test_domain.db')
    cursor = conn.cursor()
    
    # Tạo bảng domains
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS domains (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            price TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tạo bảng price_history
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS price_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            domain_name TEXT NOT NULL,
            old_price TEXT,
            new_price TEXT NOT NULL,
            change_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()
    print("✅ Đã khởi tạo database test")

def add_test_domains():
    """Thêm domain test vào database"""
    conn = sqlite3.connect('test_domain.db')
    cursor = conn.cursor()
    
    test_domains = [
        ('example1.com', '88'),
        ('example2.cn', '150'),
        ('demo-site.net', '299'),
        ('test-domain.org', '500'),
        ('sample.co', '1200')
    ]
    
    for name, price in test_domains:
        try:
            cursor.execute(
                "INSERT INTO domains (name, price) VALUES (?, ?)",
                (name, price)
            )
            print(f"✅ Đã thêm: {name} - {price}¥")
        except sqlite3.IntegrityError:
            print(f"⚠️  Domain đã tồn tại: {name}")
    
    conn.commit()
    conn.close()
    print("✅ Hoàn thành thêm domain test")

def simulate_price_changes():
    """Mô phỏng thay đổi giá"""
    conn = sqlite3.connect('test_domain.db')
    cursor = conn.cursor()
    
    # Lấy tất cả domain
    cursor.execute("SELECT name, price FROM domains")
    domains = cursor.fetchall()
    
    changes_made = []
    
    for name, current_price in domains:
        # Tạo giá mới ngẫu nhiên
        import random
        old_price = int(current_price)
        new_price = old_price + random.randint(-50, 100)
        if new_price < 10:
            new_price = 10
        
        if new_price != old_price:
            # Cập nhật giá mới
            cursor.execute(
                "UPDATE domains SET price = ?, updated_at = CURRENT_TIMESTAMP WHERE name = ?",
                (str(new_price), name)
            )
            
            # Lưu lịch sử thay đổi
            cursor.execute(
                "INSERT INTO price_history (domain_name, old_price, new_price) VALUES (?, ?, ?)",
                (name, str(old_price), str(new_price))
            )
            
            changes_made.append({
                'name': name,
                'old_price': str(old_price),
                'new_price': str(new_price)
            })
            
            print(f"💰 {name}: {old_price}¥ → {new_price}¥")
    
    conn.commit()
    conn.close()
    
    return changes_made

async def send_price_change_notification(price_changes):
    """Gửi thông báo thay đổi giá qua Telegram"""
    if not price_changes:
        print("ℹ️  Không có thay đổi giá nào")
        return
    
    message = f"💰 <b>Thay đổi giá domain (TEST)</b>\n\n"
    
    for i, change in enumerate(price_changes, 1):
        old_price = change['old_price']
        new_price = change['new_price']
        price_diff = int(new_price) - int(old_price)
        arrow = "📈" if price_diff > 0 else "📉"
        
        message += f"{i}. <b>{change['name']}</b>\n"
        message += f"   {old_price}¥ → {new_price}¥ {arrow}\n\n"
    
    try:
        async with aiohttp.ClientSession() as session:
            data = {
                'chat_id': TELEGRAM_CHAT_ID,
                'text': message,
                'parse_mode': 'HTML'
            }
            
            async with session.post(TELEGRAM_API_URL, json=data) as response:
                if response.status == 200:
                    result = await response.json()
                    if result.get('ok'):
                        print("✅ Đã gửi thông báo thay đổi giá qua Telegram")
                    else:
                        print(f"❌ Lỗi Telegram: {result.get('description')}")
                else:
                    print(f"❌ HTTP Error: {response.status}")
                    
    except Exception as e:
        print(f"❌ Lỗi gửi Telegram: {e}")

def show_database_stats():
    """Hiển thị thống kê database"""
    conn = sqlite3.connect('test_domain.db')
    cursor = conn.cursor()
    
    # Tổng số domain
    cursor.execute("SELECT COUNT(*) FROM domains")
    total_domains = cursor.fetchone()[0]
    
    # Tổng số thay đổi giá
    cursor.execute("SELECT COUNT(*) FROM price_history")
    total_changes = cursor.fetchone()[0]
    
    # Domain có giá cao nhất
    cursor.execute("SELECT name, price FROM domains ORDER BY CAST(price AS INTEGER) DESC LIMIT 1")
    highest = cursor.fetchone()
    
    # Domain có giá thấp nhất
    cursor.execute("SELECT name, price FROM domains ORDER BY CAST(price AS INTEGER) ASC LIMIT 1")
    lowest = cursor.fetchone()
    
    print("\n📊 Thống kê Database:")
    print(f"   Tổng domain: {total_domains}")
    print(f"   Tổng thay đổi giá: {total_changes}")
    if highest:
        print(f"   Giá cao nhất: {highest[0]} - {highest[1]}¥")
    if lowest:
        print(f"   Giá thấp nhất: {lowest[0]} - {lowest[1]}¥")
    
    conn.close()

def show_price_history():
    """Hiển thị lịch sử thay đổi giá"""
    conn = sqlite3.connect('test_domain.db')
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT domain_name, old_price, new_price, change_time 
        FROM price_history 
        ORDER BY change_time DESC 
        LIMIT 10
    """)
    
    history = cursor.fetchall()
    
    if history:
        print("\n📈 Lịch sử thay đổi giá gần đây:")
        for domain, old_price, new_price, change_time in history:
            price_diff = int(new_price) - int(old_price)
            arrow = "📈" if price_diff > 0 else "📉"
            print(f"   {domain}: {old_price}¥ → {new_price}¥ {arrow} ({change_time})")
    else:
        print("\nℹ️  Chưa có lịch sử thay đổi giá")
    
    conn.close()

async def main():
    """Hàm chính"""
    print("🧪 Test Price Tracking Tool")
    print("=" * 30)
    
    # Bước 1: Khởi tạo database
    init_test_database()
    
    # Bước 2: Thêm domain test
    add_test_domains()
    
    # Bước 3: Hiển thị thống kê ban đầu
    show_database_stats()
    
    # Bước 4: Mô phỏng thay đổi giá
    print("\n🔄 Đang mô phỏng thay đổi giá...")
    price_changes = simulate_price_changes()
    
    # Bước 5: Gửi thông báo Telegram
    if price_changes:
        await send_price_change_notification(price_changes)
    
    # Bước 6: Hiển thị thống kê sau thay đổi
    show_database_stats()
    
    # Bước 7: Hiển thị lịch sử
    show_price_history()
    
    print("\n✅ Hoàn thành test price tracking!")
    print("💡 Database test được lưu trong: test_domain.db")

if __name__ == "__main__":
    asyncio.run(main())
