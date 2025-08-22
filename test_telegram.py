#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test kết nối Telegram Bot
"""

import asyncio
import aiohttp
import json

# Cấu hình Telegram
TELEGRAM_TOKEN = "7581650289:AAFpcYzuxp1grrOKjZBV1HBx9AImvyilIt8"
TELEGRAM_CHAT_ID = "7159305763"
TELEGRAM_API_URL = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"

async def test_telegram_connection():
    """Test kết nối Telegram"""
    print("🔍 Đang test kết nối Telegram...")
    
    try:
        async with aiohttp.ClientSession() as session:
            # Test 1: Gửi tin nhắn đơn giản
            data = {
                'chat_id': TELEGRAM_CHAT_ID,
                'text': '🧪 Test kết nối Telegram Bot - Thời gian: ' + asyncio.get_event_loop().time().__str__()[:10],
                'parse_mode': 'HTML'
            }
            
            async with session.post(TELEGRAM_API_URL, json=data) as response:
                if response.status == 200:
                    result = await response.json()
                    if result.get('ok'):
                        print("✅ Kết nối Telegram thành công!")
                        print(f"📱 Tin nhắn đã gửi với message_id: {result['result']['message_id']}")
                        return True
                    else:
                        print(f"❌ Lỗi Telegram API: {result.get('description', 'Unknown error')}")
                        return False
                else:
                    print(f"❌ HTTP Error: {response.status}")
                    return False
                    
    except Exception as e:
        print(f"❌ Lỗi kết nối: {e}")
        return False

async def test_telegram_formats():
    """Test các định dạng tin nhắn Telegram"""
    print("\n📝 Đang test các định dạng tin nhắn...")
    
    test_messages = [
        {
            'text': '🆕 <b>Domain mới tìm thấy (0-100¥)</b>\n\n1. <b>example1.com</b> - 88¥\n2. <b>example2.cn</b> - 16¥',
            'description': 'Thông báo domain mới'
        },
        {
            'text': '💰 <b>Thay đổi giá domain (0-100¥)</b>\n\n1. <b>example1.com</b>\n   88¥ → 95¥ 📈',
            'description': 'Thông báo thay đổi giá'
        },
        {
            'text': '📊 <b>Báo cáo phiên #1</b>\n🆕 Domain mới: 5\n💰 Thay đổi giá: 2\n⏰ Thời gian: 12:05:00',
            'description': 'Báo cáo phiên'
        }
    ]
    
    try:
        async with aiohttp.ClientSession() as session:
            for i, msg in enumerate(test_messages, 1):
                print(f"\n📤 Gửi test {i}: {msg['description']}")
                
                data = {
                    'chat_id': TELEGRAM_CHAT_ID,
                    'text': msg['text'],
                    'parse_mode': 'HTML'
                }
                
                async with session.post(TELEGRAM_API_URL, json=data) as response:
                    if response.status == 200:
                        result = await response.json()
                        if result.get('ok'):
                            print(f"✅ Test {i} thành công")
                        else:
                            print(f"❌ Test {i} thất bại: {result.get('description')}")
                    else:
                        print(f"❌ Test {i} HTTP Error: {response.status}")
                
                await asyncio.sleep(1)  # Đợi 1 giây giữa các tin nhắn
                
    except Exception as e:
        print(f"❌ Lỗi khi test định dạng: {e}")

async def get_bot_info():
    """Lấy thông tin bot"""
    print("\n🤖 Đang lấy thông tin bot...")
    
    try:
        async with aiohttp.ClientSession() as session:
            url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/getMe"
            async with session.get(url) as response:
                if response.status == 200:
                    result = await response.json()
                    if result.get('ok'):
                        bot_info = result['result']
                        print(f"✅ Bot name: {bot_info['first_name']}")
                        print(f"✅ Bot username: @{bot_info['username']}")
                        print(f"✅ Bot ID: {bot_info['id']}")
                        return True
                    else:
                        print(f"❌ Lỗi lấy thông tin bot: {result.get('description')}")
                        return False
                else:
                    print(f"❌ HTTP Error: {response.status}")
                    return False
                    
    except Exception as e:
        print(f"❌ Lỗi khi lấy thông tin bot: {e}")
        return False

async def main():
    """Hàm chính"""
    print("🧪 Telegram Bot Test Tool")
    print("=" * 30)
    
    # Test 1: Kết nối cơ bản
    if not await test_telegram_connection():
        print("\n❌ Không thể kết nối Telegram. Vui lòng kiểm tra:")
        print("   - Token bot có đúng không")
        print("   - Chat ID có đúng không")
        print("   - Kết nối internet")
        return
    
    # Test 2: Lấy thông tin bot
    await get_bot_info()
    
    # Test 3: Test các định dạng tin nhắn
    await test_telegram_formats()
    
    print("\n✅ Hoàn thành test Telegram!")
    print("💡 Nếu tất cả test đều thành công, bot sẽ hoạt động bình thường.")

if __name__ == "__main__":
    asyncio.run(main())

