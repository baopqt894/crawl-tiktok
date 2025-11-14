# TikTok Creative Center Scraper

Công cụ tự động thu thập dữ liệu sản phẩm trending từ TikTok Creative Center.

## 📋 Tính năng

- ✅ Tự động chuyển khu vực từ Vietnam sang "All regions"
- ✅ Chọn dữ liệu theo tuần từ tuần 44/2025 lùi về năm 2022
- ✅ Thu thập toàn bộ dữ liệu qua 25 trang
- ✅ Xuất dữ liệu ra CSV, JSON và Excel
- ✅ Xử lý lỗi và retry tự động
- ✅ Log chi tiết quá trình thực hiện

## 🛠 Cài đặt

### Yêu cầu hệ thống
- Python 3.8+
- Chrome browser
- macOS/Linux/Windows

### Cài đặt nhanh

```bash
# Chạy script cài đặt tự động
./setup_and_run.sh
```

### Cài đặt thủ công

```bash
# Tạo virtual environment
python3 -m venv tiktok_scraper_env
source tiktok_scraper_env/bin/activate

# Cài đặt dependencies
pip install -r requirements.txt

# Chạy scraper
python3 tiktok_advanced_scraper.py
```

## 📊 Dữ liệu thu thập

Script sẽ thu thập các thông tin sau cho mỗi sản phẩm:

| Trường | Mô tả |
|--------|--------|
| `product_name` | Tên sản phẩm |
| `category_path` | Đường dẫn phân loại |
| `popularity` | Độ phổ biến |
| `popularity_change` | Thay đổi độ phổ biến |
| `ctr` | Click-through rate |
| `cvr` | Conversion rate |
| `cpa` | Cost per acquisition |
| `cost` | Chi phí |
| `likes` | Số lượt thích |
| `shares` | Số lượt chia sẻ |
| `comments` | Số bình luận |
| `impressions` | Số lần hiển thị |
| `view_rate_6s` | Tỷ lệ xem 6 giây |
| `year` | Năm |
| `week` | Tuần |
| `page_number` | Số trang |
| `scraped_at` | Thời gian thu thập |

## 📁 Cấu trúc file output

```
tiktok_week_44_2025_20241113_143022.csv
tiktok_week_44_2025_20241113_143022.json
tiktok_week_44_2025_20241113_143022.xlsx
tiktok_all_weeks_data_20241113_150045.csv
tiktok_all_weeks_data_20241113_150045.json
tiktok_all_weeks_data_20241113_150045.xlsx
```

## 🚀 Cách sử dụng

### Script cơ bản
```bash
python3 tiktok_scraper.py
```

### Script nâng cao (khuyên dùng)
```bash
python3 tiktok_advanced_scraper.py
```

### Tùy chỉnh số tuần cần scrape

Mở file `tiktok_advanced_scraper.py` và chỉnh sửa:

```python
# Trong hàm run_full_scrape()
weeks_to_scrape = weeks_to_scrape[:5]  # Chỉ lấy 5 tuần đầu
```

Thay đổi số `5` thành số tuần bạn muốn.

## ⚙️ Cấu hình

### Thời gian chờ
```python
# Thay đổi trong __init__
self.wait = WebDriverWait(self.driver, 30)  # 30 giây
```

### Delay giữa các request
```python
# Trong run_full_scrape()
time.sleep(10)  # 10 giây giữa các tuần
```

## 📝 Log và Debug

Script sử dụng Python logging để ghi log:

```
2024-11-13 14:30:22,123 - INFO - BẮT ĐẦU QUÉT DỮ LIỆU TIKTOK CREATIVE CENTER
2024-11-13 14:30:25,456 - INFO - Đang truy cập: https://ads.tiktok.com/...
2024-11-13 14:30:30,789 - INFO - Đang chuyển sang 'All regions'...
```

## 🔧 Xử lý sự cố

### Lỗi Chrome driver
```bash
# Cài đặt lại ChromeDriver
pip install --upgrade webdriver-manager
```

### Lỗi timeout
- Tăng thời gian chờ trong code
- Kiểm tra kết nối internet
- Thử chạy vào thời điểm khác

### Lỗi selector không tìm thấy
- TikTok có thể đã thay đổi giao diện
- Cần cập nhật các CSS selector trong code

### Lỗi rate limiting
- Tăng thời gian delay giữa các request
- Sử dụng proxy nếu cần

## 📈 Tối ưu hóa

### Chạy nhanh hơn
```python
# Giảm delay
time.sleep(2)  # Thay vì 10 giây

# Giảm số trang
max_pages = 5  # Thay vì 25
```

### Chạy ổn định hơn
```python
# Tăng delay
time.sleep(15)  # Tăng lên 15 giây

# Tăng timeout
self.wait = WebDriverWait(self.driver, 60)  # 60 giây
```

## 🤝 Đóng góp

1. Fork repository
2. Tạo feature branch
3. Commit changes
4. Push to branch
5. Create Pull Request

## ⚠️ Lưu ý quan trọng

1. **Tuân thủ Terms of Service**: Đảm bảo việc scraping không vi phạm điều khoản sử dụng của TikTok
2. **Respect rate limits**: Không gửi quá nhiều request trong thời gian ngắn
3. **Backup dữ liệu**: Script tự động lưu backup sau mỗi tuần
4. **Monitor logs**: Theo dõi log để phát hiện lỗi sớm

## 📞 Hỗ trợ

Nếu gặp vấn đề:
1. Kiểm tra log trong terminal
2. Đảm bảo Chrome browser được cập nhật
3. Thử chạy lại với delay cao hơn
4. Kiểm tra kết nối internet

## 📄 License

MIT License - Xem file LICENSE để biết chi tiết.
