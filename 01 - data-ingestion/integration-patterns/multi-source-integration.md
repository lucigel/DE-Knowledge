## ❓ Vấn đề

Doanh nghiệp thực tế hiếm khi lưu toàn bộ dữ liệu ở một Database duy nhất. Thường thì: 
- Dữ liệu khách hàng nằm ở CRM (Salesforce).
- Dữ liệu tài chính nằm ở ERP (SAP, Oracle).
- Dữ liệu ứng dụng nằm ở Operational DB (PostgreSQL, MySQL).
- Dữ liệu hành vi người dùng (Clickstream) đổ về liên tục từ hệ thống Kafka.

Vấn đề là: Mỗi hệ thống này có một định dạng dữ liệu (JSON, Relational, XML), tốc độ sinh ra (Batch hàng ngày vs Real-time) và cấu trúc khác nhau. Làm thế nào để gom tất cả chúng về một nơi thống nhất (Centralized) để team Data Analytics có thể query mà không làm sập các hệ thống nguồn đó?

## 💡 Giải pháp & Tư duy

Nguyên tắc vàng ở đây là **Decoupling (Tách rãnh)**. Đừng bắt hệ thống phân tích query trực tiếp vào hệ thống nguồn.
- **Tạo ra một Staging Area (Data Lake / Data Warehouse):** Nơi tất cả dữ liệu nguyên bản (raw data) được "đổ" về trước khi xử lý. 
- **Chuẩn hóa công cụ hút (Ingestion Tool):** Thay vì tự viết hàng trăm script Python thủ công cho từng hệ thống, ta sử dụng các platform có sẵn các "Connectors" (trình kết nối) chuyên dụng.
- **Tư duy theo tốc độ (Velocity):** Phân loại nguồn nào cần kéo dữ liệu ngay lập tức (Streaming/CDC) và nguồn nào có thể gom lại kéo 1 lần vào ban đêm (Batch).

## 🔧 Công cụ / Khái niệm ra đời

Để giải quyết bài toán Multi-source, hệ sinh thái Data Engineering sinh ra các giải pháp:
- **Managed ELT Connectors:** Airbyte, Fivetran, Stitch. Các tool này cung cấp sẵn hàng trăm connector (đọc từ Postgres, Salesforce, Google Ads) và tự động ghi vào Data Warehouse.
- **Streaming Ingestion:** Kafka Connect. Nếu hệ thống nguồn là một stream hoặc ta cần bắt sự thay đổi dữ liệu (CDC) từ DB theo thời gian thực, Kafka Connect đóng vai trò tích hợp.
- **Cloud Native Tools:** AWS Glue, GCP Dataflow.

## 📌 Key Concepts

- **Data Silos (Ốc đảo dữ liệu):** Hiện tượng dữ liệu bị cô lập ở từng phòng ban, hệ thống riêng rẽ. Mục đích của multi-source integration là đập bỏ các Data Silos này.
- **Change Data Capture (CDC):** Kỹ thuật bắt các thao tác INSERT/UPDATE/DELETE từ Database nguồn (như Postgres) để đẩy sang hệ thống đích mà không cần quét lại toàn bộ bảng. 
- **Connectors (Source & Sink):** `Source connector` chịu trách nhiệm đọc dữ liệu (từ API, DB), `Sink connector` chịu trách nhiệm ghi dữ liệu (vào S3, Snowflake).
- **Idempotency trong Ingestion:** Khả năng chạy lại một tiến trình ingest nhiều lần mà kết quả ở hệ thống đích vẫn y hệt chạy 1 lần (không bị duplicate data).

## 💻 Code Example

Dưới đây là một ví dụ tư duy cấu hình một kết nối bằng JSON (thường dùng trong Airbyte hoặc Kafka Connect) thay vì viết code Python phức tạp từ đầu. Ta cấu hình 2 connector để đẩy data về cùng 1 S3.

```json
// Cấu hình Source 1: Lấy từ PostgreSQL bằng JDBC
{
  "name": "postgres-source",
  "config": {
    "connector.class": "io.confluent.connect.jdbc.JdbcSourceConnector",
    "connection.url": "jdbc:postgresql://db-host:5432/crm",
    "table.whitelist": "users,orders",
    "mode": "incrementing", // Chỉ lấy data mới dựa trên cột ID
    "incrementing.column.name": "id"
  }
}

// Cấu hình Source 2: Lấy từ Salesforce API
{
  "name": "salesforce-source",
  "config": {
    "connector.class": "SalesforceSourceConnector",
    "api.key": "SECRET_KEY",
    "object": "Lead",
    "poll.interval.ms": "3600000" // Cứ 1 tiếng gọi API lấy data 1 lần
  }
}
```
*(Trong thực tế, bạn sẽ quản lý các config này qua giao diện UI của Airbyte/Fivetran hoặc via Terraform)*

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"data ingestion architecture multiple sources"`
- `"fivetran elt architecture diagram"`
- `"kafka connect source and sink architecture"`

## 🔗 Related Notes

- [[api-file-ingestion]] — (Sắp tới) Đi sâu vào 2 cách cơ bản nhất để kết nối nguồn: API và File.
- [[change-data-capture]] — (Nếu có) Chi tiết về cách CDC hoạt động để kéo data từ DB.
- [[apache-kafka]] — (Nếu có) Kafka là backbone cho việc gom data từ nhiều nguồn real-time.

## 🧠 Quiz

**Q1: Tại sao chúng ta không nên viết code Python thủ công cho từng hệ thống nguồn (Salesforce, Postgres, MySQL) để lấy dữ liệu?**

<details>
<summary>👁️ Xem đáp án</summary>

Vì nó khó bảo trì và không mở rộng được. Khi API của Salesforce thay đổi, code của bạn sẽ vỡ. Các công cụ như Fivetran hoặc Airbyte đã đóng gói sẵn các "connectors", được test kỹ và tự cập nhật khi API nguồn thay đổi. Kỹ sư DE nên tập trung vào xử lý dữ liệu thay vì bảo trì script kết nối.

</details>

**Q2: Làm thế nào để giải quyết bài toán lấy dữ liệu liên tục từ một Database mà không làm quá tải nó?**

<details>
<summary>👁️ Xem đáp án</summary>

Sử dụng kỹ thuật **CDC (Change Data Capture)**. Thay vì quét (query) trực tiếp bảng dữ liệu liên tục, CDC sẽ đọc các file nhật ký giao dịch (như WAL trong Postgres) để lấy ra những dòng dữ liệu vừa bị thay đổi (Insert/Update/Delete) một cách nhẹ nhàng và theo thời gian thực.

</details>
