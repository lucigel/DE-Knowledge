## ❓ Vấn đề

Trong một môi trường doanh nghiệp lớn, việc cho phép mọi người truy cập tự do vào Data Warehouse tiềm ẩn 2 rủi ro khổng lồ:
1. **Rủi ro chi phí (Cost):** Các Cloud Data Warehouse (BigQuery, Snowflake) tính tiền theo dung lượng query. Ai đó (hoặc một tool BI bị lỗi cấu hình) chạy một câu `SELECT *` quét bảng 100TB, công ty có thể mất ngay $500 trong vòng vài giây. Làm sao biết ai là thủ phạm?
2. **Rủi ro bảo mật (Security & Compliance):** Một Data Analyst lén lút truy vấn bảng chứa thông tin Thẻ tín dụng và Email khách hàng (PII) rồi tải về máy cá nhân. Nếu không bị phát hiện, công ty có thể bị kiện phá sản theo luật GDPR/HIPAA. Làm sao để có bằng chứng trước pháp luật?

## 💡 Giải pháp & Tư duy

Hệ thống dữ liệu phải có tính năng **Audit Logging (Nhật ký kiểm toán)**.
Nguyên tắc: Mọi hành động tương tác với hệ thống (Đăng nhập, Read/Query data, Write data, Thay đổi quyền) đều phải được ghi lại thành Log (nhật ký) không thể tẩy xóa.

- **Thu thập đủ metadata:** Một dòng Audit Log tiêu chuẩn phải trả lời được câu hỏi: *Who (Ai), What (Làm gì - chạy câu SQL nào), When (Khi nào), Where (Từ IP/Tool nào), và How much (Tốn bao nhiêu CPU/Bytes quét).*
- **Phân tích Log bằng chính Data Warehouse:** Đừng để Log chết trong các file text. Hãy đẩy (Ingest) chính Audit Logs ngược trở lại vào Data Warehouse để team Data có thể query và tạo Dashboard giám sát chi phí/bảo mật.

## 🔧 Công cụ / Khái niệm ra đời

- **Cloud Audit Services:** AWS CloudTrail, GCP Cloud Audit Logs. Ghi lại mọi lệnh gọi API trên hệ thống Cloud.
- **Native Data Warehouse Logs:** Snowflake `QUERY_HISTORY`, BigQuery `INFORMATION_SCHEMA.JOBS`. Các bảng hệ thống này lưu lại mọi câu SQL từng được chạy.
- **Log Analytics Stack:** Elasticsearch + Kibana (ELK Stack) chuyên dùng để search log siêu tốc hoặc Datadog.

## 📌 Key Concepts

- **Cost Attribution (Truy vết chi phí):** Việc gán chi phí (bill) cho từng phòng ban. Ví dụ: Dựa vào Audit log, tính ra Team Marketing chạy query tốn $2000/tháng, Team Product tốn $500/tháng để chia ngân sách.
- **Access Control (RBAC/ABAC):** Audit log chỉ có ý nghĩa khi đi kèm với phân quyền. Role-based Access Control đảm bảo Analyst chỉ thấy dữ liệu họ cần, và Audit log giám sát xem quyền đó có bị lạm dụng không.
- **Compliance (Tuân thủ luật pháp):** Việc giữ Audit log trong ít nhất 1-5 năm là yêu cầu bắt buộc của các chứng chỉ bảo mật (như SOC2, ISO 27001).

## 💻 Code Example

Ví dụ cách dùng SQL trên Google BigQuery để tìm ra **"Top 5 câu query tốn nhiều tiền nhất trong 7 ngày qua và ai là người chạy nó"** dựa vào hệ thống Audit Log tích hợp sẵn (`INFORMATION_SCHEMA`).

```sql
-- Query này chạy trên BigQuery để làm Cost Analytics
SELECT
  user_email,
  query,
  -- Đổi từ Bytes sang Terabytes
  total_bytes_billed / 1000000000000 AS terabytes_billed,
  -- Giả sử giá BigQuery là $5/TB quét
  (total_bytes_billed / 1000000000000) * 5 AS estimated_cost_usd,
  creation_time
FROM
  `region-us`.INFORMATION_SCHEMA.JOBS
WHERE
  creation_time >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
  AND job_type = 'QUERY'
ORDER BY
  total_bytes_billed DESC
LIMIT 5;
```

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"cloudtrail audit logging architecture aws"`
- `"snowflake query history cost monitoring dashboard"`
- `"data warehouse security compliance architecture"`

## 🔗 Related Notes

- [[prometheus]] — Prometheus monitor "Sức khỏe" (CPU/RAM của server), còn Audit Log monitor "Hành vi" (User làm gì với Data).
- [[grafana]] — Grafana là nơi hoàn hảo để vẽ các biểu đồ giám sát chi phí dựa trên dữ liệu từ Audit Log.

## 🧠 Quiz

**Q1: Sự khác biệt cơ bản giữa việc thu thập Log hệ thống (bằng Prometheus) và Audit Log (bằng CloudTrail/Information Schema) là gì?**

<details>
<summary>👁️ Xem đáp án</summary>

Log hệ thống (Metric) trả lời câu hỏi "Máy chủ đang chạy ra sao?" (CPU 90%, RAM đầy). Còn Audit Log (Nhật ký kiểm toán) trả lời câu hỏi về mặt nghiệp vụ/bảo mật: "Ai đã làm gì, lúc nào, chạy câu lệnh nào, truy cập vào bảng dữ liệu nào?".

</details>

**Q2: Tại sao việc đẩy (ingest) Audit Log vào chính Data Warehouse lại là một Best Practice?**

<details>
<summary>👁️ Xem đáp án</summary>

Thay vì lưu file raw JSON trên S3 khó đọc, việc đẩy Audit Log vào Warehouse giúp bạn tận dụng sức mạnh SQL để dễ dàng tính toán chi phí (Cost Attribution), phát hiện bất thường bằng cách JOIN với bảng danh sách nhân viên, và dễ dàng cắm vào các tool BI (Tableau/Grafana) để báo cáo bảo mật hàng ngày cho C-level.

</details>
