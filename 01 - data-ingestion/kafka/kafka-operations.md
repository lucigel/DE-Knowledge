---
tags:
  - streaming
  - ingestion
  - operations
updated: 2026-04-19
prerequisite:
  - "[[Overview Kafka]]"
  - "[[Kafka Internals]]"
related:
  - "[[Data Change Management]]"
  - "[[Debezium - CDC Platform]]"
---

## Prerequisite
- [[Overview Kafka]] — Core concepts
- [[Kafka Internals]] — Hiểu cách Kafka hoạt động bên trong trước khi vận hành

## 1. Kafka CLI — Các lệnh cơ bản

### 1.1 Topic Management

```bash
# Tạo topic với 3 partitions, replication factor = 3
kafka-topics.sh --create \
  --bootstrap-server localhost:9092 \
  --topic orders \
  --partitions 3 \
  --replication-factor 3

# Liệt kê tất cả topics
kafka-topics.sh --list --bootstrap-server localhost:9092

# Mô tả chi tiết topic (partitions, replicas, ISR)
kafka-topics.sh --describe \
  --bootstrap-server localhost:9092 \
  --topic orders

# Tăng số partition (CHÚ Ý: không thể giảm!)
kafka-topics.sh --alter \
  --bootstrap-server localhost:9092 \
  --topic orders \
  --partitions 6
```

> **Lưu ý**: Tăng partition sẽ **phá vỡ ordering guarantee** nếu producer dùng partition key, vì message với cùng key có thể rơi vào partition khác.

### 1.2 Producer & Consumer CLI

```bash
# Gửi message vào topic (interactive)
kafka-console-producer.sh \
  --bootstrap-server localhost:9092 \
  --topic orders \
  --property "key.separator=:" \
  --property "parse.key=true"

# Đọc message từ đầu
kafka-console-consumer.sh \
  --bootstrap-server localhost:9092 \
  --topic orders \
  --from-beginning \
  --group my-consumer-group

# Đọc với format key + value
kafka-console-consumer.sh \
  --bootstrap-server localhost:9092 \
  --topic orders \
  --property "print.key=true" \
  --property "key.separator=:" \
  --from-beginning
```

### 1.3 Consumer Group Management

```bash
# Liệt kê tất cả consumer groups
kafka-consumer-groups.sh --list \
  --bootstrap-server localhost:9092

# Mô tả chi tiết group (LAG, CURRENT-OFFSET, LOG-END-OFFSET)
kafka-consumer-groups.sh --describe \
  --bootstrap-server localhost:9092 \
  --group my-consumer-group

# Reset offset về đầu (NGUY HIỂM - sẽ replay toàn bộ data)
kafka-consumer-groups.sh --reset-offsets \
  --bootstrap-server localhost:9092 \
  --group my-consumer-group \
  --topic orders \
  --to-earliest \
  --execute
```

## 2. Configuration — Cấu hình quan trọng

### 2.1 Broker Configuration

```properties
# === Networking ===
listeners=PLAINTEXT://0.0.0.0:9092
advertised.listeners=PLAINTEXT://kafka-broker-1:9092

# === Log / Storage ===
log.dirs=/var/kafka-data
num.partitions=3                    # Default partitions cho topic mới
default.replication.factor=3        # Default replication factor

# === Retention ===
log.retention.hours=168             # 7 ngày (default)
log.retention.bytes=-1              # Unlimited (default)
log.segment.bytes=1073741824        # 1GB per segment

# === Replication ===
min.insync.replicas=2               # ⚠️ QUAN TRỌNG cho production
unclean.leader.election.enable=false # Không cho phép replica out-of-sync làm leader
```

### 2.2 Producer Configuration

```properties
# === Durability ===
acks=all                            # Chờ tất cả ISR ghi xong
retries=2147483647                  # Retry vô hạn
enable.idempotence=true             # Bật exactly-once

# === Performance ===
batch.size=16384                    # 16KB batch
linger.ms=5                        # Chờ 5ms để gom batch
compression.type=lz4               # Nén message (lz4 = nhanh, snappy = cân bằng)
buffer.memory=33554432              # 32MB buffer
```

### 2.3 Consumer Configuration

```properties
# === Consumer Group ===
group.id=order-processing-group
auto.offset.reset=earliest          # Đọc từ đầu nếu không có offset

# === Commit ===
enable.auto.commit=false            # ⚠️ Manual commit cho exactly-once
isolation.level=read_committed      # Chỉ đọc message đã commit (dùng với transactions)

# === Performance ===
fetch.min.bytes=1024                # Chờ tối thiểu 1KB trước khi trả response
fetch.max.wait.ms=500               # Hoặc chờ tối đa 500ms
max.poll.records=500                # Tối đa 500 records mỗi lần poll
```

## 3. Monitoring — Theo dõi Kafka

### 3.1 Metrics quan trọng

