# Partitioning Strategy

## ❓ Vấn đề

Khi bảng rất lớn, nhiều query chỉ cần một phần nhỏ dữ liệu nhưng vẫn phải scan toàn bộ table. Ví dụ bảng `orders` có 1 tỷ rows, nhưng hầu hết dashboard chỉ hỏi dữ liệu của tháng hiện tại.

Ngoài ra, các tác vụ như xóa dữ liệu cũ, archive, hoặc reload theo từng kỳ cũng trở nên rất đắt nếu phải thao tác row-by-row.

## 💡 Giải pháp & Tư duy

Partitioning chia một bảng lớn thành nhiều phần nhỏ dựa trên một khóa có tính tự nhiên như thời gian, region hoặc category. Ý tưởng không phải là làm dữ liệu "nhỏ lại" về mặt logic, mà là giúp engine:

- chỉ đọc đúng phần liên quan của dữ liệu
- quản lý lifecycle theo khối lớn
- tổ chức dữ liệu vật lý dễ scale hơn

Tư duy quan trọng: partitioning chỉ có giá trị khi nó khớp với **pattern filter thực tế** của query.

## 🔧 Công cụ / Khái niệm ra đời

### Các loại partition phổ biến

| Loại | Ý tưởng | Ví dụ |
|---|---|---|
| RANGE | chia theo khoảng giá trị | theo ngày, tháng, năm |
| LIST | chia theo danh sách giá trị | theo country, region |
| HASH | chia theo hàm băm | theo `user_id % N` |
| COMPOSITE | kết hợp nhiều kiểu | `RANGE(date) + LIST(region)` |

### Partition Pruning

Đây là optimization quan trọng nhất. Nếu query filter trên partition key, engine có thể bỏ qua hoàn toàn các partition không liên quan.

Ví dụ:

- partition theo tháng
- query chỉ lấy tháng `2024-01`
- database chỉ mở đúng partition đó thay vì scan cả bảng

## 📌 Key Concepts

- **Partition key phải khớp workload**: nếu query thường filter theo `order_date`, partition theo thời gian thường hợp lý hơn partition theo `status`.
- **Partition không thay thế index**: pruning giảm số partition phải scan, còn index giúp tìm nhanh bên trong partition.
- **Too many partitions** là anti-pattern: quá nhiều partition làm metadata và query planning nặng hơn.
- **Function trên partition key có thể phá pruning**: `YEAR(order_date) = 2024` thường kém hơn filter theo range gốc.
- **Partition rất mạnh cho data lifecycle**: `DROP PARTITION` nhanh hơn rất nhiều so với `DELETE` hàng triệu rows.

## 💻 Code Example

```sql
-- RANGE partition by month
CREATE TABLE orders (
    id BIGINT,
    customer_id INT,
    amount DECIMAL(10,2),
    order_date DATE
) PARTITION BY RANGE (order_date);

CREATE TABLE orders_2024_01 PARTITION OF orders
    FOR VALUES FROM ('2024-01-01') TO ('2024-02-01');

CREATE TABLE orders_2024_02 PARTITION OF orders
    FOR VALUES FROM ('2024-02-01') TO ('2024-03-01');
```

```sql
-- ✅ Good for pruning
SELECT *
FROM orders
WHERE order_date >= '2024-01-01'
  AND order_date < '2024-02-01';

-- ❌ Often breaks pruning
SELECT *
FROM orders
WHERE YEAR(order_date) = 2024;
```

```sql
-- Fast retention cleanup
DROP TABLE orders_2024_01;
```

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"database partitioning range list hash diagram"`
- `"partition pruning query optimization"`
- `"partitioning vs sharding vs indexing comparison"`
- Nguồn gợi ý: PostgreSQL docs, Citus blog

## 🔗 Related Notes

- [[indexes-and-indexing-strategy]] — index và partition giải quyết hai lớp vấn đề khác nhau.
- [[pages-in-dbms]] — pruning thực chất là giảm số page phải đọc.
- [[file-formats]] — trong data lake, partition thường map thành thư mục dữ liệu.
- [[table-formats]] — Iceberg và Delta Lake có thêm metadata để quản lý partition hiệu quả hơn.

## 🧠 Quiz

**Q1: Partitioning khác indexing ở điểm nào?**
<details>
<summary>👁️ Xem đáp án</summary>
Partitioning chia dữ liệu thành các vùng lớn để giảm phạm vi scan và quản lý lifecycle. Indexing là cấu trúc phụ để tra cứu nhanh trong dữ liệu. Partitioning không thay thế index và ngược lại.
</details>

**Q2: Khi nào partitioning không giúp nhiều?**
<details>
<summary>👁️ Xem đáp án</summary>
Khi query hiếm khi filter theo partition key, hoặc khi số partition quá lớn làm planning/metadata overhead tăng mạnh.
</details>

**Q3: Vì sao `DROP PARTITION` nhanh hơn `DELETE` nhiều rows?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì engine bỏ cả khối dữ liệu vật lý hoặc metadata reference trong một bước, thay vì xóa từng row và cập nhật index/log cho từng dòng.
</details>

---
**Tags:** #data-engineering #storage #partitioning #performance #concept #intermediate
