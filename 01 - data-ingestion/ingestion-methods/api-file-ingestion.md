# API Ingestion vs File-based Ingestion

## ❓ Vấn đề

Khi ingest dữ liệu từ bên thứ ba (bank, ad platforms, CRM), team thường nhận được 2 kiểu “cửa vào” phổ biến:

- **File-based**: đối tác xuất CSV/JSON/Parquet lên SFTP hoặc S3
- **API-based**: đối tác cung cấp REST/GraphQL API để bạn gọi lấy dữ liệu

Nếu chọn sai phương án hoặc triển khai thiếu pattern chuẩn, bạn rất dễ gặp:

- API bị **rate limit** hoặc trả lỗi 5xx gây thiếu dữ liệu
- file quá lớn khiến pipeline **OOM** hoặc chạy quá lâu
- schema drift (cột mới/cột mất) làm downstream gãy
- chạy lại job gây **duplicate** vì không idempotent

## 💡 Giải pháp & Tư duy

Tư duy chọn ingestion method thường theo 3 trục:

- **Volume**: dữ liệu lớn (bulk) thường hợp file-based hơn
- **Latency**: cần gần real-time thường hợp API/webhook hơn
- **Reliability/Governance**: cần audit, replay, idempotency, DLQ

### Khi nào chọn File-based

- dữ liệu lớn, batch theo ngày/giờ
- đối tác dễ export file hơn là build API ổn định
- bạn muốn pattern **event-driven**: file xuất hiện → trigger pipeline

### Khi nào chọn API-based

- dữ liệu nhỏ hơn, cần cập nhật liên tục hoặc micro-batch
- bạn cần filter theo thời gian, pagination, cursor-based incremental
- có thể kết hợp **webhook** để giảm polling

## 🔧 Công cụ / Khái niệm ra đời

- **Polling vs Webhook** (API): pull định kỳ vs push khi có sự kiện mới
- **Triggers/Sensors** (File): S3 event notifications, Airflow sensors
- **Cursor/Watermark** (API incremental): last_updated, page token, since_id

## 📌 Key Concepts

- **Rate limiting**: xử lý 429 bằng backoff + retry có giới hạn
- **Pagination**: page token / cursor, không giả định trả về “1 lần là hết”
- **Idempotency**: rerun không tạo duplicate (dedupe key, upsert semantics)
- **DLQ**: record lỗi (file lỗi, response lỗi) để xử lý sau thay vì “chết pipeline”
- **Raw-first**: ingest raw rồi mới transform (phù hợp ELT)

## 💻 Code Example

```python
import time
import requests

def fetch_paginated(base_url: str, api_key: str):
    headers = {"Authorization": f"Bearer {api_key}"}
    next_url = base_url
    rows = []

    while next_url:
        r = requests.get(next_url, headers=headers, timeout=30)

        if r.status_code == 429:
            # Simple backoff (demo). In production: exponential backoff + jitter.
            time.sleep(60)
            continue

        r.raise_for_status()
        payload = r.json()
        rows.extend(payload.get("data", []))
        next_url = payload.get("next_page_link")

    return rows
```

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"polling vs webhook architecture"`
- `"s3 event driven ingestion pipeline"`
- `"api pagination cursor based ingestion"`

## 🔗 Related Notes

- [[multi-source-integration]] — khi bạn ingest từ nhiều nguồn cùng lúc về một staging area.
- [[airflow-overview]] — orchestration để schedule/pause/retry ingestion jobs.
- [[data-change-management]] — nếu cần incremental theo thay đổi DB (CDC).

## 🧠 Quiz

**Q1: Khi nào file-based ingestion hợp hơn API ingestion?**
<details>
<summary>👁️ Xem đáp án</summary>
Khi dữ liệu bulk rất lớn và chỉ cần batch theo lịch (daily/hourly). File-based thường đơn giản hơn, ổn định hơn về throughput và giảm áp lực lên API của đối tác.
</details>

**Q2: Vì sao idempotency quan trọng trong ingestion?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì ingestion jobs có thể retry hoặc rerun. Nếu không idempotent, bạn dễ tạo duplicate data hoặc lệch trạng thái downstream.
</details>

---
**Tags:** #data-engineering #ingestion #api #file #concept #intermediate
