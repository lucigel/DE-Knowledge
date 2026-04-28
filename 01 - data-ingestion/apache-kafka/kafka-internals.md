# Kafka Internals

## ❓ Vấn đề

Sau khi hiểu Kafka ở mức overview (topic, partition, producer, consumer), câu hỏi tiếp theo là: **tại sao Kafka có thể xử lý hàng triệu messages/giây trên commodity hardware?** Nếu chỉ biết "Kafka nhanh" mà không hiểu cơ chế bên trong, bạn sẽ không thể debug performance issues, chọn đúng retention policy, hay configure replication cho production.

## 💡 Giải pháp & Tư duy

Kafka đạt throughput cao nhờ 3 design decisions cốt lõi:
1. **Append-only log segments** — không sửa/xóa, chỉ ghi thêm
2. **Sequential I/O** — tận dụng disk bandwidth tối đa
3. **Zero-copy transfer** — bypass user space khi gửi data qua network

## 🔧 Công cụ / Khái niệm ra đời

### Log Segments — Kafka lưu dữ liệu trên disk

Mỗi partition là một **thư mục trên disk**, chứa nhiều **log segment files:**

```
/kafka-data/
└── topic-orders-0/              ← Partition 0 of topic "orders"
    ├── 00000000000000000000.log  ← First segment (offset 0)
    ├── 00000000000000000000.index
    ├── 00000000000000000000.timeindex
    ├── 00000000000004512000.log  ← Next segment (offset 4,512,000)
    ├── 00000000000004512000.index
    └── 00000000000004512000.timeindex
```

| File | Chức năng |
|---|---|
| `.log` | Chứa message data (key, value, headers, timestamp) |
| `.index` | **Offset index** — ánh xạ offset → byte position trong `.log` |
| `.timeindex` | **Time index** — ánh xạ timestamp → offset |

Chỉ có **1 segment active** (đang ghi). Khi segment đạt giới hạn (default 1GB hoặc 7 ngày), segment bị đóng và tạo segment mới.

### Sequential I/O & Zero-Copy

**Sequential I/O:** Kafka chỉ append vào cuối log → sequential write. Consumer đọc theo thứ tự offset → sequential read. Sequential I/O trên HDD nhanh gấp **~100x** random I/O.

**Zero-Copy Transfer:**

```
Traditional:  Disk → Kernel Buffer → User Buffer → Socket Buffer → NIC
Zero-Copy:    Disk → Kernel Buffer ────────────────────────────→ NIC
                     (bypass User Space entirely → less CPU, less memory copy)
```

## 📌 Key Concepts

- **Retention Policies:** Time-based (default 7 ngày), size-based (xóa khi vượt N bytes), hoặc **log compaction** (giữ message cuối cùng cho mỗi key — tương tự SCD Type 1).
- **Log Compaction:** Giữ latest value cho mỗi key, xóa bản cũ. Rất hữu ích cho CDC — consumer mới chỉ cần đọc compacted log để có trạng thái hiện tại.
- **Replication:** Mỗi partition có 1 leader + N-1 followers. Leader xử lý tất cả read/write. Followers replicate data từ leader.
- **ISR (In-Sync Replicas):** Tập hợp replicas đang đồng bộ đầy đủ. `acks=all` → chờ tất cả ISR ghi xong. `min.insync.replicas=2` → broker từ chối ghi nếu ISR < 2.
- **Idempotent Producer:** Mỗi producer có Producer ID (PID), mỗi message có sequence number. Broker loại bỏ message trùng dựa trên `(PID, sequence_number)`.
- **Kafka Transactions:** Atomic write across multiple partitions: `begin → write A, write B → commit`. Consumer với `isolation.level=read_committed` chỉ thấy committed messages.
- **KRaft (Kafka Raft):** Thay thế Zookeeper từ Kafka 3.x. Broker tự quản lý metadata qua Raft consensus. Kafka 4.0+ loại bỏ hoàn toàn Zookeeper.

