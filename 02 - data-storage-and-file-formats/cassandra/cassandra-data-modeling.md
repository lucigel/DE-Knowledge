# Cassandra Data Modeling Deep Dive

## ❓ Vấn đề Tool này giải quyết

Nhiều team dùng Cassandra nhưng thiết kế schema theo tư duy RDBMS (normalize, join linh hoạt), dẫn đến:

- query chậm hoặc không chạy được
- partitions phình rất lớn
- cluster nóng không đều (hot partitions)

Cassandra chỉ chạy tốt khi data model bám chặt access pattern.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

### 1. Query-first modeling

Trong Cassandra, bạn thiết kế table theo query cần chạy, không phải theo chuẩn hóa dữ liệu. Một query quan trọng thường tương ứng với một table tối ưu riêng.

### 2. Partition key quyết định phân phối dữ liệu

- partition key -> token -> node trong ring
- partition key tốt giúp phân phối đều và tránh hot spots

### 3. Clustering columns quyết định sort trong partition

- dữ liệu trong mỗi partition được sắp theo clustering columns
- truy vấn range trong cùng partition sẽ rất nhanh

### 4. Denormalization là bình thường

Bạn có thể lưu cùng dữ liệu ở nhiều tables để phục vụ nhiều query patterns khác nhau.

## 💻 Cú pháp / Code Examples

```sql
CREATE TABLE ecommerce.orders_by_customer (
    customer_id UUID,
    order_date TIMESTAMP,
    order_id UUID,
    amount DECIMAL,
    status TEXT,
    PRIMARY KEY ((customer_id), order_date, order_id)
) WITH CLUSTERING ORDER BY (order_date DESC, order_id ASC);
```

```sql
-- Fast: partition lookup
SELECT *
FROM ecommerce.orders_by_customer
WHERE customer_id = 3d9f4b5c-1111-2222-3333-444455556666;
```

```sql
-- Fast: partition lookup + clustering range
SELECT *
FROM ecommerce.orders_by_customer
WHERE customer_id = 3d9f4b5c-1111-2222-3333-444455556666
  AND order_date >= '2026-01-01';
```

```sql
-- Anti-pattern: missing partition key
SELECT *
FROM ecommerce.orders_by_customer
WHERE status = 'pending';
```

## ⚠️ Gotchas & Common Mistakes

- thiết kế bảng kiểu normalized rồi kỳ vọng join như RDBMS
- partition key cardinality quá thấp gây hot partitions
- partition key cardinality quá cao làm read pattern phân mảnh không cần thiết
- để partition quá lớn gây nặng read/repair/compaction

## 🔗 Related Notes

- [[cassandra-overview]] — bức tranh kiến trúc tổng quan.
- [[cassandra-consistency-replication]] — consistency trade-offs khi read/write.
- [[cassandra-operations-compaction-repair]] — vận hành lâu dài sau khi model đã chạy.
- [[partitioning-strategy]] — tư duy partition ở mức rộng hơn.

## 🧠 Quiz

**Q1: Vì sao Cassandra gọi là query-first database?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì schema được thiết kế từ query patterns thực tế. Nếu query không bám partition key/clustering design, hiệu năng sẽ giảm mạnh hoặc không hỗ trợ tốt.
</details>

**Q2: Vai trò khác nhau giữa partition key và clustering columns là gì?**
<details>
<summary>👁️ Xem đáp án</summary>
Partition key quyết định dữ liệu nằm ở node nào; clustering columns quyết định thứ tự và range scan bên trong partition đó.
</details>

---
**Tags:** #data-engineering #cassandra #nosql #data-modeling #tool #intermediate
