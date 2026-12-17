# Bài tập Publisher–Subscriber với RabbitMQ

Mô phỏng đăng ký môn: 
- Publisher gửi sự kiện đến fanout exchange; 
- Email, Học phí và Thời khóa biểu nhận qua queue riêng. Email chỉ in ra màn hình; đơn giá giả lập là **500.000 đồng/tín chỉ**. 
- Mỗi sự kiện có mã thông báo, mã sinh viên, mã môn và số tín chỉ. Học phí ghi vào SQLite trong `.state/`; thời khóa biểu và thống kê lưu trong bộ nhớ khi chương trình chạy.

## Cấu trúc và cách chạy

Các service nằm trong `services/`; `publisher.py` gửi thông báo, `common.py` kết nối RabbitMQ, `shared_queue_demo.py` mô phỏng queue chung. `compose.yaml` cấu hình RabbitMQ và `evidence/` chứa ảnh minh chứng.

Trong thư mục này, chạy `docker compose up -d --wait`, sau đó tạo môi trường bằng `python3 -m venv .venv` và cài thư viện bằng `.venv/bin/pip install -r requirements.txt`. Mở terminal riêng cho mỗi service:

```sh
.venv/bin/python -m services.email_service
.venv/bin/python -m services.tuition_service
.venv/bin/python -m services.schedule_service
```

Gửi thử: `.venv/bin/python publisher.py SV01 SA101 3 --id demo-001`. Để chạy Thống kê: `.venv/bin/python -m services.statistics_service`. Dashboard RabbitMQ: http://localhost:15672 (guest/guest).

## Trả lời câu hỏi

### 1. Đăng ký một môn, cả ba service có nhận được không?

Có. Exchange fanout chuyển thông báo `F1-001` vào từng queue đã bind. Email, Học phí và Thời khóa biểu đều nhận được một bản.

![Câu 1: ba service nhận cùng một thông báo](evidence/cau1.png)

### 2. Cả ba đọc chung một queue thì sao?

Các consumer cạnh tranh nhận message, mỗi message được giao cho một consumer tại một thời điểm thay vì được sao chép cho cả ba. 
Thực nghiệm dùng queue thử nghiệm riêng: mỗi mã `shared-01` đến `shared-09` được một consumer nhận, phân chia cụ thể có thể khác giữa các lần chạy.

![Câu 2: các consumer chia nhau thông báo từ queue chung](evidence/cau2.png)

### 3. Tắt Học phí, đăng ký năm môn rồi bật lại?

Nhận đủ năm thông báo trong thử nghiệm. Queue Học phí đã được tạo và bind trước khi gửi nên giữ message khi service tắt. Ảnh cho thấy `homework.tuition` có 5 message chờ và sau đó xử lý đủ năm. Nếu queue chưa được bind lúc gửi thì message cũ không được chuyển đến queue đó. Queue durable và message persistent còn giúp giữ message khi broker khởi động lại; ảnh này kiểm tra trường hợp **service** tắt, không phải thử khởi động lại broker.

![Câu 3: năm message chờ và được Học phí xử lý](evidence/cau3.png)

### 4. Thêm Thống kê có cần sửa Đăng ký?

Không. Chạy `services/statistics_service.py` để tạo queue riêng và bind vào cùng exchange; publisher tiếp tục gửi như cũ. Ảnh cho thấy Thống kê nhận sự kiện mới `C4-001`. Queue mới chỉ nhận sự kiện được gửi sau khi bind.

![Câu 4: subscriber Thống kê nhận sự kiện](evidence/cau4.png)

### 5. Gửi hai lần cùng một thông báo thì học phí thế nào?

Học phí chỉ cộng một lần. Subscriber lưu mã thông báo đã xử lý. Khi nhận lại cùng ID, nó bỏ qua và tổng giữ nguyên. Ảnh cho thấy hai lần gửi `C5-004`, lần đầu cộng 1.500.000 đồng, lần sau bỏ qua. Cần giữ cùng nội dung khi gửi lại một ID.

![Câu 5: bỏ qua thông báo trùng](evidence/cau5.png)