## 💻 Code Example

### Log Compaction minh họa

```
BEFORE compaction:
Offset:  0     1     2     3     4     5     6
Key:     A     B     A     C     B     A     C
Value:   v1    v1    v2    v1    v2    v3    v2

AFTER compaction:
Offset:  4     5     6
Key:     B     A     C
Value:   v2    v3    v2   ← Only latest value per key retained
```

### Producer durability configuration

```properties
# Idempotent producer — prevent duplicate writes
enable.idempotence=true

# Wait for all ISR to acknowledge — highest durability
acks=all

# Minimum ISR count to accept writes — production safety net
min.insync.replicas=2

# If ISR < 2, broker REFUSES writes → data safety over availability
```

### Exactly-Once end-to-end pattern

```python
from confluent_kafka import Producer, Consumer

# Step 1: Idempotent Producer (no duplicate writes)
producer = Producer({
    'bootstrap.servers': 'localhost:9092',
    'enable.idempotence': True,
    'transactional.id': 'my-transactional-producer'
})
producer.init_transactions()

# Step 2: Transactional write (atomic across partitions)
producer.begin_transaction()
producer.produce('topic-a', key='k1', value='v1')
producer.produce('topic-b', key='k2', value='v2')
producer.commit_transaction()  # Both visible atomically

# Step 3: Consumer reads only committed messages
consumer = Consumer({
    'bootstrap.servers': 'localhost:9092',
    'group.id': 'eos-group',
    'isolation.level': 'read_committed'  # Skip uncommitted messages
})
```

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"kafka log segment structure index file"`
- `"kafka zero-copy sendfile system call"`
- `"kafka ISR in-sync replicas leader election"`
- Nguồn gợi ý: Kafka: The Definitive Guide, Confluent blog

## 🔗 Related Notes

- [[kafka-overview]] — core concepts cần nắm trước
- [[kafka-operations]] — cấu hình và vận hành thực tế các internals
- [[pages-in-dbms]] — sequential I/O tương tự cách DBMS tối ưu disk read
- [[B-Tree & Hash Table Data Structure1]] — offset index tương tự B-Tree: ánh xạ key → physical position
- [[data-change-management]] — log compaction hỗ trợ CDC

## 🧠 Quiz

**Q1: Mỗi partition gồm những file gì trên disk? File `.index` đóng vai trò gì?**

<details>
<summary>👁️ Xem đáp án</summary>

Mỗi partition gồm nhiều segment, mỗi segment có 3 files: `.log` (message data), `.index` (offset → byte position mapping), `.timeindex` (timestamp → offset mapping). File `.index` cho phép consumer nhảy thẳng đến offset cần đọc mà không scan toàn bộ log file — tương tự B-Tree index trong database.

</details>

---

**Q2: Zero-Copy hoạt động thế nào? Tại sao giảm CPU usage?**

<details>
<summary>👁️ Xem đáp án</summary>

Thông thường: data đi qua 4 bước: Disk → Kernel Buffer → User Buffer → Socket Buffer → NIC. Zero-copy dùng `sendfile()` system call: data đi thẳng từ Kernel Buffer → NIC, bỏ qua User Space. Giảm CPU vì không cần copy data giữa kernel và user space (2 lần copy bị loại bỏ), giảm context switches.

</details>

---

**Q3: Log Compaction hữu ích cho CDC thế nào?**

<details>
<summary>👁️ Xem đáp án</summary>

CDC capture mọi thay đổi (INSERT, UPDATE, DELETE) từ source database. Với log compaction, Kafka chỉ giữ **trạng thái cuối cùng** cho mỗi key. Consumer mới (hoặc consumer restart) chỉ cần đọc compacted log để có full snapshot hiện tại mà không phải replay toàn bộ lịch sử thay đổi. Tương tự SCD Type 1 — chỉ giữ bản mới nhất.

</details>

---
**Tags:** #data-engineering #kafka #streaming #ingestion #deep-dive #intermediate
