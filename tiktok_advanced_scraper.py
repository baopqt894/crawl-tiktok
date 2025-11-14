#!/usr/bin/env python3
"""
TikTok Creative Center Scraper - Phiên bản cải tiến
Script để lấy dữ liệu sản phẩm trending từ TikTok Creative Center
Xử lý chính xác việc điều hướng qua các tuần/tháng/năm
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
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import pandas as pd
import logging
import os
import re

# Thiết lập logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class TikTokAdvancedScraper:
    def __init__(self):
        self.setup_driver()
        self.data = []
        
    def setup_driver(self):
        """Thiết lập Chrome driver với các tùy chọn tối ưu"""
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        chrome_options.add_argument("--window-size=1920,1080")
        
        self.driver = webdriver.Chrome(options=chrome_options)
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        self.wait = WebDriverWait(self.driver, 30)
        
    def access_website(self):
        """Truy cập vào trang web TikTok Creative Center"""
        url = "https://ads.tiktok.com/business/creativecenter/top-products/pc/en?fbclid=IwY2xjawOCETVleHRuA2FlbQIxMABicmlkETE5NjVwSzNVZnNpQkZFWkZmc3J0YwZhcHBfaWQQMjIyMDM5MTc4ODIwMDg5MgABHnCvrxSkHSWdJ8ydn8DAtgv1mj9MjRo3KcTCGr4Dw5HIpqpYvmh_sLw7HzsO_aem_v-whZpsZGOPNGeefuvcYLA"
        logger.info(f"Đang truy cập: {url}")
        self.driver.get(url)
        time.sleep(10)  # Đợi trang load hoàn toàn
        
    def wait_for_page_load(self):
        """Đợi trang load hoàn toàn"""
        try:
            self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".byted-Table-Body"))
            )
            time.sleep(3)
        except TimeoutException:
            logger.warning("Timeout khi đợi trang load")
            
    def change_to_all_regions(self):
        """Chuyển vùng từ Vietnam sang All regions"""
        try:
            logger.info("Đang chuyển sang 'All regions'...")
            
            # Tìm và click vào dropdown region
            region_selectors = [
                ".CcSelect_ccItemLabelWrap__rvCl9",
                ".byted-input-inner__wrapper",
                "[data-testid*='select']"
            ]
            
            clicked = False
            for selector in region_selectors:
                try:
                    dropdown = self.wait.until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                    )
                    dropdown.click()
                    clicked = True
                    break
                except:
                    continue
                    
            if not clicked:
                logger.error("Không thể click vào dropdown region")
                return False
                
            time.sleep(3)
            
            # Tìm và click vào "All regions"
            all_regions_selectors = [
                "//div[contains(text(), 'All regions')]",
                "//span[contains(text(), 'All regions')]",
                "[data-testid*='item_0']"
            ]
            
            for selector in all_regions_selectors:
                try:
                    if selector.startswith("//"):
                        all_regions_option = self.wait.until(
                            EC.element_to_be_clickable((By.XPATH, selector))
                        )
                    else:
                        all_regions_option = self.wait.until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                        )
                    all_regions_option.click()
                    time.sleep(5)
                    logger.info("Đã chuyển sang 'All regions' thành công")
                    return True
                except:
                    continue
                    
            logger.error("Không thể chọn All regions")
            return False
            
        except Exception as e:
            logger.error(f"Lỗi khi chuyển sang All regions: {e}")
            return False

    # --- New helpers for regions ---
    def _slugify(self, text: str) -> str:
        """Chuyển tên region thành tên file an toàn"""
        import re
        text = text.strip().lower()
        text = re.sub(r"[^a-z0-9\-\s_]", "", text)
        text = re.sub(r"[\s_]+", "-", text)
        return text or "unknown"

    def _open_region_dropdown(self) -> bool:
        """Mở dropdown chọn region"""
        selectors = [
            ".CcSelect_ccItemLabelWrap__rvCl9",
            ".byted-input-inner__wrapper",
            "[data-testid*='select']",
            "[class*='CcSelect_select__']",
        ]
        for s in selectors:
            try:
                el = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, s)))
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", el)
                time.sleep(0.5)
                el.click()
                time.sleep(1.5)
                return True
            except Exception:
                continue
        return False

    def get_all_regions(self):
        """Lấy danh sách tất cả regions trong dropdown"""
        try:
            if not self._open_region_dropdown():
                logger.warning("Không mở được dropdown region để lấy danh sách")
                return []

            # Thử tìm các item option theo nhiều selector
            option_selectors = [
                "//div[contains(@class,'option') and not(contains(@class,'disabled'))]",
                "//div[contains(@class,'CcSelect_optionItem__')]",
                "//*[@role='option']",
                "//div[contains(@class,'byted-select-option')]",
            ]
            texts = []
            seen = set()
            for xp in option_selectors:
                try:
                    items = self.driver.find_elements(By.XPATH, xp)
                    for it in items:
                        t = it.text.strip()
                        if t and t not in seen:
                            seen.add(t)
                            texts.append(t)
                except Exception:
                    continue

            # Đóng dropdown bằng cách nhấn ESC
            try:
                from selenium.webdriver.common.keys import Keys as _Keys
                self.driver.switch_to.active_element.send_keys(_Keys.ESCAPE)
            except Exception:
                pass
            time.sleep(0.5)

            # Ưu tiên đảm bảo có All regions và Vietnam
            if "All regions" not in texts:
                texts.insert(0, "All regions")
            if "Vietnam" not in texts:
                texts.append("Vietnam")

            return texts
        except Exception as e:
            logger.warning(f"Không lấy được danh sách regions: {e}")
            return []

    def select_region(self, region_name: str) -> bool:
        """Chọn region theo tên (có hỗ trợ search)"""
        try:
            logger.info(f"Chọn region: {region_name}")
            if not self._open_region_dropdown():
                return False

            # Thử nhập vào ô search nếu có
            search_selectors = [
                "input[placeholder*='Search']",
                "input[type='text']",
                "//input[contains(@placeholder,'Search')]",
            ]
            used_search = False
            for sel in search_selectors:
                try:
                    if sel.startswith("//"):
                        ip = self.wait.until(EC.element_to_be_clickable((By.XPATH, sel)))
                    else:
                        ip = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, sel)))
                    ip.clear()
                    ip.send_keys(region_name)
                    time.sleep(1)
                    used_search = True
                    break
                except Exception:
                    continue

            # Click option theo text
            option_xpath = f"//div[normalize-space()='{region_name}' and not(contains(@class,'disabled'))]"
            try:
                opt = self.wait.until(EC.element_to_be_clickable((By.XPATH, option_xpath)))
            except Exception:
                # fallback contains
                option_xpath = f"//div[contains(normalize-space(),'{region_name}') and not(contains(@class,'disabled'))]"
                try:
                    opt = self.wait.until(EC.element_to_be_clickable((By.XPATH, option_xpath)))
                except Exception:
                    logger.error(f"Không tìm thấy region '{region_name}' trong dropdown")
                    return False

            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", opt)
            time.sleep(0.5)
            opt.click()
            time.sleep(3)

            # Đợi bảng load lại
            self.wait_for_page_load()
            logger.info(f"Đã chọn region '{region_name}'")
            return True
        except Exception as e:
            logger.error(f"Lỗi khi chọn region '{region_name}': {e}")
            return False

    def open_date_selector(self, is_first_time=True):
        """Mở date selector"""
        try:
            logger.info("Đang mở date selector...")
            
            # Nếu là lần đầu (chưa chọn week), dùng selector cho "Last 7 days"
            # Nếu đã chọn week rồi, dùng selector cho input có value là ngày
            if is_first_time:
                date_selectors = [
                    ".CcDateCascader_selectLabel__RQRd1",
                    "input[value*='Last 7 days']",
                    ".CcDateCascader_selectInput__zbYOJ"
                ]
            else:
                # Sau khi đã chọn week, selector sẽ thay đổi
                date_selectors = [
                    ".CcDateCascader_selectInput__zbYOJ",
                    ".CcDateCascader_selectLabel__RQRd1",
                    "input[placeholder='Please select']",
                    "input[value*='2025']"  # Có thể chứa năm
                ]
            
            for selector in date_selectors:
                try:
                    date_element = self.wait.until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                    )
                    # Scroll đến element
                    self.driver.execute_script("arguments[0].scrollIntoView(true);", date_element)
                    time.sleep(1)
                    
                    # Click vào element
                    date_element.click()
                    time.sleep(3)
                    logger.info(f"Đã click vào date selector: {selector}")
                    return True
                except Exception as e:
                    logger.debug(f"Không thể click vào {selector}: {e}")
                    continue
                    
            logger.error("Không thể mở date selector")
            return False
            
        except Exception as e:
            logger.error(f"Lỗi khi mở date selector: {e}")
            return False
            
    def select_week_option(self):
        """Chọn tùy chọn Week trong date picker"""
        try:
            logger.info("Đang chọn tùy chọn 'Week'...")
            
            # Thử các selector khác nhau cho Week option
            week_selectors = [
                "//div[contains(@class, 'paneRowTitle') and contains(text(), 'Week')]",
                "//div[contains(text(), 'Week')]",
                ".CcDateCascader_paneRow__yUA7K:nth-child(2)"
            ]
            
            for selector in week_selectors:
                try:
                    if selector.startswith("//"):
                        week_option = self.wait.until(
                            EC.element_to_be_clickable((By.XPATH, selector))
                        )
                    else:
                        week_option = self.wait.until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                        )
                    week_option.click()
                    time.sleep(3)
                    return True
                except:
                    continue
                    
            logger.error("Không thể chọn Week option")
            return False
            
        except Exception as e:
            logger.error(f"Lỗi khi chọn Week: {e}")
            return False
            
    def navigate_to_target_week(self, target_year, target_week):
        """Điều hướng đến tuần cụ thể với logic retry thông minh"""
        try:
            logger.info(f"Đang điều hướng đến tuần {target_week} năm {target_year}")
            
            # Lấy năm hiện tại từ giao diện
            current_year = self.get_current_year_from_picker()
            
            # Điều hướng đến năm mục tiêu
            while current_year > target_year:
                if not self.navigate_to_previous_year():
                    break
                current_year -= 1
                time.sleep(2)
                
            # Thử chọn tuần, nếu không có thì lùi tháng
            max_month_retries = 12  # Tối đa lùi 12 tháng
            for attempt in range(max_month_retries):
                if self.select_specific_week(target_week):
                    return True
                    
                # Nếu không tìm thấy tuần, lùi 1 tháng
                logger.info(f"Tuần {target_week} không có trong tháng hiện tại, lùi về tháng trước...")
                if not self.navigate_to_previous_month():
                    logger.error("Không thể lùi về tháng trước")
                    break
                time.sleep(2)
                
            logger.error(f"Không thể tìm thấy tuần {target_week} sau {max_month_retries} lần thử")
            return False
            
        except Exception as e:
            logger.error(f"Lỗi khi điều hướng đến tuần {target_week}/{target_year}: {e}")
            return False
    
    def navigate_to_previous_month(self):
        """Click nút previous month (mũi tên trái đơn)"""
        try:
            # Tìm nút prev month - icon-left (không phải icon-double-left)
            prev_month_selectors = [
                ".byted-date-nav-prev .byted-icon-left",
                ".byted-icon-left",
                "span.byted-icon.byted-icon-left"
            ]
            
            for selector in prev_month_selectors:
                try:
                    prev_btn = self.driver.find_element(By.CSS_SELECTOR, selector)
                    # Đảm bảo đó là nút prev month (không phải prev year)
                    parent = prev_btn.find_element(By.XPATH, "..")
                    if "byted-date-nav-prev" in parent.get_attribute("class"):
                        prev_btn.click()
                        logger.info("Đã click nút previous month")
                        time.sleep(1.5)
                        return True
                except:
                    continue
                    
            logger.error("Không tìm thấy nút previous month")
            return False
        except Exception as e:
            logger.error(f"Lỗi khi navigate previous month: {e}")
            return False
            
    def get_current_year_from_picker(self):
        """Lấy năm hiện tại từ date picker"""
        try:
            year_elements = self.driver.find_elements(By.CSS_SELECTOR, ".byted-date-title-item")
            for elem in year_elements:
                text = elem.text.strip()
                if text.isdigit() and len(text) == 4:
                    return int(text)
            return datetime.now().year
        except:
            return datetime.now().year
            
    def navigate_to_previous_year(self):
        """Điều hướng về năm trước"""
        try:
            # Click nút double-left để về năm trước
            prev_year_btn = self.driver.find_element(By.CSS_SELECTOR, ".byted-icon-double-left")
            prev_year_btn.click()
            time.sleep(2)
            return True
        except:
            return False
            
    def select_specific_week(self, week_number):
        """Chọn tuần cụ thể từ danh sách"""
        try:
            # Tìm tuần trong danh sách bên trái
            week_selector = f"//div[contains(@class, 'byted-date-item') and text()='{week_number}' and not(contains(@class, 'byted-date-disabled'))]"
            week_element = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, week_selector))
            )
            week_element.click()
            time.sleep(3)
            
            # Đóng date picker
            self.driver.find_element(By.TAG_NAME, "body").click()
            time.sleep(3)
            return True
            
        except Exception as e:
            logger.error(f"Lỗi khi chọn tuần {week_number}: {e}")
            return False
            
    def extract_table_data(self):
        """Trích xuất dữ liệu từ bảng với xử lý lỗi tốt hơn"""
        try:
            logger.info("Đang trích xuất dữ liệu từ bảng...")
            
            # Đợi bảng load
            self.wait_for_page_load()
            
            table_data = []
            rows = self.driver.find_elements(By.CSS_SELECTOR, ".byted-Table-Body .byted-Table-Row")
            
            logger.info(f"Tìm thấy {len(rows)} hàng dữ liệu")
            
            for i, row in enumerate(rows):
                try:
                    cells = row.find_elements(By.CSS_SELECTOR, ".byted-Table-Cell")
                    if len(cells) < 12:
                        continue
                        
                    # Trích xuất dữ liệu với xử lý lỗi
                    row_data = self.extract_row_data(cells)
                    if row_data:
                        table_data.append(row_data)
                        
                except Exception as e:
                    logger.warning(f"Lỗi khi xử lý hàng {i}: {e}")
                    continue
                    
            logger.info(f"Đã trích xuất thành công {len(table_data)} hàng")
            return table_data
            
        except Exception as e:
            logger.error(f"Lỗi khi trích xuất dữ liệu bảng: {e}")
            return []
            
    def extract_row_data(self, cells):
        """Trích xuất dữ liệu từ một hàng"""
        try:
            def safe_extract_text(cell, selector=None):
                try:
                    if selector:
                        element = cell.find_element(By.CSS_SELECTOR, selector)
                        return element.text.strip()
                    else:
                        return cell.text.strip()
                except:
                    return "N/A"
                    
            product_name = safe_extract_text(cells[0], ".CategoryTrendListTable_categoryName__UZkSM")
            category_path = safe_extract_text(cells[0], ".CategoryTrendListTable_categoryLevel__tnnmA")
            
            row_data = {
                'product_name': product_name,
                'category_path': category_path,
                'popularity': safe_extract_text(cells[1]),
                'popularity_change': safe_extract_text(cells[2]),
                'ctr': safe_extract_text(cells[3]),
                'cvr': safe_extract_text(cells[4]),
                'cpa': safe_extract_text(cells[5]),
                'cost': safe_extract_text(cells[6]),
                'likes': safe_extract_text(cells[7]),
                'shares': safe_extract_text(cells[8]),
                'comments': safe_extract_text(cells[9]),
                'impressions': safe_extract_text(cells[10]),
                'view_rate_6s': safe_extract_text(cells[11])
            }
            
            return row_data if product_name != "N/A" else None
            
        except Exception as e:
            logger.warning(f"Lỗi khi trích xuất dữ liệu hàng: {e}")
            return None
            
    def navigate_all_pages(self):
        """Điều hướng qua tất cả các trang và lấy dữ liệu"""
        all_data = []
        current_page = 1
        
        while current_page <= 25:  # Tối đa 25 trang
            logger.info(f"Đang xử lý trang {current_page}/25")
            
            # Trích xuất dữ liệu từ trang hiện tại
            page_data = self.extract_table_data()
            if page_data:
                # Không thêm trường page_number vào dữ liệu
                all_data.extend(page_data)
            else:
                logger.warning(f"Không có dữ liệu ở trang {current_page}")
                
            # Kiểm tra xem có trang tiếp theo không
            if not self.go_to_next_page():
                logger.info("Đã đến trang cuối cùng")
                break
                
            current_page += 1
            
        return all_data
        
    def go_to_next_page(self):
        """Chuyển đến trang tiếp theo"""
        try:
            # Tìm nút next page không bị disable
            next_button = self.driver.find_element(
                By.CSS_SELECTOR, 
                ".PaginationButton_right__ryHTY:not(.PaginationButton_disabled__qNc9x)"
            )
            next_button.click()
            time.sleep(5)  # Đợi trang mới load
            return True
            
        except NoSuchElementException:
            logger.info("Không tìm thấy nút next page hoặc đã ở trang cuối")
            return False
        except Exception as e:
            logger.error(f"Lỗi khi chuyển trang: {e}")
            return False
            
    def get_all_regions(self):
        """Mở dropdown và lấy danh sách tất cả regions (bao gồm All regions)"""
        try:
            # Mở dropdown
            opened = False
            for selector in [
                ".CcSelect_ccItemLabelWrap__rvCl9",
                ".byted-input-inner__wrapper",
                "[data-testid*='select']"
            ]:
                try:
                    dropdown = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
                    dropdown.click()
                    opened = True
                    break
                except:
                    continue
            if not opened:
                logger.error("Không thể mở dropdown region để lấy danh sách")
                return []
            
            time.sleep(1)
            
            # Lấy các option
            option_elems = self.wait.until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div[data-type='select-option'] .creative-component-single-line"))
            )
            regions = [e.text.strip() for e in option_elems if e.text.strip()]
            
            # Đóng popover bằng cách click body
            try:
                self.driver.find_element(By.TAG_NAME, "body").click()
            except:
                pass
            
            # Đảm bảo unique, giữ thứ tự
            seen = set()
            ordered = []
            for r in regions:
                if r not in seen:
                    seen.add(r)
                    ordered.append(r)
            logger.info(f"Tìm thấy {len(ordered)} regions")
            return ordered
        except Exception as e:
            logger.error(f"Lỗi khi lấy danh sách regions: {e}")
            return []
    
    def select_region(self, region_name: str):
        """Chọn 1 region cụ thể từ dropdown (dùng ô search để filter)"""
        try:
            logger.info(f"Đang chuyển region: {region_name}")
            # Mở dropdown
            opened = False
            for selector in [
                ".CcSelect_ccItemLabelWrap__rvCl9",
                ".byted-input-inner__wrapper",
                "[data-testid*='select']"
            ]:
                try:
                    dropdown = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
                    dropdown.click()
                    opened = True
                    break
                except:
                    continue
            if not opened:
                logger.error("Không thể mở dropdown region")
                return False

            time.sleep(1)

            # Tìm ô search trong popover và gõ tên region
            try:
                search_input = self.wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, ".byted-select-search-input input.byted-input"))
                )
                search_input.clear()
                search_input.send_keys(region_name)
                time.sleep(0.8)
            except Exception:
                # Nếu không có search, bỏ qua
                pass

            # Chọn option theo text
            option_xpath = f"//div[@data-type='select-option']//div[contains(@class,'creative-component-single-line') and normalize-space(text())='{region_name}']"
            option = self.wait.until(EC.element_to_be_clickable((By.XPATH, option_xpath)))
            self.driver.execute_script("arguments[0].scrollIntoView(true);", option)
            time.sleep(0.2)
            option.click()
            time.sleep(3)
            logger.info(f"Đã chuyển region sang: {region_name}")
            return True
        except Exception as e:
            logger.error(f"Lỗi khi chọn region '{region_name}': {e}")
            # Thử đóng popover nếu còn mở
            try:
                self.driver.find_element(By.TAG_NAME, "body").click()
            except:
                pass
            return False
    
    def _slugify(self, s: str) -> str:
        """Slugify tên region để làm tên file"""
        s = s.strip().lower()
        s = re.sub(r"[^a-z0-9]+", "_", s)
        s = re.sub(r"_+", "_", s).strip("_")
        return s or "region"

    def save_data(self, data, filename):
        """Lưu dữ liệu chỉ vào file Excel (không timestamp, tạo thư mục nếu cần)"""
        if not data:
            logger.warning("Không có dữ liệu để lưu")
            return
        
        # Tạo DataFrame và loại bỏ các trường không mong muốn nếu có
        df = pd.DataFrame(data)
        for col in ["scraped_at", "page_number"]:
            if col in df.columns:
                df.drop(columns=[col], inplace=True)

        # Nếu filename không có đuôi .xlsx, thêm vào
        excel_filename = filename if filename.endswith('.xlsx') else f"{filename}.xlsx"
        # Tạo thư mục nếu cần
        out_dir = os.path.dirname(excel_filename)
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)
        
        df.to_excel(excel_filename, index=False, engine='openpyxl')
        logger.info(f"✅ Đã lưu {len(df)} hàng vào {excel_filename}")
        
        return excel_filename

    def scrape_week_data(self, year, week, is_first_week=False):
        """Lấy dữ liệu cho một tuần cụ thể"""
        logger.info(f"BẮT ĐẦU LẤY DỮ LIỆU TUẦN {week} NĂM {year}")
        
        try:
            # Mở date selector (lần đầu tiên hay lần sau khác nhau)
            if not self.open_date_selector(is_first_time=is_first_week):
                return []
                
            # Chọn Week option (chỉ cần làm lần đầu)
            if is_first_week:
                if not self.select_week_option():
                    return []
                    
            # Điều hướng đến tuần cụ thể
            if not self.navigate_to_target_week(year, week):
                return []
                
            # Lấy dữ liệu từ tất cả các trang
            week_data = self.navigate_all_pages()
            
            # Thêm metadata
            for row in week_data:
                row['year'] = year
                row['week'] = week
                
            logger.info(f"Hoàn thành tuần {week}/{year}: {len(week_data)} hàng dữ liệu")
            return week_data
            
        except Exception as e:
            logger.error(f"Lỗi khi lấy dữ liệu tuần {week}/{year}: {e}")
            return []
            
    def generate_week_list(self):
        """Tạo danh sách các tuần cần scrape từ tuần 44/2025 về 1/2022"""
        weeks = []
        
        # Bắt đầu từ tuần 44 năm 2025
        current_year = 2025
        current_week = 44
        
        while current_year >= 2022:
            if current_year == 2022 and current_week < 1:
                break
                
            weeks.append((current_year, current_week))
            
            current_week -= 1
            if current_week < 1:
                current_year -= 1
                current_week = 52  # Giả định mỗi năm có 52 tuần
                
        return weeks
        
    def run_full_scrape(self):
        """Chạy toàn bộ quá trình scraping theo từng region, mỗi region 1 file trong thư mục top_product"""
        try:
            logger.info("BẮT ĐẦU QUÉT DỮ LIỆU TIKTOK CREATIVE CENTER")
            logger.info("=" * 60)
            
            # Bước 1: Truy cập website
            self.access_website()
            
            # Bước 2: Lấy danh sách regions và sắp xếp ưu tiên
            regions = self.get_all_regions()
            if not regions:
                regions = ["All regions", "Vietnam"]
            else:
                ordered = []
                if "All regions" in regions:
                    ordered.append("All regions")
                if "Vietnam" in regions and "Vietnam" not in ordered:
                    ordered.append("Vietnam")
                for r in regions:
                    if r not in ordered:
                        ordered.append(r)
                regions = ordered

            logger.info(f"Danh sách regions sẽ scrape: {regions}")

            # Bước 3: Tạo danh sách tuần cần scrape (đầy đủ, không giới hạn)
            weeks_to_scrape = self.generate_week_list()
            logger.info(f"Sẽ scrape {len(weeks_to_scrape)} tuần từ 44/2025 về 1/2022")
            
            # Bước 4: Lặp qua từng region
            for region_idx, region_name in enumerate(regions, start=1):
                try:
                    logger.info("-" * 60)
                    logger.info(f"[{region_idx}/{len(regions)}] Bắt đầu region: {region_name}")

                    # Chọn region
                    if region_name == "All regions":
                        # Dùng hàm chọn chung để ổn định
                        if not self.select_region(region_name):
                            if not self.change_to_all_regions():
                                logger.error("Không thể chuyển sang All regions. Bỏ qua region này.")
                                continue
                    else:
                        if not self.select_region(region_name):
                            logger.error(f"Bỏ qua region '{region_name}' do không chọn được")
                            continue

                    # Tạo đường dẫn file cho region này
                    slug = self._slugify(region_name)
                    out_path = os.path.join("top_product", f"{slug}.xlsx")
                    
                    # Đọc dữ liệu cũ nếu file đã tồn tại (để tiếp tục từ nơi dừng lại)
                    existing_data = []
                    existing_weeks = set()
                    if os.path.exists(out_path):
                        try:
                            df_existing = pd.read_excel(out_path)
                            existing_data = df_existing.to_dict('records')
                            # Lấy danh sách các tuần đã có
                            if 'year' in df_existing.columns and 'week' in df_existing.columns:
                                existing_weeks = set(zip(df_existing['year'], df_existing['week']))
                            logger.info(f"📂 Tìm thấy file cũ với {len(existing_data)} hàng, {len(existing_weeks)} tuần")
                        except Exception as e:
                            logger.warning(f"Không đọc được file cũ: {e}")

                    region_data = existing_data.copy()
                    total_new_rows = 0

                    # Lặp tuần cho region hiện tại
                    for i, (year, week) in enumerate(weeks_to_scrape):
                        # Bỏ qua tuần đã có trong file
                        if (year, week) in existing_weeks:
                            logger.info(f"⏭️  Bỏ qua tuần {week}/{year} (đã có trong file)")
                            continue
                            
                        logger.info(f"Region {region_name} - Tiến độ tuần: {i+1}/{len(weeks_to_scrape)}")
                        week_data = self.scrape_week_data(year, week, is_first_week=(i == 0 and len(existing_weeks) == 0))
                        
                        if week_data:
                            region_data.extend(week_data)
                            total_new_rows += len(week_data)
                            logger.info(f"✅ Region {region_name}: +{len(week_data)} hàng từ tuần {week}/{year}")
                            
                            # LƯU NGAY SAU MỖI TUẦN để tránh mất dữ liệu
                            try:
                                self.save_data(region_data, out_path)
                                logger.info(f"💾 Đã lưu {len(region_data)} hàng vào {out_path}")
                            except Exception as save_err:
                                logger.error(f"Lỗi khi lưu file: {save_err}")
                        else:
                            logger.warning(f"Region {region_name}: Không có dữ liệu cho tuần {week}/{year}")

                        # Nghỉ nhẹ để tránh bị chặn
                        if i < len(weeks_to_scrape) - 1:
                            time.sleep(2)

                    if total_new_rows == 0 and len(existing_data) == 0:
                        logger.warning(f"Region {region_name}: Không thu được dữ liệu mới")
                    else:
                        logger.info(f"🎉 Region '{region_name}' hoàn thành: Tổng {len(region_data)} hàng ({total_new_rows} hàng mới)")
                        
                except Exception as re:
                    logger.error(f"Lỗi khi xử lý region '{region_name}': {re}")
                    continue
            
            logger.info("✅ Hoàn tất tất cả regions")
            
        except Exception as e:
            logger.error(f"Lỗi nghiêm trọng: {e}")
            
        finally:
            logger.info("Đóng trình duyệt...")
            self.driver.quit()

def main():
    """Hàm chính"""
    scraper = TikTokAdvancedScraper()
    
    try:
        scraper.run_full_scrape()
    except KeyboardInterrupt:
        logger.info("Dừng bởi người dùng (Ctrl+C)")
    except Exception as e:
        logger.error(f"Lỗi không mong đợi: {e}")
    finally:
        try:
            scraper.driver.quit()
        except:
            pass

if __name__ == "__main__":
    main()
