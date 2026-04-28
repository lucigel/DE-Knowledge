# Cassandra Consistency & Replication Deep Dive

## ❓ Vấn đề Tool này giải quyết

Hệ thống phân tán luôn phải chọn trade-off giữa latency, availability và freshness. Nếu không hiểu consistency model của Cassandra, bạn dễ:

- đọc stale data mà không biết
- cấu hình CL quá cao làm latency tăng và dễ timeout
- cấu hình CL quá thấp làm correctness không đạt yêu cầu

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

### 1. Replication factor (RF)

RF là số bản sao cho mỗi partition. Ví dụ RF=3 nghĩa là mỗi partition có 3 replicas.

### 2. Consistency level (CL)

CL chọn tại thời điểm query:

- `ONE`: nhanh, availability cao
- `QUORUM`: cân bằng
- `ALL`: mạnh hơn nhưng nhạy lỗi hơn

### 3. Quy tắc R + W > RF

Nếu `read_CL + write_CL > RF`, xác suất đọc được dữ liệu mới nhất cao hơn (vì read/write quorum overlap).

### 4. Multi-DC replication

NetworkTopologyStrategy cho phép cấu hình RF theo từng data center để đạt local-latency + fault tolerance tốt hơn.

## 💻 Cú pháp / Code Examples

```sql
CREATE KEYSPACE ecommerce
WITH replication = {
  'class': 'NetworkTopologyStrategy',
  'dc1': 3,
  'dc2': 2
};
```

```sql
CONSISTENCY ONE;
SELECT * FROM ecommerce.orders_by_customer
WHERE customer_id = 3d9f4b5c-1111-2222-3333-444455556666;
```

```sql
CONSISTENCY QUORUM;
INSERT INTO ecommerce.orders_by_customer (
  customer_id, order_date, order_id, amount, status
) VALUES (
  3d9f4b5c-1111-2222-3333-444455556666,
  toTimestamp(now()),
  now(),
  120.5,
  'pending'
);
```

## ⚠️ Gotchas & Common Mistakes

- mặc định chọn CL thấp cho tất cả use cases mà không phân loại yêu cầu business
- không test behavior khi một replica/DC fail
- dùng `ALL` cho workload latency-sensitive rồi gặp timeout liên tục
- không kết hợp monitoring với consistency assumptions

## 🔗 Related Notes

- [[cassandra-overview]] — kiến trúc Cassandra và write/read path.
- [[cassandra-data-modeling]] — consistency chỉ hiệu quả khi model hợp lý.
- [[cassandra-operations-compaction-repair]] — repair và replica convergence trong vận hành.

## 🧠 Quiz

**Q1: Ý nghĩa thực tế của quy tắc `R + W > RF` là gì?**
<details>
<summary>👁️ Xem đáp án</summary>
Nó giúp read/write quorum overlap để tăng khả năng đọc được bản mới nhất, đổi lại thường tăng latency và sensitivity với failures.
</details>

**Q2: Vì sao không nên dùng một consistency level duy nhất cho mọi query?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì mỗi workload có yêu cầu khác nhau: có query ưu tiên latency/availability, có query ưu tiên correctness/freshness cao hơn.
</details>

---
**Tags:** #data-engineering #cassandra #consistency #replication #tool #intermediate
