# Mini Supermarket POS Management System

Ứng dụng desktop Python quản lý bán hàng siêu thị mini theo mô hình phân lớp gần MVC. Hệ thống hỗ trợ đăng nhập phân quyền, quản lý sản phẩm, danh mục, kho, bán hàng POS, hội viên, tích điểm, giảm giá theo hạng, in hóa đơn PDF, báo cáo doanh thu và AI Assistant hỏi đáp dữ liệu MySQL qua OpenRouter.

## Công nghệ sử dụng

- Python, PyQt6
- MySQL, mysql-connector-python
- pandas, numpy, matplotlib
- OpenCV, pyzbar
- qrcode, Pillow
- reportlab
- OpenRouter API

## Cấu trúc chính

```text
supermarket-pos-python/
├── main.py
├── requirements.txt
├── .env.example
├── database/
│   ├── supermarket.sql
│   └── seed_data.sql
├── app/
│   ├── core/
│   ├── models/
│   ├── repositories/
│   ├── services/
│   ├── controllers/
│   ├── views/
│   └── utils/
├── storage/
│   ├── invoices/
│   ├── qrcodes/
│   ├── reports/
│   └── product_images/
└── tests/
```

## Cài đặt

```powershell
cd D:\PythonProject\SuperMarketSystem\supermarket-pos-python
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
copy .env.example .env
```

Sửa `.env` theo tài khoản MySQL cục bộ nếu cần. Để dùng AI Assistant, cấu hình thêm `OPENROUTER_API_KEY` và `OPENROUTER_MODEL` trong `.env`.

## Tạo database

```powershell
mysql -u root -p < database/supermarket.sql
mysql -u root -p supermarket_pos < database/seed_data.sql
```

`seed_data.sql` có sẵn sản phẩm, hội viên, lịch sử nhập/xuất kho và hóa đơn demo để test dashboard, báo cáo, biểu đồ và in lại PDF hóa đơn.

Nếu đang dùng database đã tạo trước khi có cột giảm giá hóa đơn, chạy lại `database/seed_data.sql` để tự thêm và backfill các cột `subtotal_amount`, `discount_amount`, `discount_percent`.

## Chạy ứng dụng

```powershell
python main.py
```

Tài khoản mẫu:

| Username | Password | Role |
| --- | --- | --- |
| admin | admin123 | admin |
| staff | staff123 | staff |

## Chức năng hiện có

- Dashboard doanh thu theo hôm nay, tuần, tháng.
- Bán hàng POS, tìm/tạo hội viên, áp dụng giảm giá theo hạng.
- In PDF hóa đơn sau thanh toán và in lại PDF từ màn danh sách hóa đơn.
- Lưu tạm tính, số tiền giảm giá và phần trăm giảm giá trực tiếp trên hóa đơn.
- Xuất danh sách hóa đơn đang lọc ra CSV.
- Quản lý sản phẩm, danh mục, tồn kho, nhập/xuất kho, QR sản phẩm.
- Ẩn/hiện lại sản phẩm, khóa/mở hội viên, quản lý nhân viên.
- Quản lý cấu hình hạng hội viên theo điểm và phần trăm giảm giá.
- Báo cáo doanh thu, top sản phẩm, lợi nhuận ước tính, hội viên.
- AI Assistant trả lời câu hỏi như top sản phẩm bán chạy, hội viên chi tiêu nhiều nhất và sản phẩm nên nhập thêm dựa trên dữ liệu MySQL.

## Quy tắc hội viên mặc định

Điểm tích lũy:

```python
earned_points = int(total_amount / 10000)
```

Ngưỡng hạng và giảm giá nằm trong bảng `loyalty_settings`, có thể chỉnh ở màn `Cài đặt`:

| Hạng | Điểm tối thiểu | Giảm giá |
| --- | ---: | ---: |
| Đồng | 0 | 0% |
| Bạc | 100 | 2% |
| Vàng | 300 | 5% |
| Kim cương | 700 | 10% |

## Chạy test

```powershell
python -m unittest discover tests
```

Các test hiện có tập trung vào service logic và fake repository, không cần thao tác trực tiếp lên MySQL thật.
