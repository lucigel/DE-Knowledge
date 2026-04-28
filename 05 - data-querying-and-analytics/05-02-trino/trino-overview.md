# Trino Overview

## ❓ Vấn đề Tool này giải quyết

Dự án gốc Presto được tạo ra bởi Facebook (hiện tại là Meta) để phục vụ cho các bài toán phân tích khối lượng dữ liệu siêu khổng lồ (Hyperscale). Tuy nhiên, cách định hướng phát triển của Meta dần không còn phù hợp với cộng đồng Open Source (các Start-up, Mid-size companies muốn triển khai Cloud-native, phân quyền an toàn, và Kubernetes). Điều này dẫn đến sự phân tách dự án, cần một Query Engine kế thừa sức mạnh của Presto nhưng hướng tới tính cộng đồng và doanh nghiệp vừa/nhỏ nhiều hơn.

## 💡 Giải pháp & Tư duy

**Trino** (trước đây gọi là PrestoSQL) là một bản "Fork" tách ra từ dự án Presto. Các nhà sáng tạo ban đầu của Presto đã tạo ra Trino để phát triển theo hướng Cloud-native, tích hợp mạnh mẽ với Kubernetes, bổ sung các chức năng bảo mật, và hỗ trợ đa dạng hơn các Connectors (Iceberg, Delta Lake). Trino hiện đang là một trong những Distributed SQL Query Engine phổ biến nhất, thậm chí được AWS sử dụng làm core engine bên dưới cho dịch vụ **AWS Athena v3**.

## 🔧 Công cụ / Khái niệm ra đời

Vì là bản Fork, Trino dùng chung gần như toàn bộ kiến trúc lõi với Presto:
- **Kiến trúc Coordinator - Worker:** (Giống hệt Presto).
- **Tính năng Fault-tolerant execution (TFE):** (Cải tiến vượt trội) Ở Presto, nếu query chạy 5 tiếng mà rớt mạng 1 giây ở 1 node, toàn bộ query sẽ FAIL và phải chạy lại từ số 0. Với Trino TFE, engine cho phép retry riêng rẽ từng Node/Stage bị lỗi, đảm bảo các query nặng không bị gãy gánh.
- **Resource Groups:** Cơ chế kiểm soát tài nguyên thông minh (Cấp hạn mức RAM/CPU riêng cho team Data Analyst, và cấp riêng cho team BI để không team nào làm treo hệ thống của team kia).
- **Native dbt Adapter:** Hỗ trợ sâu sát chạy dbt models trực tiếp trên Trino.

## 💻 Cú pháp / Code Examples

Cú pháp SQL của Trino tuân theo tiêu chuẩn ANSI SQL, tương thích hoàn toàn với các truy vấn Presto. Đặc biệt phổ biến là khả năng truy vấn Iceberg/Delta Lake:

### Kết nối Delta Lake / Iceberg

```sql
-- Truy vấn trực tiếp vào bảng Delta
SELECT * FROM delta.default.orders WHERE year = 2026;

-- Truy vấn trực tiếp bảng Apache Iceberg
SELECT * FROM iceberg.analytics.events
WHERE event_date BETWEEN DATE '2026-04-01' AND DATE '2026-04-30';
```

### Chạy dbt trên Trino

Trino cực kỳ thân thiện với dbt. Bạn có thể định nghĩa bảng dưới dạng Iceberg Materialization:

```sql
-- Dbt Model cấu hình để Trino sinh ra file Parquet và đăng ký thành bảng Iceberg
{{ config(
    materialized='incremental',
    incremental_strategy='merge',
    unique_key='order_id',
    file_format='parquet'
) }}

SELECT order_id, status, updated_at
FROM {{ source('raw', 'orders') }}
```

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"trino architecture vs presto"`
- `"trino fault tolerant execution architecture"`
- Nguồn gợi ý: Trang chủ Trino.io, Starburst blog.

## 🔗 Related Notes

- [[presto-overview]] — Trino và Presto chia sẻ chung cấu trúc lõi In-memory MPP. Nắm vững bài Presto là hiểu Trino.
- [[table-formats]] — Trino có bộ connector cực kỳ tối ưu (Native) cho Delta Lake và Apache Iceberg.
- [[dbt-overview]] — Sự kết hợp dbt + Trino + Iceberg tạo ra nền tảng Data Lakehouse hiện đại mã nguồn mở.

## 🧠 Quiz

**Q1: Vì sao lại có cả Presto và Trino dù chúng có chung một cội nguồn mã nguồn? Lựa chọn cái nào cho trường hợp nào?**

<details>
<summary>👁️ Xem đáp án</summary>

Vì sự bất đồng trong hướng phát triển: Meta muốn giữ Presto cho nhu cầu Hyperscale nội bộ của họ, trong khi nhóm tác giả gốc muốn mang nó phục vụ cộng đồng Cloud (AWS, K8s). Nếu bạn ở công ty siêu lớn, có cụm Hadoop On-premise khổng lồ, hãy dùng Presto. Nếu bạn dùng Cloud (AWS/GCP), triển khai Kubernetes, và dùng dbt/Iceberg, hãy chọn Trino. AWS Athena hiện cũng đang dùng lõi Trino.

</details>

---

**Q2: Fault-tolerant execution (TFE) của Trino có ý nghĩa gì đối với Data Engineer?**

<details>
<summary>👁️ Xem đáp án</summary>

Nhờ TFE, các ETL pipelines chạy bằng Trino mất hàng tiếng đồng hồ sẽ không phải chịu cảnh rủi ro "bắt lại từ đầu" do sự cố mạng ở một Node lẻ tẻ. Trino sẽ có cơ chế lưu vết nhỏ để retry lại đúng đoạn bị lỗi. Điều này giúp Trino có thể đe dọa vị trí của Spark trong việc xử lý các Batch Processing Jobs.

</details>

---
**Tags:** #data-engineering #querying #trino #presto #sql #concept #intermediate
