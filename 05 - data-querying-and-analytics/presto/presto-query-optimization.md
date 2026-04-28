# Presto Query Optimization

## ❓ Vấn đề Tool này giải quyết

Presto có thể rất nhanh, nhưng cũng rất dễ trở thành "cluster đốt RAM" nếu query viết kém. Một câu `SELECT *`, một `ORDER BY` không có `LIMIT`, hay một `JOIN` sai thứ tự có thể làm query chậm hẳn, tốn memory lớn, thậm chí ảnh hưởng luôn tới các user khác trong cluster.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

Tối ưu Presto chủ yếu xoay quanh việc giảm ba thứ:

- dữ liệu phải scan
- dữ liệu phải shuffle qua network
- lượng state/hash/sort phải giữ trong memory

### 1. Scan ít hơn

Tận dụng:
- partition pruning
- predicate pushdown
- column pruning

### 2. Shuffle ít hơn

JOIN và aggregation thường là nơi shuffle đắt nhất. Query tốt là query giảm bớt dữ liệu trước khi join hoặc group.

### 3. Sort và hash ít hơn

`ORDER BY`, `DISTINCT`, large `GROUP BY`, large hash join đều có thể đẩy memory usage lên rất cao.

## 💻 Cú pháp / Code Examples

```sql
EXPLAIN ANALYZE
SELECT category, SUM(amount)
FROM hive.analytics.orders
WHERE year = 2026 AND month = 4
GROUP BY category;
```

```sql
-- Better: prune partition explicitly
SELECT order_id, amount
FROM hive.analytics.orders
WHERE year = 2026 AND month = 4;
```

```sql
-- Bad: likely defeats pruning
SELECT *
FROM hive.analytics.orders
WHERE MONTH(created_at) = 4;
```

```sql
-- Safer interactive usage
SELECT customer_id, total_amount
FROM analytics.customer_revenue
ORDER BY total_amount DESC
LIMIT 100;
```

## ⚠️ Gotchas & Common Mistakes

- **`SELECT *` trên bảng lớn**: đọc thừa rất nhiều columns không cần thiết.
- **`ORDER BY` không có `LIMIT`**: dễ ép toàn bộ kết quả về một node để sort.
- **JOIN trước, filter sau**: thường làm shuffle lớn hơn cần thiết.
- **Data skew**: một vài keys quá lớn có thể dồn phần lớn workload vào một subset workers.
- **Thiếu statistics**: optimizer khó chọn join strategy tốt nếu stats quá nghèo.

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"presto explain analyze stages fragments"`
- `"predicate pushdown partition pruning presto"`
- `"distributed hash join shuffle presto"`
- Nguồn gợi ý: Presto docs, Trino docs

## 🔗 Related Notes

- [[presto-overview]] — nền tảng kiến trúc coordinator/worker trước khi học tuning.
- [[partitioning-strategy]] — partitioning tốt làm giảm scan cost mạnh.
- [[file-formats]] — columnar formats giúp column pruning và pushdown hiệu quả hơn.
- [[indexes-and-indexing-strategy]] — tư duy giảm dữ liệu phải đọc vẫn là cốt lõi, dù ở query engine phân tán.

## 🧠 Quiz

**Q1: Vì sao `SELECT *` thường đặc biệt tệ trên Parquet/ORC khi dùng Presto?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì Parquet/ORC là columnar. Nếu chỉ cần vài cột mà vẫn `SELECT *`, engine sẽ đọc thêm rất nhiều column chunks không cần thiết, làm tăng scan cost, network cost và memory usage.
</details>

**Q2: Tại sao `ORDER BY` không có `LIMIT` thường nguy hiểm?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì để sort toàn bộ kết quả cuối, engine thường phải gom lượng dữ liệu rất lớn và dễ tạo bottleneck về memory hoặc single-node merge.
</details>

**Q3: Tối ưu Presto thường xoay quanh ba chi phí chính nào?**
<details>
<summary>👁️ Xem đáp án</summary>
Scan cost, shuffle/network cost, và memory cost cho sort/hash/aggregation.
</details>

---
**Tags:** #data-engineering #presto #query-optimization #sql #tool #intermediate
