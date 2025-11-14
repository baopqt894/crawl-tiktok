#!/bin/bash

# Script để cài đặt và chạy TikTok Scraper

echo "=== CHUẨN BỊ MÔI TRƯỜNG TIKTOK SCRAPER ==="

# Kiểm tra Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 không được cài đặt. Vui lòng cài đặt Python3 trước."
    exit 1
fi

# Kiểm tra pip
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 không được cài đặt. Vui lòng cài đặt pip3 trước."
    exit 1
fi

echo "✅ Python3 và pip3 đã sẵn sàng"

# Tạo virtual environment
echo "📦 Đang tạo virtual environment..."
python3 -m venv tiktok_scraper_env

# Kích hoạt virtual environment
echo "🔄 Đang kích hoạt virtual environment..."
source tiktok_scraper_env/bin/activate

# Upgrade pip
echo "⬆️ Đang upgrade pip..."
pip install --upgrade pip

# Cài đặt các package cần thiết
echo "📥 Đang cài đặt dependencies..."
pip install -r requirements.txt

# Cài đặt ChromeDriver (sử dụng webdriver-manager)
echo "🌐 Đang cài đặt ChromeDriver..."
python3 -c "
from selenium import webdriver
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service

print('Downloading ChromeDriver...')
chrome_driver_path = ChromeDriverManager().install()
print(f'ChromeDriver installed at: {chrome_driver_path}')
"

echo ""
echo "🎉 CÀI ĐẶT HOÀN TẤT!"
echo ""
echo "Để chạy scraper, sử dụng các lệnh sau:"
echo ""
echo "1. Kích hoạt virtual environment:"
echo "   source tiktok_scraper_env/bin/activate"
echo ""
echo "2. Chạy scraper cơ bản:"
echo "   python3 tiktok_scraper.py"
echo ""
echo "3. Chạy scraper nâng cao:"
echo "   python3 tiktok_advanced_scraper.py"
echo ""
echo "4. Tắt virtual environment khi xong:"
echo "   deactivate"
echo ""

read -p "Bạn có muốn chạy scraper ngay bây giờ? (y/n): " answer
if [[ $answer == "y" || $answer == "Y" ]]; then
    echo "🚀 Đang khởi chạy TikTok Advanced Scraper..."
    python3 tiktok_advanced_scraper.py
fi
