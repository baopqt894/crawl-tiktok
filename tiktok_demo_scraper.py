#!/usr/bin/env python3
"""
TikTok Creative Center Scraper - Demo Version
Phiên bản demo với ít dữ liệu để test nhanh
"""

import time
import json
import csv
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import pandas as pd
import logging

# Thiết lập logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class TikTokDemoScraper:
    def __init__(self):
        self.setup_driver()
        self.data = []
        
    def setup_driver(self):
        """Thiết lập Chrome driver"""
        logger.info("Đang thiết lập Chrome driver...")
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        chrome_options.add_argument("--window-size=1920,1080")
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        self.wait = WebDriverWait(self.driver, 20)
        logger.info("✅ Chrome driver đã sẵn sàng")
        
    def access_website(self):
        """Truy cập vào trang web TikTok Creative Center"""
        url = "https://ads.tiktok.com/business/creativecenter/top-products/pc/en"
        logger.info(f"🌐 Đang truy cập: {url}")
        self.driver.get(url)
        time.sleep(10)  # Đợi trang load
        logger.info("✅ Đã truy cập thành công")
        
    def change_to_all_regions(self):
        """Chuyển vùng từ Vietnam sang All regions"""
        try:
            logger.info("🌍 Đang chuyển sang 'All regions'...")
            
            # Đợi và click vào dropdown region
            time.sleep(5)
            region_dropdown = self.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "span[class*='ccItemLabelContent']"))
            )
            region_dropdown.click()
            time.sleep(3)
            
            # Click vào All regions
            all_regions = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, "//div[contains(text(), 'All regions')]"))
            )
            all_regions.click()
            time.sleep(5)
            logger.info("✅ Đã chuyển sang 'All regions'")
            return True
            
        except Exception as e:
            logger.error(f"❌ Lỗi khi chuyển region: {e}")
            return False
            
    def extract_current_data(self):
        """Trích xuất dữ liệu từ trang hiện tại (chỉ lấy 2 trang để demo)"""
        all_data = []
        
        for page in range(1, 3):  # Chỉ lấy 2 trang đầu
            logger.info(f"📄 Đang lấy dữ liệu trang {page}/2")
            
            try:
                # Đợi bảng load
                self.wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, ".byted-Table-Body"))
                )
                time.sleep(3)
                
                # Lấy các hàng dữ liệu
                rows = self.driver.find_elements(By.CSS_SELECTOR, ".byted-Table-Body .byted-Table-Row")
                logger.info(f"   Tìm thấy {len(rows)} hàng dữ liệu")
                
                for i, row in enumerate(rows[:10]):  # Chỉ lấy 10 hàng đầu mỗi trang
                    try:
                        cells = row.find_elements(By.CSS_SELECTOR, ".byted-Table-Cell")
                        if len(cells) >= 12:
                            # Trích xuất dữ liệu cơ bản
                            product_name = self.safe_get_text(cells[0], ".CategoryTrendListTable_categoryName__UZkSM")
                            category_path = self.safe_get_text(cells[0], ".CategoryTrendListTable_categoryLevel__tnnmA")
                            popularity = cells[1].text.strip()
                            popularity_change = cells[2].text.strip()
                            
                            if product_name and product_name != "N/A":
                                row_data = {
                                    'product_name': product_name,
                                    'category_path': category_path,
                                    'popularity': popularity,
                                    'popularity_change': popularity_change,
                                    'ctr': cells[3].text.strip(),
                                    'cvr': cells[4].text.strip(),
                                    'cpa': cells[5].text.strip(),
                                    'cost': cells[6].text.strip(),
                                    'likes': cells[7].text.strip(),
                                    'shares': cells[8].text.strip(),
                                    'comments': cells[9].text.strip(),
                                    'impressions': cells[10].text.strip(),
                                    'view_rate_6s': cells[11].text.strip(),
                                    'page_number': page,
                                    'scraped_at': datetime.now().isoformat()
                                }
                                all_data.append(row_data)
                                
                    except Exception as e:
                        logger.warning(f"   Lỗi khi xử lý hàng {i}: {e}")
                        continue
                
                # Chuyển trang (nếu không phải trang cuối)
                if page < 2:
                    try:
                        next_button = self.driver.find_element(
                            By.CSS_SELECTOR, 
                            ".PaginationButton_right__ryHTY:not(.PaginationButton_disabled__qNc9x)"
                        )
                        next_button.click()
                        time.sleep(5)
                    except:
                        logger.info("   Không thể chuyển trang tiếp theo")
                        break
                        
            except Exception as e:
                logger.error(f"   Lỗi khi xử lý trang {page}: {e}")
                break
                
        return all_data
        
    def safe_get_text(self, cell, selector):
        """Lấy text an toàn với selector"""
        try:
            element = cell.find_element(By.CSS_SELECTOR, selector)
            return element.text.strip()
        except:
            return "N/A"
            
    def save_data(self, data, filename):
        """Lưu dữ liệu"""
        if not data:
            logger.warning("❌ Không có dữ liệu để lưu")
            return
            
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Lưu CSV
        csv_filename = f"{filename}_{timestamp}.csv"
        df = pd.DataFrame(data)
        df.to_csv(csv_filename, index=False, encoding='utf-8-sig')
        logger.info(f"💾 Đã lưu {len(data)} hàng vào {csv_filename}")
        
        # Lưu JSON
        json_filename = f"{filename}_{timestamp}.json"
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        logger.info(f"💾 Đã lưu dữ liệu vào {json_filename}")
        
        return csv_filename, json_filename
        
    def run_demo(self):
        """Chạy demo scraper"""
        try:
            logger.info("🚀 BẮT ĐẦU DEMO TIKTOK SCRAPER")
            logger.info("=" * 50)
            
            # Bước 1: Truy cập website
            self.access_website()
            
            # Bước 2: Chuyển sang All regions
            if not self.change_to_all_regions():
                logger.error("❌ Không thể chuyển region. Tiếp tục với region hiện tại...")
            
            # Bước 3: Lấy dữ liệu (chỉ trang hiện tại)
            logger.info("📊 Đang lấy dữ liệu sản phẩm...")
            data = self.extract_current_data()
            
            # Bước 4: Lưu dữ liệu
            if data:
                csv_file, json_file = self.save_data(data, "tiktok_demo")
                
                # Hiển thị một vài sản phẩm đầu
                logger.info("🎯 TOP 5 SẢN PHẨM TRENDING:")
                for i, item in enumerate(data[:5]):
                    logger.info(f"   {i+1}. {item['product_name']} - {item['popularity']}")
                    
                logger.info(f"🎉 HOÀN THÀNH! Đã lấy {len(data)} sản phẩm")
                logger.info(f"📁 Files: {csv_file}, {json_file}")
            else:
                logger.warning("❌ Không có dữ liệu nào được thu thập")
                
        except Exception as e:
            logger.error(f"💥 Lỗi nghiêm trọng: {e}")
            
        finally:
            logger.info("🔚 Đóng trình duyệt...")
            self.driver.quit()

def main():
    """Hàm chính"""
    scraper = TikTokDemoScraper()
    
    try:
        scraper.run_demo()
    except KeyboardInterrupt:
        logger.info("⏹️  Dừng bởi người dùng (Ctrl+C)")
    except Exception as e:
        logger.error(f"💥 Lỗi không mong đợi: {e}")
    finally:
        try:
            scraper.driver.quit()
        except:
            pass

if __name__ == "__main__":
    main()
