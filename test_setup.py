#!/usr/bin/env python3
"""
Test script để kiểm tra setup và kết nối
"""

import sys
import importlib
import subprocess
from datetime import datetime

def check_python_version():
    """Kiểm tra version Python"""
    print("🔍 Kiểm tra Python version...")
    version = sys.version_info
    print(f"   Python {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Cần Python 3.8 trở lên")
        return False
    else:
        print("✅ Python version OK")
        return True

def check_package(package_name, import_name=None):
    """Kiểm tra package đã cài đặt chưa"""
    if import_name is None:
        import_name = package_name
        
    try:
        importlib.import_module(import_name)
        print(f"✅ {package_name} đã cài đặt")
        return True
    except ImportError:
        print(f"❌ {package_name} chưa cài đặt")
        return False

def install_package(package_name):
    """Cài đặt package bằng pip"""
    try:
        print(f"📦 Đang cài đặt {package_name}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package_name])
        print(f"✅ Đã cài đặt {package_name}")
        return True
    except subprocess.CalledProcessError:
        print(f"❌ Không thể cài đặt {package_name}")
        return False

def test_selenium():
    """Test Selenium setup"""
    try:
        print("🔍 Kiểm tra Selenium...")
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        from webdriver_manager.chrome import ChromeDriverManager
        from selenium.webdriver.chrome.service import Service
        
        print("✅ Selenium import OK")
        
        # Test ChromeDriver
        print("🔍 Kiểm tra ChromeDriver...")
        options = Options()
        options.add_argument("--headless")  # Chạy ẩn
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        
        # Test truy cập Google
        driver.get("https://www.google.com")
        title = driver.title
        driver.quit()
        
        print(f"✅ ChromeDriver OK - Test page title: {title}")
        return True
        
    except Exception as e:
        print(f"❌ Selenium/ChromeDriver lỗi: {e}")
        return False

def test_tiktok_access():
    """Test truy cập TikTok Creative Center"""
    try:
        print("🔍 Kiểm tra truy cập TikTok Creative Center...")
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        from webdriver_manager.chrome import ChromeDriverManager
        from selenium.webdriver.chrome.service import Service
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        
        options = Options()
        options.add_argument("--headless")
        options.add_argument("--no-sandbox") 
        options.add_argument("--disable-dev-shm-usage")
        
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        
        # Truy cập TikTok Creative Center
        url = "https://ads.tiktok.com/business/creativecenter/top-products/pc/en"
        driver.get(url)
        
        # Đợi trang load
        wait = WebDriverWait(driver, 20)
        
        # Kiểm tra title
        title = driver.title
        print(f"   Page title: {title}")
        
        # Kiểm tra có element cần thiết không
        try:
            wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            print("✅ TikTok Creative Center accessible")
            success = True
        except:
            print("❌ Không thể load TikTok Creative Center")
            success = False
            
        driver.quit()
        return success
        
    except Exception as e:
        print(f"❌ Lỗi truy cập TikTok: {e}")
        return False

def main():
    """Hàm chính"""
    print("🚀 KIỂM TRA THIẾT LẬP TIKTOK SCRAPER")
    print("=" * 50)
    print(f"Thời gian: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    all_ok = True
    
    # 1. Kiểm tra Python version
    if not check_python_version():
        all_ok = False
    print()
    
    # 2. Kiểm tra các package cần thiết
    print("📦 Kiểm tra packages...")
    packages = [
        ("selenium", "selenium"),
        ("pandas", "pandas"), 
        ("webdriver-manager", "webdriver_manager"),
        ("openpyxl", "openpyxl")
    ]
    
    missing_packages = []
    for package_name, import_name in packages:
        if not check_package(package_name, import_name):
            missing_packages.append(package_name)
            all_ok = False
    
    print()
    
    # 3. Cài đặt packages thiếu
    if missing_packages:
        print("📥 Cài đặt packages thiếu...")
        for package in missing_packages:
            install_package(package)
        print()
    
    # 4. Test Selenium
    if not test_selenium():
        all_ok = False
    print()
    
    # 5. Test truy cập TikTok
    if not test_tiktok_access():
        all_ok = False
    print()
    
    # Kết quả cuối cùng
    print("=" * 50)
    if all_ok:
        print("🎉 TẤT CẢ KIỂM TRA ĐỀU THÀNH CÔNG!")
        print("✅ Bạn có thể chạy scraper bằng lệnh:")
        print("   python3 tiktok_advanced_scraper.py")
    else:
        print("❌ CÓ VẤN ĐỀ CẦN KHẮC PHỤC")
        print("💡 Vui lòng kiểm tra lại các lỗi ở trên")
    print("=" * 50)

if __name__ == "__main__":
    main()