| Metric | Ý nghĩa | Ngưỡng cảnh báo |
|---|---|---|
| **Consumer Lag** | Khoảng cách offset giữa producer và consumer | > 10,000 (tùy use case) |
| **Under-Replicated Partitions** | Partition có replica chưa đồng bộ | > 0 |
| **ISR Shrink Rate** | Tần suất replica bị loại khỏi ISR | > 0/min liên tục |
| **Request Queue Size** | Số request đang chờ xử lý | Tăng liên tục |
| **Log Flush Latency** | Thời gian ghi log ra disk | > 100ms |
| **Active Controller Count** | Số controller đang active | ≠ 1 (phải luôn = 1) |

### 3.2 Kiểm tra Consumer Lag

Consumer Lag là metric **quan trọng nhất** cần theo dõi. Lag cao → consumer không xử lý kịp → data bị delay.

```bash
# Kiểm tra lag
kafka-consumer-groups.sh --describe \
  --bootstrap-server localhost:9092 \
  --group my-consumer-group

# Output:
# TOPIC    PARTITION  CURRENT-OFFSET  LOG-END-OFFSET  LAG
# orders   0          45000           50000           5000  ← lag 5000
# orders   1          38000           40000           2000
# orders   2          42000           42000           0     ← caught up
```

**Cách xử lý Lag cao:**
1. **Thêm consumer** vào group (scale out)
2. **Tăng partition** nếu cần (nhưng cần cẩn thận với ordering)
3. **Tối ưu consumer** — giảm thời gian xử lý mỗi message
4. **Tăng `max.poll.records`** — đọc nhiều records mỗi lần poll

### 3.3 Health Check nhanh

```bash
# Kiểm tra cluster đang khỏe không
kafka-metadata.sh --snapshot /var/kafka-data/__cluster_metadata-0/00000000000000000000.log \
  --cluster-id

# Kiểm tra partition nào under-replicated
kafka-topics.sh --describe \
  --bootstrap-server localhost:9092 \
  --under-replicated-partitions
```

## 4. Performance Tuning

### 4.1 Producer Tuning

| Tham số | Mục đích | Trade-off |
|---|---|---|
| `batch.size` ↑ | Gom nhiều message vào 1 batch | Tăng throughput, tăng latency |
| `linger.ms` ↑ | Chờ lâu hơn để gom batch | Tăng throughput, tăng latency |
| `compression.type` | Nén message | Giảm network I/O, tăng CPU |
| `acks=1` vs `acks=all` | Giảm round-trip | Tăng throughput, giảm durability |

### 4.2 Consumer Tuning

| Tham số | Mục đích | Trade-off |
|---|---|---|
| `fetch.min.bytes` ↑ | Chờ đủ data mới fetch | Tăng throughput, tăng latency |
| `max.poll.records` ↑ | Xử lý nhiều records/batch | Tăng throughput, tăng memory |
| `max.partition.fetch.bytes` ↑ | Fetch nhiều data/partition | Tăng throughput, tăng memory |

### 4.3 Broker Tuning

```properties
# Tăng số thread xử lý network
num.network.threads=8

# Tăng số thread xử lý I/O
num.io.threads=16

# Tăng buffer cho socket
socket.send.buffer.bytes=102400
socket.receive.buffer.bytes=102400
```

## 5. Common Patterns

### 5.1 Dead Letter Queue (DLQ)

Khi consumer không thể xử lý message (malformed data, business error), gửi sang DLQ thay vì retry vô hạn:

```
Main Topic → Consumer → Xử lý thất bại → Dead Letter Topic
                                              ↓
                                      Alert + Manual review
```

### 5.2 Schema Registry

Đảm bảo producer và consumer dùng cùng schema, hỗ trợ schema evolution:

```
Producer → Schema Registry (register/validate schema)
                ↓
           Kafka Topic (message chỉ chứa schema ID + data)
                ↓
Consumer → Schema Registry (fetch schema by ID) → Deserialize
```

> **Liên hệ**: [[File Format]] — Schema Registry dùng Avro format, tương tự cách Avro lưu schema kèm data.

---

## 6. Câu hỏi ôn tập

1. Lệnh nào dùng để kiểm tra **consumer lag**? Lag cao thì xử lý thế nào?
2. Tại sao nên set `enable.auto.commit=false`? Nếu auto commit thì rủi ro gì?
3. `min.insync.replicas=2` nghĩa là gì? Tại sao quan trọng cho production?
4. So sánh `compression.type`: `none` vs `lz4` vs `snappy` vs `gzip`. Khi nào dùng loại nào?
5. **Dead Letter Queue** dùng để làm gì? Khi nào cần DLQ?
6. **Schema Registry** giải quyết vấn đề gì? Liên hệ với [[File Format|Avro schema evolution]].
7. `batch.size` và `linger.ms` ảnh hưởng thế nào đến throughput vs latency?

---

## 7. Related Topics

Prerequisite:
- [[Overview Kafka]] — Core concepts
- [[Kafka Internals]] — Hiểu internals trước khi tuning

Liên quan:
- [[Data Change Management]] — CDC pipeline cần cấu hình Kafka phù hợp (exactly-once, retention)
- [[Debezium - CDC Platform]] — Debezium chạy trên Kafka Connect, cần hiểu connector configuration
- [[File Format]] — Schema Registry dùng Avro, cần hiểu Avro schema evolution
