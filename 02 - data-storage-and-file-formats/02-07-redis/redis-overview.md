# Redis — Overview

## ❓ Vấn đề

Database truyền thống lưu data trên disk — mỗi query phải đọc từ disk. Với ứng dụng cần response time dưới 1ms (session store, cache, leaderboard, rate limiter), disk-based database không đáp ứng được.

## 💡 Giải pháp & Tư duy

Lưu toàn bộ data trong RAM — đọc/ghi cực nhanh. Hỗ trợ nhiều data structures. Persist bằng RDB snapshots hoặc AOF. Trade-off: RAM đắt → Redis phù hợp cho hot data.

## 🔧 Công cụ / Khái niệm ra đời

**Redis** (Remote Dictionary Server) — in-memory data structure store. Dùng làm cache, message broker, session store, real-time analytics.

## 📌 Key Concepts

- **In-memory:** Toàn bộ data trong RAM. O(1) read/write → sub-millisecond latency.
- **Data structures:** Strings, Hashes, Lists, Sets, Sorted Sets, Streams, HyperLogLog.
- **Persistence:** RDB (snapshots) hoặc AOF (log mọi write). Có thể dùng cả hai.
- **Replication:** Master-Replica. Master writes, replicas reads. Async replication.
- **Redis Cluster:** 16384 hash slots distribute across nodes. Horizontal scaling.
- **TTL:** Time-To-Live — keys tự động xóa sau thời gian hết hạn. Core cho caching.
- **Pub/Sub:** Publish/Subscribe messaging pattern.
- **Lua scripting:** Atomic multi-command operations.

## 💻 Code Example

```python
import redis

r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

# Strings — cache with TTL
r.set('session:abc123', 'user_data_json', ex=3600)
data = r.get('session:abc123')

# Hashes — object storage
r.hset('user:1', mapping={'name': 'An', 'email': 'an@ex.com'})
user = r.hgetall('user:1')

# Sorted Sets — leaderboard
r.zadd('leaderboard', {'player_a': 100, 'player_b': 200})
top = r.zrevrange('leaderboard', 0, 2, withscores=True)

# Sets — intersection
r.sadd('tags:1', 'python', 'redis')
r.sadd('tags:2', 'python', 'kafka')
common = r.sinter('tags:1', 'tags:2')  # {'python'}
```

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"redis architecture master replica cluster"`
- `"redis data structures overview"`
- Nguồn: redis.io docs, Redis in Action (Manning)

## 🔗 Related Notes

- [[cassandra-overview]] — Cassandra on-disk distributed, Redis in-memory
- [[kafka-overview]] — Kafka cũng có Pub/Sub, nhưng durable và persistent
- [[B-Tree & Hash Table Data Structure1]] — Redis dùng hash tables internally

## 🧠 Quiz

**Q1: Redis lưu data ở đâu? Tại sao nhanh?**

<details>
<summary>👁️ Xem đáp án</summary>

Redis lưu toàn bộ data trong RAM. Nhanh vì không có disk I/O cho read/write operations — RAM access nhanh hơn disk hàng nghìn lần. Persistence (RDB/AOF) chỉ dùng để backup, không ảnh hưởng read/write performance.

</details>

---

**Q2: Khi nào dùng Redis, khi nào dùng disk-based database?**

<details>
<summary>👁️ Xem đáp án</summary>

Redis: hot data, small dataset, cần sub-ms latency (cache, session, rate limiter, leaderboard). Disk-based DB: cold data, large dataset, cần complex queries (JOINs, aggregations), ACID transactions. Thường dùng cả hai: Redis làm cache layer phía trước PostgreSQL/MySQL.

</details>

---
**Tags:** #data-engineering #storage #redis #nosql #in-memory #cache #tool #intermediate
