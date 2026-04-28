# Cassandra Operations — Compaction, Tombstones, Repair

## ❓ Vấn đề Tool này giải quyết

Nhiều cluster Cassandra chạy ổn vài tháng đầu, rồi dần xuất hiện:

- read latency tăng
- tombstones cảnh báo nhiều
- node drift giữa replicas
- compaction backlog gây áp lực disk/CPU

Đây là bài toán vận hành cốt lõi của Cassandra, không chỉ là tuning query.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

### 1. SSTables immutable + compaction

Dữ liệu được flush thành nhiều SSTables immutable. Compaction background sẽ gộp SSTables, loại bản cũ và dọn tombstones khi đủ điều kiện.

### 2. Tombstones

Delete trong Cassandra tạo tombstone marker, không xóa vật lý ngay. Tombstones tồn tại cho tới khi compaction xử lý.

### 3. Repair

Repair đồng bộ replicas để giảm drift và đảm bảo các bản sao hội tụ theo thời gian.

### 4. GC grace period

`gc_grace_seconds` liên quan trực tiếp đến window an toàn cho repair/tombstone propagation.

## 💻 Cú pháp / Code Examples

```sql
-- Example table option
CREATE TABLE ecommerce.orders_by_customer (
    customer_id UUID,
    order_date TIMESTAMP,
    order_id UUID,
    amount DECIMAL,
    status TEXT,
    PRIMARY KEY ((customer_id), order_date, order_id)
) WITH gc_grace_seconds = 864000;
```

```bash
# Run repair (scope/timing depends on ops policy)
nodetool repair
```

```bash
# Check compaction status
nodetool compactionstats
```

## ⚠️ Gotchas & Common Mistakes

- delete/update pattern tạo quá nhiều tombstones
- không chạy repair định kỳ trong cluster lớn
- giảm `gc_grace_seconds` thiếu cân nhắc rồi mất an toàn xóa dữ liệu
- partition quá lớn khiến compaction/read path càng nặng
- thiếu capacity planning cho compaction I/O

## 🔗 Related Notes

- [[cassandra-overview]] — write/read path và vai trò SSTables.
- [[cassandra-data-modeling]] — modeling đúng giúp giảm pressure vận hành.
- [[cassandra-consistency-replication]] — repair gắn chặt replica correctness.

## 🧠 Quiz

**Q1: Vì sao tombstones có thể làm read chậm?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì read path vẫn phải xử lý và reconcile tombstones qua nhiều SSTables trước khi trả kết quả, đặc biệt nặng khi tombstones tích tụ nhiều.
</details>

**Q2: Repair có vai trò gì trong Cassandra?**
<details>
<summary>👁️ Xem đáp án</summary>
Repair giúp đồng bộ replica state và giảm drift giữa các bản sao, rất quan trọng để đảm bảo tính nhất quán dài hạn trong hệ phân tán.
</details>

---
**Tags:** #data-engineering #cassandra #operations #compaction #repair #tool #advanced
