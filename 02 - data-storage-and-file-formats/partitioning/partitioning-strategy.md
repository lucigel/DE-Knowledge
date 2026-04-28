# Partitioning Strategy

## ❓ Vấn đề

Bảng `orders` có 1 tỷ records. Mỗi query `WHERE order_date >= '2024-01-01'` phải scan toàn bộ 1 tỷ rows — kể cả khi chỉ cần data 1 tháng. Scale lên hàng trăm queries/giây → database quá tải. DELETE dữ liệu cũ (ví dụ: xóa data năm 2020) cũng mất hàng giờ vì phải xóa từng row.

## 💡 Giải pháp & Tư duy

**Partition** — chia 1 bảng lớn thành nhiều bảng con nhỏ hơn dựa trên điều kiện phân vùng. Mỗi partition hoạt động gần như bảng riêng biệt. Query chỉ đọc partition liên quan (**Partition Pruning**) → giảm I/O hàng chục lần. Xóa data cũ = `DROP PARTITION` (instant) thay vì `DELETE` (scan từng row).

**So sánh với kỹ thuật khác:**

| Kỹ thuật | Mục tiêu | Khác biệt |
|---|---|---|
| **Partition** | Chia 1 bảng thành nhiều phần (trong 1 DB) | Phân chia logic, vẫn 1 bảng |
| **Sharding** | Chia data ra nhiều **node vật lý** | Scale out, distributed system |
| **Indexing** | Tăng tốc tìm kiếm | Không thay đổi cách lưu data |

## 🔧 Công cụ / Khái niệm ra đời

### Các loại Partition

| Loại | Mô tả | Ví dụ |
|---|---|---|
| **RANGE** | Chia theo khoảng giá trị | `sale_date` theo quý/năm |
| **LIST** | Chia theo danh sách cụ thể | `country IN ('VN', 'US', 'UK')` |
| **HASH** | Chia theo hàm băm | `user_id % 4` |
| **COMPOSITE** | Kết hợp nhiều kiểu | `RANGE(date) + LIST(region)` |

### Partition Pruning

Khi query có filter trên cột partition → database tự động **skip** các partitions không liên quan. Đây là lợi ích chính của partitioning.

## 📌 Key Concepts

- **Partition Pruning** là optimization quan trọng nhất: query `WHERE date >= '2024-01-01'` trên bảng partition theo tháng → chỉ đọc partition tháng 1/2024+, skip toàn bộ partitions cũ.
- **Hàm trên cột partition phá vỡ pruning:** `WHERE YEAR(date) = 2024` KHÔNG được pruning vì DBMS không thể infer partition từ expression. Phải viết `WHERE date >= '2024-01-01' AND date < '2025-01-01'`.
- **Mỗi partition cần index riêng** (PostgreSQL, MySQL). Một số hệ thống (Oracle) hỗ trợ Global Index nhưng phổ biến là Local Index.
- **Khi nào nên partition:** bảng > hàng triệu rows, data có tính phân vùng tự nhiên (thời gian, region), query tập trung vào phần nhỏ data, cần xóa data theo khối.
- **Giới hạn:** PostgreSQL nên < 1000 partitions để tránh chậm query planner. Partition không giúp gì nếu query không filter trên cột partition.

## 💻 Code Example

```sql
-- RANGE partition by month (PostgreSQL)
CREATE TABLE orders (
    id BIGINT,
    customer_id INT,
    amount DECIMAL(10,2),
    order_date DATE
) PARTITION BY RANGE (order_date);

-- Create monthly partitions
CREATE TABLE orders_2024_01 PARTITION OF orders
    FOR VALUES FROM ('2024-01-01') TO ('2024-02-01');
CREATE TABLE orders_2024_02 PARTITION OF orders
    FOR VALUES FROM ('2024-02-01') TO ('2024-03-01');

-- ✅ Partition pruning: only reads orders_2024_01
SELECT * FROM orders WHERE order_date >= '2024-01-01' AND order_date < '2024-02-01';

-- ❌ NO pruning: function on partition column
SELECT * FROM orders WHERE YEAR(order_date) = 2024;

-- Fast data cleanup: drop entire partition instead of DELETE
DROP TABLE orders_2024_01;  -- Instant, no row-by-row delete
```

```sql
-- LIST partition by region
CREATE TABLE users (
    id INT,
    name VARCHAR(100),
    region VARCHAR(10)
) PARTITION BY LIST (region);

CREATE TABLE users_asia PARTITION OF users FOR VALUES IN ('VN', 'JP', 'KR');
CREATE TABLE users_eu PARTITION OF users FOR VALUES IN ('DE', 'FR', 'UK');

-- ✅ Pruning: only reads users_asia
SELECT * FROM users WHERE region = 'VN';
```

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"database partitioning range list hash diagram"`
- `"partition pruning query optimization"`
- `"partitioning vs sharding vs indexing comparison"`
- Nguồn gợi ý: PostgreSQL docs, Citus Data blog

## 🔗 Related Notes

- [[indexes-and-indexing-strategy]] — partition + index kết hợp tối ưu bảng lớn
- [[pages-in-dbms]] — partition giảm số page cần đọc qua pruning
- [[file-formats]] — partition trên disk = thư mục riêng chứa Parquet/ORC files
- [[table-formats]] — Delta Lake/Iceberg hỗ trợ partition evolution

## 🧠 Quiz

**Q1: Tại sao `WHERE YEAR(date) = 2024` không được partition pruning?**

<details>
<summary>👁️ Xem đáp án</summary>

DBMS không thể infer partition boundaries từ function expression. `YEAR(date)` biến giá trị date thành integer → DBMS mất thông tin về range → phải scan tất cả partitions.

Fix: viết `WHERE date >= '2024-01-01' AND date < '2025-01-01'` → DBMS trực tiếp so sánh range → biết chính xác partition nào cần đọc.

</details>

---

**Q2: Partition khác Sharding ở điểm nào?**

<details>
<summary>👁️ Xem đáp án</summary>

Partition: chia data **logic** trong cùng 1 database server. Mỗi partition là table con, nhưng vẫn trên cùng node. Dùng để tối ưu query performance và data lifecycle.

Sharding: chia data ra **nhiều node vật lý** khác nhau. Mỗi shard là database riêng trên server riêng. Dùng để scale out khi 1 server không đủ capacity.

Có thể kết hợp cả hai: shard theo region (mỗi region 1 server), trong mỗi shard partition theo thời gian.

</details>

---
**Tags:** #data-engineering #storage #partitioning #performance #concept #intermediate
