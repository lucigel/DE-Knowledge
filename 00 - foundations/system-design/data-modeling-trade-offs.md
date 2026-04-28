# Data Modeling Trade-offs

## ❓ Vấn đề

Trong data systems, model dữ liệu "đẹp" về mặt lý thuyết chưa chắc chạy tốt ở production. Nếu model không bám query patterns và SLA, hệ thống sẽ:

- query chậm
- pipeline khó mở rộng
- chi phí scan/storage tăng nhanh

## 💡 Giải pháp & Tư duy

Data modeling là bài toán trade-off giữa:

- flexibility vs performance
- normalization vs denormalization
- write simplicity vs read efficiency

Không có mô hình "đúng tuyệt đối"; chỉ có mô hình phù hợp với use case cụ thể.

## 🔧 Công cụ / Khái niệm ra đời

- **OLTP-style modeling**: normalize để giảm redundancy, tối ưu transactional integrity
- **OLAP-style modeling**: star/snowflake, pre-aggregation, denormalization có kiểm soát
- **Serving models**: query-first tables/materializations theo access patterns

## 📌 Key Concepts

- **Model theo query trước**: biết dashboard/API cần gì trước khi chốt schema
- **Denormalization có chủ đích**: chấp nhận duplication để đổi lấy read speed
- **Late-binding vs strict contracts**: linh hoạt schema nhanh nhưng tăng governance cost
- **Dimension/fact separation**: giúp scale analytics queries tốt hơn

## 💻 Code Example

```sql
-- Normalized (transactional)
CREATE TABLE customers (
  customer_id BIGINT PRIMARY KEY,
  customer_name TEXT
);

CREATE TABLE orders (
  order_id BIGINT PRIMARY KEY,
  customer_id BIGINT,
  amount DECIMAL(12,2),
  created_at TIMESTAMP
);
```

```sql
-- Analytics-serving table (denormalized)
CREATE TABLE orders_enriched AS
SELECT
  o.order_id,
  o.customer_id,
  c.customer_name,
  o.amount,
  DATE_TRUNC('day', o.created_at) AS order_day
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id;
```

## 🔗 Related Notes

- [[sql-fundamentals]] — nền tảng relational/query thinking.
- [[partitioning-strategy]] — model tốt cần đi cùng partitioning hợp lý.
- [[dbt-overview]] — materialized models để phục vụ analytics layer.

## 🧠 Quiz

**Q1: Vì sao một model normalize tốt vẫn có thể fail ở analytics workloads?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì analytics thường cần scan/join lớn trên nhiều bảng. Model quá normalize có thể làm query nặng và tăng latency/cost khi dữ liệu lớn.
</details>

---
**Tags:** #data-engineering #system-design #data-modeling #concept #intermediate
