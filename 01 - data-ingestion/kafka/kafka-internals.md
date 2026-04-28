## Prerequisite
- [[kafka-overview]] — Cần nắm vững core concepts trước khi đi sâu vào internals

## 1. Log Segments — Kafka lưu dữ liệu như thế nào?

### 1.1 Cấu trúc lưu trữ trên disk

Mỗi partition là một **thư mục trên disk**, bên trong chứa nhiu **log segment files**.

```
/kafka-data/
└── topic-orders-0/               Partition 0 của topic "orders"
    ├── 00000000000000000000.log   Segment đầu tiên (offset 0)
    ├── 00000000000000000000.index
    ├── 00000000000000000000.timeindex
    ├── 00000000000004512000.log   Segment tiếp (offset 4512000)
    ├── 00000000000004512000.index
    └── 00000000000004512000.timeindex
```

Mỗi segment gồm 3 file:

| File | Chức năng |
|---|---|
| `.log` | Chứa message data (key, value, headers, timestamp) |
| `.index` | **Offset index** — ánh xạ offset → vị trí byte trong `.log` |
| `.timeindex` | **Time index** — ánh xạ timestamp → offset |

> **Liên hệ**: File `.index` tương tự concept index trong [[b-tree-hash-table-data-structure]] — giúp tìm kiếm nhanh mà không cần scan toàn bộ log file.

### 1.2 Active Segment vs Inactive Segment

Chỉ có **một segment đang active** (đang ghi). Khi đạt giới hạn, segment bị đóng và segment mới được tạo.

```properties
# Kích thước tối đa mỗi segment (default: 1GB)
log.segment.bytes=1073741824

# Thi gian tối đa trước khi roll segment mới
log.roll.ms=604800000
```

### 1.3 Tại sao Kafka nhanh? — Sequential I/O và Zero-Copy

**Sequential I/O:**
- Kafka chỉ **append** message vào cuối log → sequential write
- Consumer đc theo thứ tự offset → sequential read
- Sequential I/O trên HDD nhanh gấp **~100 lần** random I/O

> **Liên hệ**: [[pages-in-dbms]] — DBMS cũng tối ưu sequential read bằng cách sắp xếp data pages liên tiếp. Kafka áp dụng cùng nguyên lý ở mức đơn giản hơn (append-only log).

**Zero-Copy Transfer:**
```
Thông thưng:  Disk → Kernel Buffer → User Buffer → Socket Buffer → NIC
Zero-Copy:     Disk → Kernel Buffer ─────────────────────────────→ NIC
                      (b qua User Space hoàn toàn)
```

## 2. Retention — Kafka giữ dữ liệu bao lâu?

### 2.1 Retention Policies

| Policy | Config | Mô tả | Default |
|---|---|---|---|
| **Time-based** | `log.retention.hours` | Xóa segment cũ hơn N gi | 168h (7 ngày) |
| **Size-based** | `log.retention.bytes` | Xóa khi vượt quá N bytes | -1 (unlimited) |
| **Compact** | `log.cleanup.policy=compact` | Giữ message cuối cùng cho mỗi key | — |

### 2.2 Log Compaction

Giữ lại **message cuối cùng** cho mỗi key, xóa các message cũ hơn có cùng key:

```
TRƯỚC compaction:
Offset:  0     1     2     3     4     5     6
Key:     A     B     A     C     B     A     C
Value:   v1    v1    v2    v1    v2    v3    v2

SAU compaction:
Offset:  4     5     6
Key:     B     A     C
Value:   v2    v3    v2    chỉ giữ bản ghi mới nhất cho mỗi key
```

> **Liên hệ**: [[data-change-management]] — Log compaction tương tự SCD Type 1 (chỉ giữ trạng thái mới nhất). Rất hữu ích cho CDC.

## 3. Replication — ảm bảo dữ liệu không mất

### 3.1 Leader và Follower

