#!/usr/bin/env python3
"""
Quick Start Script - Chạy nhanh TikTok Scraper
"""

import os
import sys
import subprocess

def run_command(command, description):
    """Chạy lệnh và hiển thị kết quả"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} thành công")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} thất bại: {e}")
        return False

def main():
    print("🚀 TIKTOK SCRAPER - CHẠY NHANH")
    print("=" * 40)
    
    # 1. Kiểm tra Python
    print("🔍 Kiểm tra Python...")
    if sys.version_info < (3, 8):
        print("❌ Cần Python 3.8+")
        return
    print("✅ Python OK")
    
    # 2. Cài đặt dependencies
    if not run_command("pip3 install -r requirements.txt", "Cài đặt dependencies"):
        print("💡 Thử: pip install -r requirements.txt")
    
    # 3. Chạy test
    print("\n🧪 Chạy kiểm tra setup...")
    python_cmd = "/Users/devserver/DataVis/Data/.venv/bin/python"
    if run_command(f"{python_cmd} test_setup.py", "Kiểm tra setup"):
        print("\n🎉 Setup thành công! Bắt đầu scraping...")
        
        # 4. Chạy scraper
        print("🕷️ Khởi động scraper...")
        os.system(f"{python_cmd} tiktok_advanced_scraper.py")
    else:
        print("\n❌ Setup chưa hoàn tất. Vui lòng kiểm tra lại.")

if __name__ == "__main__":
    main()
