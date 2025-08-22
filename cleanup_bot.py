import psutil
import os
import sys

def cleanup_bot_processes():
    """Dọn dẹp tất cả process của bot_24_7.py"""
    print("🧹 Đang dọn dẹp tất cả process Bot Domain 24/7...")
    
    killed_count = 0
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            if proc.info['cmdline'] and 'bot_24_7.py' in ' '.join(proc.info['cmdline']):
                print(f"Đang kill process: {proc.pid} (bot_24_7.py)")
                proc.kill()
                killed_count += 1
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    
    if killed_count == 0:
        print("✅ Không có process bot nào đang chạy")
    else:
        print(f"✅ Đã kill {killed_count} process bot")

def cleanup_python_processes():
    """Dọn dẹp tất cả process Python (cẩn thận!)"""
    print("⚠️  CẢNH BÁO: Đang dọn dẹp TẤT CẢ process Python...")
    print("Điều này có thể ảnh hưởng đến các chương trình Python khác!")
    
    confirm = input("Bạn có chắc chắn muốn tiếp tục? (y/N): ")
    if confirm.lower() != 'y':
        print("❌ Đã hủy")
        return
    
    killed_count = 0
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            if 'python' in proc.info['name'].lower():
                cmdline = ' '.join(proc.info['cmdline']) if proc.info['cmdline'] else ''
                print(f"Đang kill process: {proc.pid} ({cmdline[:50]}...)")
                proc.kill()
                killed_count += 1
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    
    print(f"✅ Đã kill {killed_count} process Python")

def main():
    if len(sys.argv) < 2:
        print("🧹 Bot Cleanup Tool")
        print("=" * 20)
        print("Cách sử dụng:")
        print("  python cleanup_bot.py bot     - Dọn dẹp chỉ process bot")
        print("  python cleanup_bot.py all     - Dọn dẹp tất cả process Python")
        return
    
    command = sys.argv[1].lower()
    
    if command == 'bot':
        cleanup_bot_processes()
    elif command == 'all':
        cleanup_python_processes()
    else:
        print(f"❌ Lệnh không hợp lệ: {command}")
        print("Sử dụng: bot, all")

if __name__ == "__main__":
    main()
