#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script khởi động Bot Domain 24/7
Quản lý và theo dõi trạng thái bot
"""

import subprocess
import os
import signal
import psutil
import sys
import time

def find_bot_processes():
    """Tìm tất cả process bot_24_7.py đang chạy"""
    bot_processes = []
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            if proc.info['cmdline'] and 'bot_24_7.py' in ' '.join(proc.info['cmdline']):
                bot_processes.append(proc)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return bot_processes

def start_bot():
    """Khởi động bot"""
    bot_processes = find_bot_processes()
    if bot_processes:
        print("❌ Bot đã đang chạy!")
        for proc in bot_processes:
            print(f"   PID: {proc.pid}")
        return
    
    try:
        print("🚀 Đang khởi động Bot Domain 24/7...")
        # Chạy bot trong background
        process = subprocess.Popen(
            [sys.executable, 'bot_24_7.py'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            creationflags=subprocess.CREATE_NEW_CONSOLE
        )
        
        # Đợi một chút để kiểm tra xem bot có khởi động thành công không
        time.sleep(3)
        
        # Kiểm tra lại
        bot_processes = find_bot_processes()
        if bot_processes:
            print("✅ Bot đã khởi động thành công!")
            for proc in bot_processes:
                print(f"   PID: {proc.pid}")
        else:
            print("❌ Không thể khởi động bot")
            
    except Exception as e:
        print(f"❌ Lỗi khi khởi động bot: {e}")

def stop_bot():
    """Dừng bot"""
    bot_processes = find_bot_processes()
    if not bot_processes:
        print("❌ Bot không đang chạy!")
        return
    
    print("🛑 Đang dừng Bot Domain 24/7...")
    for proc in bot_processes:
        try:
            print(f"   Đang dừng process PID: {proc.pid}")
            proc.terminate()
            proc.wait(timeout=10)
            print(f"   ✅ Đã dừng process PID: {proc.pid}")
        except psutil.TimeoutExpired:
            print(f"   ⚠️ Process PID: {proc.pid} không phản hồi, đang force kill...")
            proc.kill()
        except Exception as e:
            print(f"   ❌ Lỗi khi dừng process PID: {proc.pid}: {e}")
    
    print("✅ Đã dừng tất cả bot processes")

def restart_bot():
    """Khởi động lại bot"""
    print("🔄 Đang khởi động lại Bot Domain 24/7...")
    stop_bot()
    time.sleep(2)
    start_bot()

def status_bot():
    """Kiểm tra trạng thái bot"""
    bot_processes = find_bot_processes()
    if not bot_processes:
        print("❌ Bot không đang chạy")
        return
    
    print("✅ Bot đang chạy:")
    for proc in bot_processes:
        try:
            print(f"   PID: {proc.pid}")
            print(f"   Thời gian chạy: {time.time() - proc.create_time():.0f} giây")
            print(f"   CPU: {proc.cpu_percent()}%")
            print(f"   Memory: {proc.memory_info().rss / 1024 / 1024:.1f} MB")
        except Exception as e:
            print(f"   ❌ Không thể lấy thông tin process: {e}")

def logs_bot():
    """Xem logs của bot"""
    log_file = 'bot_24_7.log'
    if not os.path.exists(log_file):
        print("❌ Không tìm thấy file log")
        return
    
    try:
        print("📋 Logs gần đây của Bot Domain 24/7:")
        print("-" * 50)
        
        # Đọc 20 dòng cuối cùng
        with open(log_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            for line in lines[-20:]:
                print(line.strip())
                
    except Exception as e:
        print(f"❌ Lỗi khi đọc file log: {e}")

def main():
    if len(sys.argv) < 2:
        print("🤖 Bot Domain 24/7 Manager")
        print("Cách sử dụng:")
        print("  python start_bot_24_7.py start    - Khởi động bot")
        print("  python start_bot_24_7.py stop     - Dừng bot")
        print("  python start_bot_24_7.py restart  - Khởi động lại bot")
        print("  python start_bot_24_7.py status   - Kiểm tra trạng thái")
        print("  python start_bot_24_7.py logs     - Xem logs")
        return
    
    command = sys.argv[1].lower()
    
    if command == 'start':
        start_bot()
    elif command == 'stop':
        stop_bot()
    elif command == 'restart':
        restart_bot()
    elif command == 'status':
        status_bot()
    elif command == 'logs':
        logs_bot()
    else:
        print(f"❌ Lệnh không hợp lệ: {command}")

if __name__ == "__main__":
    main()

