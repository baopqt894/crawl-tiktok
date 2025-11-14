# 🚀 TikTok Creative Center Scraper

## Hướng dẫn sử dụng nhanh

### Bước 1: Cài đặt (Chọn 1 trong 3 cách)

#### Cách 1: Tự động (Khuyến nghị)
```bash
./setup_and_run.sh
```

#### Cách 2: Python script
```bash
python3 quick_start.py
```

#### Cách 3: Thủ công
```bash
pip3 install -r requirements.txt
python3 test_setup.py
python3 tiktok_advanced_scraper.py
```

### Bước 2: Chạy scraper

```bash
python3 tiktok_advanced_scraper.py
```

### Bước 3: Kiểm tra kết quả

Dữ liệu sẽ được lưu trong các file:
- `tiktok_week_XX_YYYY_timestamp.csv`
- `tiktok_week_XX_YYYY_timestamp.json` 
- `tiktok_week_XX_YYYY_timestamp.xlsx`
- `tiktok_all_weeks_data_timestamp.csv/json/xlsx`

## ⚙️ Tùy chỉnh

### Thay đổi số tuần cần scrape
Mở file `tiktok_advanced_scraper.py`, tìm dòng:
```python
weeks_to_scrape = weeks_to_scrape[:5]  # Chỉ lấy 5 tuần đầu
```

Thay số `5` thành số tuần bạn muốn.

### Thay đổi thời gian chờ
```python
time.sleep(10)  # Thay đổi từ 10 giây
```

## 🔧 Xử lý lỗi thường gặp

**Lỗi ChromeDriver:**
```bash
pip install --upgrade webdriver-manager
```

**Lỗi timeout:**
- Tăng delay trong code
- Kiểm tra internet

**Lỗi selector:**
- TikTok đã thay đổi giao diện
- Cần cập nhật selector

## 📊 Dữ liệu thu thập

Script sẽ lấy các thông tin:
- Tên sản phẩm và category
- Popularity, CTR, CVR, CPA
- Cost, Likes, Shares, Comments
- Impressions, 6s View Rate
- Metadata: year, week, page, timestamp

## 🎯 Mục tiêu

- ✅ Truy cập trang TikTok Creative Center
- ✅ Chuyển từ Vietnam sang All regions  
- ✅ Chọn từng tuần từ 44/2025 về 1/2022
- ✅ Lấy hết 25 trang dữ liệu mỗi tuần
- ✅ Export CSV/JSON/Excel

## 📞 Hỗ trợ

Nếu gặp vấn đề:
1. Chạy `python3 test_setup.py` để kiểm tra
2. Xem log trong terminal để debug
3. Đảm bảo Chrome browser được cập nhật
4. Thử tăng thời gian delay
