import asyncio
import sqlite3
import logging
import signal
import sys
import time
import random
import aiohttp
from playwright.async_api import async_playwright
from datetime import datetime

# Cấu hình logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot_24_7.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

class DomainBot24_7:
    def __init__(self):
        self.is_running = True
        self.session_count = 0
        self.total_domains_found = 0
        self.total_price_changes = 0
        self.start_time = datetime.now()
        self.wait_minutes = 5  # Quét mỗi 5 phút
        
        # Cấu hình Telegram
        self.telegram_token = "7581650289:AAFpcYzuxp1grrOKjZBV1HBx9AImvyilIt8"
        self.telegram_chat_id = "7159305763"
        self.telegram_api_url = f"https://api.telegram.org/bot{self.telegram_token}/sendMessage"
        
        # Khởi tạo cơ sở dữ liệu
        self.init_database()
        
        # Thiết lập xử lý tín hiệu
        self.setup_signal_handlers()
    
    def init_database(self):
        """Khởi tạo cơ sở dữ liệu SQLite"""
        conn = sqlite3.connect('domain.db')
        cursor = conn.cursor()
        
        # Bảng domains
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS domains (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                price TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Bảng price_history để theo dõi thay đổi giá
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS price_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                domain_name TEXT NOT NULL,
                old_price TEXT,
                new_price TEXT NOT NULL,
                change_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (domain_name) REFERENCES domains (name)
            )
        ''')
        
        # Bảng bot_activity để theo dõi hoạt động bot
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bot_activity (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_number INTEGER NOT NULL,
                domains_found INTEGER DEFAULT 0,
                price_changes INTEGER DEFAULT 0,
                session_start TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                session_end TIMESTAMP,
                status TEXT DEFAULT 'running'
            )
        ''')
        
        conn.commit()
        conn.close()
        logging.info("Đã khởi tạo cơ sở dữ liệu domain.db với bảng theo dõi giá và hoạt động bot")
    
    def setup_signal_handlers(self):
        """Thiết lập xử lý tín hiệu để dừng bot an toàn"""
        def signal_handler(signum, frame):
            logging.info("Nhận tín hiệu dừng, đang tắt bot...")
            self.is_running = False
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
    
    async def send_telegram_message(self, message):
        """Gửi tin nhắn đến Telegram"""
        try:
            async with aiohttp.ClientSession() as session:
                data = {
                    'chat_id': self.telegram_chat_id,
                    'text': message,
                    'parse_mode': 'HTML'
                }
                async with session.post(self.telegram_api_url, json=data) as response:
                    if response.status == 200:
                        logging.info("✅ Đã gửi tin nhắn Telegram thành công")
                        return True
                    else:
                        logging.error(f"❌ Lỗi gửi Telegram: {response.status}")
                        return False
        except Exception as e:
            logging.error(f"❌ Lỗi gửi Telegram: {e}")
            return False
    
    async def send_bot_status(self, status_type, data=None):
        """Gửi thông báo trạng thái bot"""
        if status_type == "start":
            message = f"🤖 <b>Bot Domain 24/7 đã khởi động</b>\n"
            message += f"⏰ Thời gian: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            message += f"🔄 Quét mỗi: {self.wait_minutes} phút\n"
            message += f"📊 Phiên: #{self.session_count + 1}"
        
        elif status_type == "session_report":
            domains_found = data.get('domains_found', 0)
            price_changes = data.get('price_changes', 0)
            message = f"📊 <b>Báo cáo phiên #{self.session_count}</b>\n"
            message += f"🆕 Domain mới: {domains_found}\n"
            message += f"💰 Thay đổi giá: {price_changes}\n"
            message += f"⏰ Thời gian: {datetime.now().strftime('%H:%M:%S')}"
        
        elif status_type == "stop":
            runtime = datetime.now() - self.start_time
            hours = runtime.total_seconds() // 3600
            minutes = (runtime.total_seconds() % 3600) // 60
            message = f"🛑 <b>Bot Domain 24/7 đã dừng</b>\n"
            message += f"⏱️ Thời gian chạy: {int(hours)}h {int(minutes)}m\n"
            message += f"📈 Tổng domain tìm thấy: {self.total_domains_found}\n"
            message += f"💰 Tổng thay đổi giá: {self.total_price_changes}\n"
            message += f"🔄 Tổng số phiên: {self.session_count}"
        
        await self.send_telegram_message(message)
    
    def random_delay(self, min_seconds=1, max_seconds=3):
        """Tạo độ trễ ngẫu nhiên giống hành vi người dùng"""
        time.sleep(random.uniform(min_seconds, max_seconds))
    
    async def human_like_typing(self, page, selector, text):
        """Gõ text giống người thật"""
        await page.click(selector)
        await page.fill(selector, "")
        for char in text:
            await page.type(selector, char)
            await asyncio.sleep(random.uniform(0.05, 0.15))
    
    async def setup_browser(self):
        """Thiết lập trình duyệt với các biện pháp chống bot"""
        playwright = await async_playwright().start()
        
        # Cấu hình trình duyệt
        browser = await playwright.chromium.launch(
            headless=False,  # Hiển thị trình duyệt để debug
            args=[
                '--no-sandbox',
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--disable-extensions',
                '--disable-plugins',
                '--disable-web-security',
                '--disable-features=VizDisplayCompositor',
                '--disable-ipc-flooding-protection',
                '--disable-renderer-backgrounding',
                '--disable-background-timer-throttling',
                '--disable-backgrounding-occluded-windows',
                '--disable-client-side-phishing-detection',
                '--disable-component-extensions-with-background-pages',
                '--disable-default-apps',
                '--disable-domain-reliability',
                '--disable-features=TranslateUI',
                '--disable-hang-monitor',
                '--disable-prompt-on-repost',
                '--disable-sync',
                '--force-color-profile=srgb',
                '--metrics-recording-only',
                '--no-first-run',
                '--password-store=basic',
                '--use-mock-keychain',
                '--hide-scrollbars',
                '--mute-audio',
                '--no-zygote',
                '--disable-gpu',
                '--disable-software-rasterizer',
                '--disable-background-networking',
                '--disable-translate',
                '--safebrowsing-disable-auto-update',
                '--ignore-certificate-errors',
                '--ignore-ssl-errors',
                '--ignore-certificate-errors-spki-list'
            ]
        )
        
        context = await browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            locale='zh-CN',
            timezone_id='Asia/Shanghai',
            extra_http_headers={
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
                'Accept-Encoding': 'gzip, deflate, br',
                'DNT': '1',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'none',
                'Sec-Fetch-User': '?1',
                'Cache-Control': 'max-age=0'
            }
        )
        
        # Thêm script để ẩn các dấu hiệu automation
        await context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined,
            });
            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5],
            });
            Object.defineProperty(navigator, 'languages', {
                get: () => ['zh-CN', 'zh', 'en'],
            });
            Object.defineProperty(navigator, 'automation', {
                get: () => undefined,
            });
            window.chrome = {
                runtime: {},
            };
        """)
        
        page = await context.new_page()
        return playwright, browser, context, page
    
    async def login(self, page):
        """Đăng nhập vào 22.cn"""
        try:
            logging.info("Đang mở trang đăng nhập...")
            await page.goto("https://my.22.cn/")
            self.random_delay(2, 4)
            
            # Nhập thông tin đăng nhập
            await self.human_like_typing(page, "#input_register", "15212172775")
            self.random_delay(1, 2)
            
            await self.human_like_typing(page, "#input_registera", "291631..")
            self.random_delay(1, 2)
            
            # Click nút đăng nhập
            await page.click("#denglu_button")
            self.random_delay(3, 5)
            
            # Kiểm tra đăng nhập thành công
            try:
                await page.wait_for_selector("a[href='https://i.22.cn']", timeout=10000)
                logging.info("✅ Đăng nhập thành công")
                return True
            except:
                logging.error("❌ Đăng nhập thất bại hoặc cần xác thực thêm")
                return False
                
        except Exception as e:
            logging.error(f"Lỗi khi đăng nhập: {e}")
            return False
    
    async def navigate_to_domain_page(self, page):
        """Chuyển đến trang domain"""
        try:
            await page.goto("https://am.22.cn/ykj/")
            self.random_delay(2, 4)
            logging.info("✅ Đã chuyển đến trang domain")
            return True
        except Exception as e:
            logging.error(f"Lỗi khi chuyển trang: {e}")
            return False
    
    async def configure_search(self, page, min_price, max_price):
        """Cấu hình tìm kiếm domain"""
        try:
            # Chọn registrar "爱名网"
            await page.select_option("#registrar", "1")
            self.random_delay(1, 2)
            
            # Nhập giá tối thiểu
            await page.fill("#txtMinPrice", str(min_price))
            self.random_delay(1, 2)
            
            # Nhập giá tối đa
            await page.fill("#txtMaxPrice", str(max_price))
            self.random_delay(1, 2)
            
            # Click nút tìm kiếm
            await page.click("#btn_search")
            self.random_delay(3, 5)
            
            # Chọn hiển thị 200 kết quả mỗi trang
            await page.click("a[name='a_change_pagecount'][data='200']")
            self.random_delay(2, 4)
            
            logging.info(f"✅ Đã cấu hình tìm kiếm: {min_price}-{max_price}¥")
            return True
            
        except Exception as e:
            logging.error(f"Lỗi khi cấu hình tìm kiếm: {e}")
            return False
    
    def extract_price(self, price_text):
        """Trích xuất giá từ text"""
        if not price_text:
            return "0"
        
        # Loại bỏ ký tự ¥ và khoảng trắng
        price = price_text.replace('￥', '').replace('¥', '').strip()
        
        # Chỉ lấy số
        import re
        numbers = re.findall(r'\d+', price)
        if numbers:
            return numbers[0]
        return "0"
    
    async def scrape_domains(self, page, price_range):
        """Thu thập dữ liệu domain từ tất cả các trang"""
        try:
            all_domains = []
            current_page = 1
            
            while True:
                # Đợi bảng kết quả xuất hiện
                await page.wait_for_selector("#buynow_list", timeout=30000)
                self.random_delay(2, 4)
                
                # Kiểm tra xem có dữ liệu không
                rows_count = await page.evaluate("""
                    () => {
                        const rows = document.querySelectorAll('#buynow_list tr');
                        return rows.length;
                    }
                """)
                
                if rows_count == 0:
                    if current_page == 1:
                        logging.warning(f"Không tìm thấy domain nào trong khoảng giá {price_range}")
                    break
                
                logging.info(f"Trang {current_page}: Tìm thấy {rows_count} dòng dữ liệu domain trong khoảng giá {price_range}")
                
                # Thu thập dữ liệu từ bảng hiện tại
                domains_data = await page.evaluate("""
                    () => {
                        const rows = document.querySelectorAll('#buynow_list tr');
                        const domains = [];
                        
                        rows.forEach((row, index) => {
                            // Tìm tên domain trong cột thứ 2
                            const nameElement = row.querySelector('td:nth-child(2) a');
                            // Tìm giá trong cột thứ 5
                            const priceElement = row.querySelector('td:nth-child(5)');
                            
                            if (nameElement && priceElement) {
                                let name = nameElement.textContent.trim();
                                const price = priceElement.textContent.trim();
                                
                                console.log(`Row ${index + 1}: Name="${name}", Price="${price}"`);
                                
                                // Bỏ qua domain có icon "平" (平价好名) hoặc "荐" (推荐)
                                if (name === '平' || name === '荐') {
                                    console.log(`Row ${index + 1}: Bỏ qua domain có icon đặc biệt: ${name}`);
                                    return;
                                }
                                
                                // Loại bỏ ký tự "平" nếu xuất hiện trong tên domain
                                name = name.replace(/平/g, '').trim();
                                
                                // Chỉ lấy domain có tên hợp lệ (không rỗng sau khi loại bỏ ký tự đặc biệt)
                                if (name && name.length > 0 && price && price.length > 0) {
                                    domains.push({
                                        name: name,
                                        price: price
                                    });
                                }
                            } else {
                                console.log(`Row ${index + 1}: Missing elements - nameElement: ${!!nameElement}, priceElement: ${!!priceElement}`);
                            }
                        });
                        
                        console.log(`Total domains found on current page: ${domains.length}`);
                        return domains;
                    }
                """)
                
                if domains_data:
                    all_domains.extend(domains_data)
                    logging.info(f"✅ Trang {current_page}: Thu thập được {len(domains_data)} domain")
                
                # Kiểm tra xem có trang tiếp theo không
                next_page_exists = await page.evaluate("""
                    () => {
                        const currentPageElement = document.querySelector('.current');
                        if (!currentPageElement) return false;
                        
                        const currentPage = parseInt(currentPageElement.textContent);
                        const nextPageElement = document.querySelector(`a[href="#"][onclick*="GetList(${currentPage + 1},false)"]`);
                        return !!nextPageElement;
                    }
                """)
                
                if not next_page_exists:
                    logging.info(f"Đã đến trang cuối cùng ({current_page}) cho khoảng giá {price_range}")
                    break
                
                # Chuyển sang trang tiếp theo
                try:
                    await page.click(f'a[href="#"][onclick*="GetList({current_page + 1},false)"]')
                    self.random_delay(3, 5)
                    current_page += 1
                    logging.info(f"Chuyển sang trang {current_page}")
                except Exception as e:
                    logging.warning(f"Không thể chuyển sang trang {current_page + 1}: {e}")
                    break
            
            logging.info(f"✅ Tổng cộng thu thập được {len(all_domains)} domain từ {current_page} trang trong khoảng giá {price_range}")
            return all_domains
            
        except Exception as e:
            logging.error(f"Lỗi khi thu thập domain: {e}")
            return []
    
    async def process_domains(self, domains_data, price_range):
        """Xử lý dữ liệu domain và cập nhật cơ sở dữ liệu"""
        if not domains_data:
            return 0, 0
        
        conn = sqlite3.connect('domain.db')
        cursor = conn.cursor()
        
        new_domains = []
        price_changes = []
        
        for domain in domains_data:
            name = domain['name']
            current_price = self.extract_price(domain['price'])
            
            # Kiểm tra domain đã tồn tại chưa
            cursor.execute("SELECT price FROM domains WHERE name = ?", (name,))
            result = cursor.fetchone()
            
            if result:
                old_price = result[0]
                if old_price != current_price:
                    # Giá thay đổi
                    price_changes.append({
                        'name': name,
                        'old_price': old_price,
                        'new_price': current_price
                    })
                    
                    # Cập nhật giá mới
                    cursor.execute(
                        "UPDATE domains SET price = ?, updated_at = CURRENT_TIMESTAMP WHERE name = ?",
                        (current_price, name)
                    )
                    
                    # Lưu lịch sử thay đổi giá
                    cursor.execute(
                        "INSERT INTO price_history (domain_name, old_price, new_price) VALUES (?, ?, ?)",
                        (name, old_price, current_price)
                    )
            else:
                # Domain mới
                new_domains.append({
                    'name': name,
                    'price': current_price
                })
                
                # Thêm domain mới
                cursor.execute(
                    "INSERT INTO domains (name, price) VALUES (?, ?)",
                    (name, current_price)
                )
        
        conn.commit()
        conn.close()
        
        # Gửi thông báo Telegram
        if new_domains:
            await self.send_domain_notification(new_domains, price_range)
        
        if price_changes:
            await self.send_price_change_notification(price_changes, price_range)
        
        return len(new_domains), len(price_changes)
    
    async def send_domain_notification(self, domains, price_range):
        """Gửi thông báo domain mới"""
        message = f"🆕 <b>Domain mới tìm thấy ({price_range})</b>\n\n"
        
        for i, domain in enumerate(domains, 1):
            message += f"{i}. <code>{domain['name']}</code> - {domain['price']}¥\n"
        
        await self.send_telegram_message(message)
    
    async def send_price_change_notification(self, price_changes, price_range):
        """Gửi thông báo thay đổi giá"""
        message = f"💰 <b>Thay đổi giá domain ({price_range})</b>\n\n"
        
        for i, change in enumerate(price_changes, 1):
            old_price = change['old_price']
            new_price = change['new_price']
            price_diff = int(new_price) - int(old_price)
            arrow = "📈" if price_diff > 0 else "📉"
            
            message += f"{i}. <code>{change['name']}</code>\n"
            message += f"   {old_price}¥ → {new_price}¥ {arrow}\n\n"
        
        await self.send_telegram_message(message)
    
    async def run_session(self):
        """Chạy một phiên thu thập dữ liệu"""
        self.session_count += 1
        logging.info(f"=== BẮT ĐẦU PHIÊN #{self.session_count} ===")
        
        # Ghi nhận bắt đầu phiên
        conn = sqlite3.connect('domain.db')
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO bot_activity (session_number) VALUES (?)",
            (self.session_count,)
        )
        session_id = cursor.lastrowid
        conn.close()
        
        playwright = None
        browser = None
        context = None
        page = None
        
        try:
            # Thiết lập trình duyệt
            playwright, browser, context, page = await self.setup_browser()
            
            # Đăng nhập
            if not await self.login(page):
                return 0, 0
            
            # Chuyển đến trang domain
            if not await self.navigate_to_domain_page(page):
                return 0, 0
            
            total_new_domains = 0
            total_price_changes = 0
            
            # Các khoảng giá cần quét
            price_ranges = [
                (0, 100),
                (101, 500),
                (501, 999),
                (1000, 1999),
                (2000, 3000),
                (3001, 5000)
            ]
            
            for min_price, max_price in price_ranges:
                if not self.is_running:
                    break
                
                price_range = f"{min_price}-{max_price}¥"
                logging.info(f"Đang quét khoảng giá: {price_range}")
                
                # Cấu hình tìm kiếm
                if not await self.configure_search(page, min_price, max_price):
                    continue
                
                # Thu thập dữ liệu
                domains_data = await self.scrape_domains(page, price_range)
                
                # Xử lý dữ liệu
                new_domains, price_changes = await self.process_domains(domains_data, price_range)
                total_new_domains += new_domains
                total_price_changes += price_changes
                
                self.random_delay(2, 4)
            
            # Cập nhật thống kê
            self.total_domains_found += total_new_domains
            self.total_price_changes += total_price_changes
            
            # Ghi nhận kết thúc phiên
            conn = sqlite3.connect('domain.db')
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE bot_activity SET domains_found = ?, price_changes = ?, session_end = CURRENT_TIMESTAMP, status = 'completed' WHERE id = ?",
                (total_new_domains, total_price_changes, session_id)
            )
            conn.commit()
            conn.close()
            
            # Gửi báo cáo phiên
            await self.send_bot_status("session_report", {
                'domains_found': total_new_domains,
                'price_changes': total_price_changes
            })
            
            logging.info(f"✅ Hoàn thành phiên #{self.session_count}: {total_new_domains} domain mới, {total_price_changes} thay đổi giá")
            return total_new_domains, total_price_changes
            
        except Exception as e:
            logging.error(f"❌ Lỗi trong phiên #{self.session_count}: {e}")
            
            # Ghi nhận lỗi
            conn = sqlite3.connect('domain.db')
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE bot_activity SET session_end = CURRENT_TIMESTAMP, status = 'error' WHERE id = ?",
                (session_id,)
            )
            conn.commit()
            conn.close()
            
            return 0, 0
            
        finally:
            # Đóng trình duyệt
            if page:
                await page.close()
            if context:
                await context.close()
            if browser:
                await browser.close()
            if playwright:
                await playwright.stop()
    
    async def run_forever(self):
        """Chạy bot liên tục 24/7"""
        logging.info("🚀 Khởi động Bot Domain 24/7...")
        
        # Gửi thông báo khởi động
        await self.send_bot_status("start")
        
        while self.is_running:
            try:
                # Chạy phiên thu thập dữ liệu
                await self.run_session()
                
                if not self.is_running:
                    break
                
                # Đợi trước khi chạy phiên tiếp theo
                logging.info(f"Đợi {self.wait_minutes} phút trước khi chạy phiên tiếp theo...")
                await asyncio.sleep(self.wait_minutes * 60)
                
            except Exception as e:
                logging.error(f"❌ Lỗi trong vòng lặp chính: {e}")
                if self.is_running:
                    logging.warning("Phiên thất bại, sẽ thử lại sau...")
                    await asyncio.sleep(60)  # Đợi 1 phút trước khi thử lại
        
        # Gửi thông báo dừng
        await self.send_bot_status("stop")
        logging.info("Bot đã dừng hoạt động.")

async def main():
    bot = DomainBot24_7()
    await bot.run_forever()

if __name__ == "__main__":
    asyncio.run(main())
