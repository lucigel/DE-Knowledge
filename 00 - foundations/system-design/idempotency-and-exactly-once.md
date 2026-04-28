# Idempotency & Exactly-once in Pipelines

## ❓ Vấn đề

Pipelines thực tế luôn có retry, restart và replay. Nếu không thiết kế idempotency, dữ liệu dễ:

- duplicate records
- ghi đè sai trạng thái
- lệch metrics giữa các layer

## 💡 Giải pháp & Tư duy

Đừng cố "không retry". Hãy chấp nhận retries là bình thường, và thiết kế pipeline sao cho chạy lại vẫn đúng.

Exactly-once thường là mục tiêu ở mức system boundary cụ thể, không phải thuộc tính "miễn phí" trên toàn stack.

## 🔧 Công cụ / Khái niệm ra đời

- **Idempotent writes**: upsert theo business key
- **Deduplication keys**: event_id/request_id
- **Checkpointing/transactions**: engine-level guarantees (theo từng hệ)

## 📌 Key Concepts

- **At-least-once + idempotency** thường thực tế hơn exactly-once tuyệt đối
- **Business key rõ ràng** là điều kiện cần cho dedupe
- **Sink semantics quyết định correctness**: append-only vs merge/upsert
- **Replay-safe design** quan trọng cho incident recovery

## 💻 Code Example

```sql
MERGE INTO mart.orders t
USING staging_orders s
ON t.order_id = s.order_id
WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;
```

```python
# Pseudocode dedupe by event_id
if not seen(event_id):
    process(event)
    mark_seen(event_id)
```

## 🔗 Related Notes

- [[data-change-management]] — event/change semantics trong CDC pipelines.
- [[kafka-internals]] — offset/replay fundamentals.
- [[table-formats]] — merge/upsert trên modern table formats.

## 🧠 Quiz

**Q1: Vì sao idempotency quan trọng hơn việc cố "tránh retry"?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì retry là thực tế không tránh khỏi trong distributed systems. Idempotency đảm bảo retry/replay không làm dữ liệu sai.
</details>

---
**Tags:** #data-engineering #system-design #idempotency #exactly-once #concept #intermediate
