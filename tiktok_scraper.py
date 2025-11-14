#!/usr/bin/env python3
"""
TikTok Creative Center Scraper
Script để lấy dữ liệu sản phẩm trending từ TikTok Creative Center
"""

import time
import json
import csv
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import pandas as pd

class TikTokScraper:
    def __init__(self):
        self.setup_driver()
        self.data = []
        
    def setup_driver(self):
        """Thiết lập Chrome driver"""
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        self.driver = webdriver.Chrome(options=chrome_options)
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        self.wait = WebDriverWait(self.driver, 20)
        
    def access_website(self):
        """Truy cập vào trang web TikTok Creative Center"""
        url = "https://ads.tiktok.com/business/creativecenter/top-products/pc/en"
        print(f"Đang truy cập: {url}")
        self.driver.get(url)
        time.sleep(5)
        
    def change_to_all_regions(self):
        """Chuyển vùng từ Vietnam sang All regions"""
        try:
            print("Đang chuyển sang 'All regions'...")
            # Click vào dropdown Vietnam
            vietnam_dropdown = self.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, ".CcSelect_ccItemLabelWrap__rvCl9"))
            )
            vietnam_dropdown.click()
            time.sleep(2)
            
            # Tìm và click vào "All regions"
            all_regions_option = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, "//div[contains(@class, 'creative-component-single-line') and text()='All regions']"))
            )
            all_regions_option.click()
            time.sleep(3)
            print("Đã chuyển sang 'All regions' thành công")
            
        except Exception as e:
            print(f"Lỗi khi chuyển sang All regions: {e}")
            
    def open_date_selector(self):
        """Mở date selector"""
        try:
            print("Đang mở date selector...")
            date_selector = self.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, ".CcDateCascader_selectLabel__RQRd1"))
            )
            date_selector.click()
            time.sleep(2)
            return True
        except Exception as e:
            print(f"Lỗi khi mở date selector: {e}")
            return False
            
    def select_week_option(self):
        """Chọn tùy chọn Week"""
        try:
            print("Đang chọn tùy chọn 'Week'...")
            week_option = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, "//div[contains(@class, 'CcDateCascader_paneRowTitle__OEcbQ') and text()='Week']"))
            )
            week_option.click()
            time.sleep(2)
            return True
        except Exception as e:
            print(f"Lỗi khi chọn Week: {e}")
            return False
            
    def get_available_weeks(self):
        """Lấy danh sách các tuần có sẵn"""
        try:
            weeks = []
            week_elements = self.driver.find_elements(By.CSS_SELECTOR, ".byted-date-week-list .byted-date-item:not(.byted-date-disabled)")
            for week_elem in week_elements:
                week_num = week_elem.text.strip()
                if week_num.isdigit():
                    weeks.append(int(week_num))
            return weeks
        except Exception as e:
            print(f"Lỗi khi lấy danh sách tuần: {e}")
            return []
            
    def select_week(self, week_number):
        """Chọn tuần cụ thể"""
        try:
            print(f"Đang chọn tuần {week_number}...")
            week_selector = f"//div[contains(@class, 'byted-date-item') and not(contains(@class, 'byted-date-disabled')) and text()='{week_number}']"
            week_element = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, week_selector))
            )
            week_element.click()
            time.sleep(3)
            
            # Đóng date picker bằng cách click ra ngoài
            self.driver.find_element(By.TAG_NAME, "body").click()
            time.sleep(2)
            return True
        except Exception as e:
            print(f"Lỗi khi chọn tuần {week_number}: {e}")
            return False
            
    def navigate_to_previous_month(self):
        """Điều hướng đến tháng trước"""
        try:
            prev_button = self.driver.find_element(By.CSS_SELECTOR, ".byted-date-nav-prev")
            prev_button.click()
            time.sleep(2)
            return True
        except Exception as e:
            print(f"Lỗi khi chuyển tháng trước: {e}")
            return False
            
    def extract_table_data(self):
        """Trích xuất dữ liệu từ bảng"""
        try:
            print("Đang trích xuất dữ liệu từ bảng...")
            table_data = []
            
            # Đợi bảng load
            self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".byted-Table-Body"))
            )
            
            # Lấy tất cả các hàng dữ liệu
            rows = self.driver.find_elements(By.CSS_SELECTOR, ".byted-Table-Body .byted-Table-Row")
            
            for row in rows:
                try:
                    cells = row.find_elements(By.CSS_SELECTOR, ".byted-Table-Cell")
                    if len(cells) >= 12:
                        # Trích xuất dữ liệu từ mỗi ô
                        product_name = cells[0].find_element(By.CSS_SELECTOR, ".CategoryTrendListTable_categoryName__UZkSM").text.strip()
                        category_path = cells[0].find_element(By.CSS_SELECTOR, ".CategoryTrendListTable_categoryLevel__tnnmA").text.strip()
                        popularity = cells[1].text.strip()
                        popularity_change = cells[2].text.strip()
                        ctr = cells[3].text.strip()
                        cvr = cells[4].text.strip()
                        cpa = cells[5].text.strip()
                        cost = cells[6].text.strip()
                        likes = cells[7].text.strip()
                        shares = cells[8].text.strip()
                        comments = cells[9].text.strip()
                        impressions = cells[10].text.strip()
                        view_rate_6s = cells[11].text.strip()
                        
                        row_data = {
                            'product_name': product_name,
                            'category_path': category_path,
                            'popularity': popularity,
                            'popularity_change': popularity_change,
                            'ctr': ctr,
                            'cvr': cvr,
                            'cpa': cpa,
                            'cost': cost,
                            'likes': likes,
                            'shares': shares,
                            'comments': comments,
                            'impressions': impressions,
                            'view_rate_6s': view_rate_6s,
                            'scraped_at': datetime.now().isoformat()
                        }
                        table_data.append(row_data)
                        
                except Exception as e:
                    print(f"Lỗi khi trích xuất hàng: {e}")
                    continue
                    
            print(f"Đã trích xuất {len(table_data)} hàng dữ liệu")
            return table_data
            
        except Exception as e:
            print(f"Lỗi khi trích xuất dữ liệu bảng: {e}")
            return []
            
    def navigate_pages(self):
        """Điều hướng qua các trang và lấy dữ liệu"""
        all_data = []
        current_page = 1
        max_pages = 25
        
        while current_page <= max_pages:
            print(f"\n--- Đang xử lý trang {current_page}/{max_pages} ---")
            
            # Trích xuất dữ liệu từ trang hiện tại
            page_data = self.extract_table_data()
            if page_data:
                # Thêm thông tin trang vào mỗi hàng dữ liệu
                for row in page_data:
                    row['page_number'] = current_page
                all_data.extend(page_data)
                
            # Kiểm tra nếu đây là trang cuối
            if current_page >= max_pages:
                break
                
            # Click nút next page
            try:
                next_button = self.wait.until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, ".PaginationButton_right__ryHTY:not(.PaginationButton_disabled__qNc9x)"))
                )
                next_button.click()
                time.sleep(3)
                current_page += 1
                
                # Đợi trang mới load
                time.sleep(2)
                
            except TimeoutException:
                print("Không tìm thấy nút next hoặc đã đến trang cuối")
                break
            except Exception as e:
                print(f"Lỗi khi chuyển trang: {e}")
                break
                
        return all_data
        
    def save_data(self, data, filename):
        """Lưu dữ liệu vào file"""
        if not data:
            print("Không có dữ liệu để lưu")
            return
            
        # Lưu thành CSV
        csv_filename = f"{filename}.csv"
        df = pd.DataFrame(data)
        df.to_csv(csv_filename, index=False, encoding='utf-8-sig')
        print(f"Đã lưu {len(data)} hàng dữ liệu vào {csv_filename}")
        
        # Lưu thành JSON
        json_filename = f"{filename}.json"
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"Đã lưu dữ liệu vào {json_filename}")
        
    def scrape_week_data(self, year, week):
        """Lấy dữ liệu cho một tuần cụ thể"""
        print(f"\n=== ĐANG LẤY DỮ LIỆU TUẦN {week} NĂM {year} ===")
        
        # Mở date selector và chọn tuần
        if not self.open_date_selector():
            return []
            
        if not self.select_week_option():
            return []
            
        # Điều hướng đến năm và tháng phù hợp (logic đơn giản hóa)
        # Trong thực tế, bạn cần implement logic phức tạp hơn để điều hướng đến năm/tháng cụ thể
        
        if not self.select_week(week):
            return []
            
        # Lấy dữ liệu từ tất cả các trang
        week_data = self.navigate_pages()
        
        # Thêm thông tin tuần và năm vào dữ liệu
        for row in week_data:
            row['year'] = year
            row['week'] = week
            
        return week_data
        
    def run_full_scrape(self):
        """Chạy toàn bộ quá trình scraping"""
        try:
            print("BẮT ĐẦU QUÉT DỮ LIỆU TIKTOK CREATIVE CENTER")
            print("=" * 50)
            
            # Truy cập website
            self.access_website()
            
            # Chuyển sang All regions
            self.change_to_all_regions()
            
            all_data = []
            
            # Bắt đầu từ tuần 44 năm 2025, lùi dần về 2022
            # Đây là ví dụ đơn giản - chỉ lấy vài tuần gần đây
            weeks_to_scrape = [
                (2025, 44), (2025, 43), (2025, 42), (2025, 41), (2025, 40)
                # Thêm nhiều tuần khác tùy nhu cầu
            ]
            
            for year, week in weeks_to_scrape:
                try:
                    week_data = self.scrape_week_data(year, week)
                    all_data.extend(week_data)
                    
                    # Lưu dữ liệu tạm thời sau mỗi tuần
                    if week_data:
                        temp_filename = f"tiktok_data_week_{week}_{year}"
                        self.save_data(week_data, temp_filename)
                        
                    # Nghỉ giữa các lần request
                    time.sleep(5)
                    
                except Exception as e:
                    print(f"Lỗi khi xử lý tuần {week}/{year}: {e}")
                    continue
            
            # Lưu toàn bộ dữ liệu
            if all_data:
                final_filename = f"tiktok_all_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                self.save_data(all_data, final_filename)
                
            print(f"\nHOÀN THÀNH! Đã lấy tổng cộng {len(all_data)} hàng dữ liệu")
            
        except Exception as e:
            print(f"Lỗi trong quá trình scraping: {e}")
            
        finally:
            self.driver.quit()
            
def main():
    """Hàm chính"""
    scraper = TikTokScraper()
    
    try:
        scraper.run_full_scrape()
    except KeyboardInterrupt:
        print("\nĐã dừng bởi người dùng")
    except Exception as e:
        print(f"Lỗi không mong đợi: {e}")
    finally:
        try:
            scraper.driver.quit()
        except:
            pass

if __name__ == "__main__":
    main()