Mỗi partition có **1 leader** và **N-1 follower** (N = replication factor).

```
Partition 0 (replication-factor = 3):

Broker 1: [Leader]    ◄── Producer ghi vào đây
Broker 2: [Follower]  ◄── Replicate từ Leader
Broker 3: [Follower]  ◄── Replicate từ Leader
```

### 3.2 ISR — In-Sync Replicas

**ISR** là tập hợp các replica đang **đồng bộ đầy đủ** với leader. Follower bị loại khi ISR nếu tụt lại quá xa.

**Tại sao ISR quan trng?**
- `acks=all`: Producer chỉ nhận ACK khi **tất cả ISR** đã ghi xong
- `min.insync.replicas=2`: Broker **từ chối ghi** nếu ISR < 2

### 3.3 Acks — Producer Durability

| `acks` | Hành vi | Durability | Throughput |
|---|---|---|---|
| `0` | Không ch ACK | Thấp nhất | Cao nhất |
| `1` | Ch leader ghi xong | Trung bình | Trung bình |
| `all` | Ch tất cả ISR ghi xong | Cao nhất | Thấp nhất |

## 4. Exactly-Once Semantics (EOS)

### 4.1 Idempotent Producer

Mỗi producer được gán **Producer ID (PID)** và mỗi message mang **sequence number**. Broker loại b message trùng dựa trên `(PID, sequence_number)`.

```properties
enable.idempotence=true
```

### 4.2 Kafka Transactions

Producer ghi vào **nhiu partition** một cách **atomic**:

```
begin_transaction()
    write(topic_A, partition_0, message_1)
    write(topic_B, partition_1, message_2)
commit_transaction()   tất cả message visible cùng lúc
```

### 4.3 End-to-End Exactly-Once

Kết hợp 3 thành phần:
1. **Idempotent Producer** (không ghi trùng)
2. **Transactions** (atomic write across partitions)
3. **Consumer `isolation.level=read_committed`** (chỉ đc message đã commit)

## 5. Controller và Leader Election

### 5.1 KRaft vs Zookeeper

| Aspect | Zookeeper | KRaft |
|---|---|---|
| Metadata storage | Zookeeper znodes | Internal topic `__cluster_metadata` |
| Leader election | Ephemeral nodes | Raft consensus protocol |
| Deployment | Cần cluster ZK riêng | Chạy trên Kafka broker |
| Failover time | Chậm (ZK session timeout) | Nhanh (Raft election) |

---

## 6. Câu hi ôn tập

1. Mỗi partition gồm những file gì trên disk? File `.index` đóng vai trò gì?
2. Giải thích tại sao **Sequential I/O** giúp Kafka nhanh. Liên hệ với [[pages-in-dbms]].
3. **Zero-Copy** hoạt động thế nào? Tại sao giảm CPU usage?
4. So sánh **time-based retention** vs **log compaction**. Khi nào dùng loại nào?
5. **ISR** là gì? Tại sao cần `min.insync.replicas=2` trong production?
6. So sánh `acks=0`, `acks=1`, `acks=all`.
7. Giải thích cách Kafka đạt **Exactly-Once** end-to-end.
8. **Log Compaction** hữu ích cho CDC thế nào? (Xem: [[data-change-management]])

---

## 7. Related Topics

Prerequisite:
- [[kafka-overview]] — Core concepts cần nắm trước

Liên quan:
- [[pages-in-dbms]] — Sequential I/O tương tự cách DBMS tối ưu disk read
- [[b-tree-hash-table-data-structure]] — Offset index tương tự B-Tree: ánh xạ key → vị trí physical
- [[file-formats]] — Log segment format tương tự cách Avro/Parquet tổ chức data + metadata
- [[data-change-management]] — Log compaction hỗ trợ CDC, exactly-once đảm bảo data integrity
- [[Kafka Operations]] — Cấu hình và vận hành thực tế các internals đã hc

