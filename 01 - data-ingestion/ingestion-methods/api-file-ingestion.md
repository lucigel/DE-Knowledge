## ❓ Vấn đề

Khi cần lấy dữ liệu từ một đối tác hoặc hệ thống bên thứ 3 (ví dụ: lấy tỷ giá ngoại tệ từ ngân hàng, danh sách quảng cáo từ Facebook Ads), chúng ta thường đối mặt với 2 sự lựa chọn:
1. Đối tác sẽ gửi cho bạn một file CSV/JSON ném vào một server FTP hoặc S3 bucket.
2. Đối tác cung cấp cho bạn một API (REST/GraphQL) để bạn tự viết code gọi lấy dữ liệu.

Vấn đề là: Khi nào thì dùng cách nào? Xử lý thế nào nếu API giới hạn số lượt gọi (rate limit) hoặc file đối tác gửi lên bị lỗi định dạng, hoặc file quá to không thể đọc hết một lần?

## 💡 Giải pháp & Tư duy

Người kỹ sư DE cần nắm rõ ưu nhược điểm để đưa ra pattern tích hợp phù hợp:

**1. File-based Ingestion (Tích hợp qua File)**
- Phù hợp với: Dữ liệu lớn (Bulk data), chạy định kỳ (Batch processing - ví dụ cuối ngày chốt sổ).
- Tư duy: Dùng cơ chế **Event-driven** (Ví dụ: khi file `.csv` vừa được thả vào S3, tự động trigger AWS Lambda hoặc Airflow chạy job xử lý file đó). 
- Rủi ro: File format bị sai (schema drift), bị thiếu file.

**2. API Ingestion (Tích hợp qua API)**
- Phù hợp với: Dữ liệu nhỏ, cần cập nhật liên tục (Real-time / Micro-batch), dữ liệu thay đổi trạng thái liên tục.
- Tư duy: Quản lý trạng thái gọi (Cursor). Phải biết xử lý **Pagination** (phân trang, vì API không trả về 1 triệu user cùng lúc) và **Rate Limiting** (nếu gọi quá nhanh API sẽ chặn).

## 🔧 Công cụ / Khái niệm ra đời

- **Polling vs Webhooks (API):**
  - *Polling:* Bạn chủ động viết script cứ 5 phút hỏi server đối tác: "Có data mới không?".
  - *Webhook:* Bạn tạo ra một endpoint. Khi đối tác có data mới, họ chủ động bắn (push) vào endpoint của bạn.
- **Cloud Sensors / Triggers (File):** AWS S3 Event Notifications, Airflow S3Sensor/FileSensor.

## 📌 Key Concepts

- **Rate Limiting:** Cơ chế bảo vệ server API (ví dụ: chỉ cho phép 100 requests/phút). Code của DE phải biết "ngủ" (sleep) hoặc dùng backoff-retry (thử lại sau một khoảng thời gian tăng dần) khi gặp lỗi 429 (Too Many Requests).
- **Pagination (Phân trang):** Kỹ thuật lấy dữ liệu thành từng cụm. Response API thường kèm một `next_page_token` để lần gọi tiếp theo biết phải bắt đầu từ đâu.
- **Idempotency (Tính luỹ đẳng):** Dù bạn lỡ đọc file đó 2 lần, hoặc gọi API lấy cùng 1 data 2 lần, kết quả ghi vào Database vẫn không bị trùng lặp.
- **Dead-letter Queue (DLQ):** Khi file bị lỗi hoặc API trả về format lạ, ta không làm chết pipeline mà đẩy dòng dữ liệu lỗi đó vào DLQ để kỹ sư kiểm tra sau.

## 💻 Code Example

Ví dụ về tư duy xử lý API Ingestion bằng Python, giải quyết bài toán Pagination và Rate Limit cơ bản.

```python
import requests
import time

def fetch_data_from_api(base_url, api_key):
    headers = {"Authorization": f"Bearer {api_key}"}
    next_url = base_url
    all_data = []

    while next_url:
        response = requests.get(next_url, headers=headers)
        
        # Xử lý Rate Limit (HTTP 429)
        if response.status_code == 429:
            print("Bị Rate Limit! Ngủ 60s rồi thử lại...")
            time.sleep(60)
            continue # Gọi lại vòng lặp với cùng next_url
            
        response.raise_for_status() # Báo lỗi nếu có mã HTTP 4xx, 5xx khác
        
        data_payload = response.json()
        all_data.extend(data_payload['data']) # Gom data
        
        # Xử lý Pagination (lấy token trang tiếp theo)
        next_url = data_payload.get('next_page_link') 
        
    return all_data

# Tư duy: Data sau khi lấy xong nên ghi thô (raw) ra File (Parquet/JSON) lên S3
# chứ không nên transform ngay lập tức.
```

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"polling vs webhook architecture"`
- `"event driven file processing aws s3"`
- `"api pagination logic diagram"`

## 🔗 Related Notes

- [[multi-source-integration]] — Tư duy cấu trúc để đưa cả API và File về cùng Data Lake.
- [[apache-airflow]] — Nơi các script Python gọi API này sẽ được lên lịch (schedule) chạy hàng ngày.

## 🧠 Quiz

**Q1: Nếu đối tác ngân hàng muốn gửi cho bạn toàn bộ lịch sử giao dịch của 10 triệu người dùng, bạn nên chọn File-based hay API Ingestion? Tại sao?**

<details>
<summary>👁️ Xem đáp án</summary>

Nên chọn **File-based Ingestion** (bảo họ xuất ra file CSV/Parquet rồi đẩy lên S3/SFTP). Nếu dùng API, bạn sẽ phải xử lý việc chia nhỏ 10 triệu records thành hàng nghìn request (Pagination), rất tốn thời gian, dễ đứt kết nối giữa chừng và tạo tải không cần thiết lên server API của đối tác.

</details>

**Q2: Webhook khác Polling ở điểm cốt lõi nào?**

<details>
<summary>👁️ Xem đáp án</summary>

- **Polling** là cơ chế Kéo (Pull): Bạn (Client) phải liên tục hỏi Server xem có dữ liệu mới không.
- **Webhook** là cơ chế Đẩy (Push): Bạn tạo sẵn một địa chỉ nhận thư (Endpoint). Khi Server có sự kiện/dữ liệu mới, nó sẽ tự động gửi thẳng vào địa chỉ đó. Webhook real-time hơn và tiết kiệm resource hơn Polling.

</details>
