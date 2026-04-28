# Redis — Overview

## ❓ Vấn đề Tool này giải quyết

Nhiều thành phần trong hệ thống không cần query phức tạp hay lưu trữ lâu dài trên disk, mà cần một thứ khác quan trọng hơn nhiều: **độ trễ cực thấp**.

Ví dụ:

- session store cho web app
- cache kết quả query hoặc API
- leaderboard real-time
- rate limiting counter
- lightweight queue hoặc pub/sub fan-out

Nếu mỗi request đều phải đi xuống disk-based database, latency sẽ khó xuống dưới mức vài ms tới hàng chục ms. Với các use case nóng này, đó đã là quá chậm.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

### 1. In-memory data store

Redis lưu phần lớn working set trong RAM. Vì không phải chạm disk ở read path thông thường, nó cho latency rất thấp, thường ở mức sub-millisecond hoặc vài milliseconds trong điều kiện tốt.

### 2. Không chỉ là key-value đơn giản

Redis mạnh vì nó hỗ trợ nhiều **data structures** native:

- `String`
- `Hash`
- `List`
- `Set`
- `Sorted Set`
- `Stream`
- `Bitmap`
- `HyperLogLog`

Điều này giúp rất nhiều bài toán phổ biến được giải ngay ở tầng data structure mà không cần dựng một database schema nặng.

### 3. Event loop và single-threaded command execution

Redis nổi tiếng với mô hình command execution rất đơn giản: một command thường được xử lý atomically theo event loop chính. Điều này giúp tránh nhiều loại lock contention nội bộ và làm latency ổn định.

Lưu ý: Redis hiện đại vẫn dùng thêm background threads cho một số việc như I/O hoặc housekeeping, nhưng tư duy sử dụng vẫn là command-level atomic operations trên key space.

### 4. Persistence

Dù là in-memory, Redis vẫn có các cơ chế durability ở mức nhất định:

- **RDB snapshot**: chụp trạng thái dữ liệu theo thời điểm
- **AOF (Append Only File)**: log lại write operations để replay khi restart

Trade-off:

- RDB nhẹ hơn cho runtime nhưng có nguy cơ mất dữ liệu giữa hai snapshot
- AOF durable hơn nhưng tốn I/O hơn
- nhiều hệ thống kết hợp cả hai

### 5. Replication và high availability

Redis hỗ trợ:

- **primary-replica replication**
- **Redis Sentinel** để giám sát và failover
- **Redis Cluster** để scale ngang theo hash slots

Trong Redis Cluster, key space được chia thành `16384` hash slots. Mỗi node chịu trách nhiệm một tập slots, giúp scale tốt hơn khi dataset hoặc traffic tăng.

### 6. TTL và data lifecycle

Một điểm cực mạnh của Redis là mỗi key có thể có **TTL**. Điều này làm Redis đặc biệt phù hợp cho:

- cache với thời hạn rõ ràng
- sessions tự hết hạn
- rate limiting theo cửa sổ thời gian
- temporary coordination state

### 7. Khi nào Redis không phù hợp

Redis không phải lựa chọn mặc định cho mọi bài toán:

- RAM đắt hơn disk rất nhiều
- không mạnh cho query analytics hoặc joins
- dataset quá lớn có thể vượt khả năng memory budget
- nếu durability là yêu cầu tuyệt đối, Redis không nên là source of truth duy nhất cho nhiều loại dữ liệu nghiệp vụ

## 💻 Cú pháp / Code Examples

```python
import redis

r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)
```

```python
# Cache with TTL
r.set('session:abc123', 'user_data_json', ex=3600)
user_session = r.get('session:abc123')
```

```python
# Hash for object-like storage
r.hset('user:1', mapping={
    'name': 'An',
    'email': 'an@example.com'
})
profile = r.hgetall('user:1')
```

```python
# Sorted set for leaderboard
r.zadd('leaderboard', {'player_a': 100, 'player_b': 200})
top_players = r.zrevrange('leaderboard', 0, 9, withscores=True)
```

```python
# Simple rate limit counter
key = 'rate_limit:user:42'
count = r.incr(key)
if count == 1:
    r.expire(key, 60)
```

## ⚠️ Gotchas & Common Mistakes

- **Dùng Redis như database chính cho mọi thứ**: rất dễ đắt đỏ về memory và thiếu durability cần thiết.
- **Key design kém**: namespace lộn xộn làm khó debugging và data cleanup.
- **Không đặt TTL cho cache**: cache dễ thành stale data store khó kiểm soát.
- **Lưu object quá lớn**: một key khổng lồ có thể làm tăng latency và pressure lên network/memory.
- **Lạm dụng Redis cho queue phức tạp**: với yêu cầu durability và replay mạnh, Kafka thường phù hợp hơn.
- **Hot key problem**: một key bị truy cập quá nhiều có thể trở thành bottleneck dù Redis rất nhanh.

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"redis architecture sentinel cluster replication"`
- `"redis data structures overview"`
- `"redis persistence rdb aof diagram"`
- Nguồn gợi ý: redis.io docs, Redis in Action

## 🔗 Related Notes

- [[cassandra-overview]] — Cassandra tối ưu write-heavy distributed storage, Redis tối ưu low-latency in-memory access.
- [[kafka-overview]] — Redis Pub/Sub tiện và nhẹ, nhưng Kafka mạnh hơn khi cần durability, replay và stream processing.
- [[b-tree-hash-table-data-structure]] — Redis tận dụng mạnh các cấu trúc dữ liệu trong RAM để đạt tốc độ cao.
- [[partitioning-strategy]] — Redis Cluster cũng chia key space để scale ngang, dù khác với partitioning trong DBMS truyền thống.

## 🧠 Quiz

**Q1: Vì sao Redis nhanh?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì phần lớn dữ liệu làm việc nằm trong RAM, command execution đơn giản, và không phải chạm disk trong read path thông thường. Nó tối ưu cho latency thấp hơn là query flexibility.
</details>

**Q2: RDB và AOF khác nhau thế nào?**
<details>
<summary>👁️ Xem đáp án</summary>
RDB lưu snapshot theo thời điểm, nhẹ hơn khi chạy nhưng có thể mất dữ liệu giữa hai lần snapshot. AOF ghi lại write operations để replay, durable hơn nhưng tốn I/O và dung lượng hơn.
</details>

**Q3: Khi nào Redis không nên là source of truth chính?**
<details>
<summary>👁️ Xem đáp án</summary>
Khi dữ liệu cần durability mạnh, query phức tạp, hoặc dataset quá lớn so với memory budget. Redis rất mạnh cho hot data, nhưng không luôn là nơi lưu dữ liệu nghiệp vụ dài hạn tốt nhất.
</details>

**Q4: TTL quan trọng thế nào trong Redis?**
<details>
<summary>👁️ Xem đáp án</summary>
TTL giúp Redis phù hợp với cache, session và temporary state. Nó cho phép key tự hết hạn, giảm stale data và giảm nhu cầu dọn dữ liệu thủ công.
</details>

---
**Tags:** #data-engineering #storage #redis #cache #in-memory #tool #intermediate
