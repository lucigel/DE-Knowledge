# Redis Data Structures & Patterns Deep Dive

## ❓ Vấn đề Tool này giải quyết

Nhiều team dùng Redis như một key-value cache đơn giản, bỏ lỡ sức mạnh lớn nhất của Redis: data structures native + operations tối ưu theo use case.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

Redis cung cấp nhiều data structures chuyên dụng:

- `String`: cache value, counters, locks đơn giản
- `Hash`: object-like fields cho user/session/profile
- `List`: queue đơn giản
- `Set`: uniqueness/membership
- `Sorted Set`: leaderboard/ranking/time-ordered indexes
- `Stream`: event log nhẹ với consumer groups

Chọn đúng cấu trúc giúp giảm code complexity và cải thiện latency.

## 💻 Cú pháp / Code Examples

```python
import redis
r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)
```

```python
# Hash pattern
r.hset('user:1', mapping={'name': 'An', 'tier': 'gold'})
profile = r.hgetall('user:1')
```

```python
# Sorted set leaderboard
r.zadd('leaderboard', {'alice': 120, 'bob': 150})
top = r.zrevrange('leaderboard', 0, 9, withscores=True)
```

```python
# Stream pattern
event_id = r.xadd('orders_stream', {'order_id': 'o123', 'status': 'created'})
```

## ⚠️ Gotchas & Common Mistakes

- dùng sai data structure cho workload (ví dụ string cho model cần sorted ranking)
- key namespace lộn xộn, khó tracing và cleanup
- value/key quá lớn gây tăng network + memory pressure
- không chuẩn hóa naming/versioning cho schema trong Redis keys

## 🔗 Related Notes

- [[redis-overview]] — kiến trúc tổng quan và use cases.
- [[redis-durability-ha]] — persistence, replication, Sentinel/Cluster.
- [[redis-performance-anti-patterns]] — tối ưu và lỗi hay gặp trong production.

## 🧠 Quiz

**Q1: Vì sao Sorted Set rất hợp cho leaderboard?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì nó lưu score + member và hỗ trợ range/rank queries theo thứ tự điểm rất hiệu quả.
</details>

**Q2: Khi nào nên dùng Hash thay vì String JSON blob?**
<details>
<summary>👁️ Xem đáp án</summary>
Khi cần update/read theo field nhỏ thường xuyên, Hash giúp thao tác granular hơn và giảm chi phí serialize lại toàn bộ object.
</details>

---
**Tags:** #data-engineering #redis #data-structures #cache #tool #intermediate
