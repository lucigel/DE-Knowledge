# Kafka Operations

## ❓ Vấn đề Tool này giải quyết

Hiểu Kafka internals là một chuyện, **vận hành Kafka trong production** là chuyện khác. Cần biết: cách tạo/quản lý topics, cấu hình producer/consumer cho production-grade durability, monitor consumer lag, và tuning performance khi throughput không đủ.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

Kafka operations xoay quanh 3 trụ cột:
1. **CLI tools:** quản lý topics, consumer groups, offsets
2. **Configuration:** broker, producer, consumer configs quyết định behavior
3. **Monitoring:** theo dõi consumer lag, under-replicated partitions, request queue

## 💻 Cú pháp / Code Examples

### Topic Management

```bash
# Create topic with 3 partitions and replication factor 3
kafka-topics.sh --create \
  --bootstrap-server localhost:9092 \
  --topic orders \
  --partitions 3 \
  --replication-factor 3

# List all topics
kafka-topics.sh --list --bootstrap-server localhost:9092

# Describe topic details (partitions, replicas, ISR)
kafka-topics.sh --describe \
  --bootstrap-server localhost:9092 \
  --topic orders

# Increase partitions (WARNING: cannot decrease!)
kafka-topics.sh --alter \
  --bootstrap-server localhost:9092 \
  --topic orders \
  --partitions 6
```

### Producer & Consumer CLI

```bash
# Send messages with key:value format
kafka-console-producer.sh \
  --bootstrap-server localhost:9092 \
  --topic orders \
  --property "key.separator=:" \
  --property "parse.key=true"

# Read messages from beginning
kafka-console-consumer.sh \
  --bootstrap-server localhost:9092 \
  --topic orders \
  --from-beginning \
  --group my-consumer-group

# Read with key and value printed
kafka-console-consumer.sh \
  --bootstrap-server localhost:9092 \
  --topic orders \
  --property "print.key=true" \
  --property "key.separator=:" \
  --from-beginning
```

### Consumer Group Management

```bash
# List all consumer groups
kafka-consumer-groups.sh --list \
  --bootstrap-server localhost:9092

# Describe group (shows LAG — most important metric!)
kafka-consumer-groups.sh --describe \
  --bootstrap-server localhost:9092 \
  --group my-consumer-group

# Output:
# TOPIC    PARTITION  CURRENT-OFFSET  LOG-END-OFFSET  LAG
# orders   0          45000           50000           5000  ← lagging!
# orders   1          38000           40000           2000
# orders   2          42000           42000           0     ← caught up

# Reset offset to earliest (DANGER — replays all data!)
kafka-consumer-groups.sh --reset-offsets \
  --bootstrap-server localhost:9092 \
  --group my-consumer-group \
  --topic orders \
  --to-earliest \
  --execute
```

### Production Configuration

```properties
# === Broker — production essentials ===
min.insync.replicas=2               # Refuse writes if ISR < 2
unclean.leader.election.enable=false # Never elect out-of-sync replica as leader
default.replication.factor=3

# === Producer — durability ===
acks=all
enable.idempotence=true
compression.type=lz4                # Fast compression
batch.size=16384                    # 16KB batch
linger.ms=5                        # Wait 5ms to fill batch

# === Consumer — exactly-once ===
enable.auto.commit=false            # Manual commit
isolation.level=read_committed      # Only read committed messages
auto.offset.reset=earliest
```

### Performance Tuning Cheat Sheet

```properties
# Producer: increase throughput
batch.size=65536              # Larger batch → fewer requests
linger.ms=20                  # Wait longer to fill batch
compression.type=lz4          # Compress → less network I/O

# Consumer: increase throughput
fetch.min.bytes=1024          # Wait for 1KB before responding
max.poll.records=1000         # Process more records per poll

# Broker: increase thread capacity
num.network.threads=8
num.io.threads=16
```

## ⚠️ Gotchas & Common Mistakes

- **Tăng partition phá vỡ ordering:** Messages với cùng key có thể rơi vào partition khác sau khi tăng partitions. Nếu ordering quan trọng → plan số partition từ đầu.
- **`enable.auto.commit=true` trong production:** Consumer commit offset trước khi xử lý xong → nếu crash → mất message (at-most-once). Luôn dùng manual commit cho exactly-once.
- **Consumer lag cao mà không biết:** Phải monitor lag liên tục. Lag > 10,000 → cần scale consumer hoặc optimize processing logic.
- **`unclean.leader.election.enable=true`:** Cho phép replica chưa đồng bộ làm leader → có thể mất data. Trong production PHẢI set `false`.
- **Không set `min.insync.replicas`:** Default = 1 → chỉ cần leader ghi xong. Nếu leader chết trước khi followers replicate → mất data. Set ≥ 2.

### Common Operational Patterns

**Dead Letter Queue (DLQ):**
```
Main Topic → Consumer → Processing failed → Dead Letter Topic
                                                  ↓
                                          Alert + Manual review
```

**Schema Registry:**
```
Producer → Schema Registry (register/validate Avro schema)
                ↓
           Kafka Topic (message = schema ID + data bytes)
                ↓
Consumer → Schema Registry (fetch schema by ID) → Deserialize
```

## 🔗 Related Notes

- [[kafka-overview]] — core concepts
- [[kafka-internals]] — hiểu internals trước khi tuning
- [[debezium-cdc-platform]] — Debezium chạy trên Kafka Connect, cần hiểu connector configuration
- [[prometheus-overview]] — Kafka metrics exposed via JMX, scrape bằng Prometheus

## 🧠 Quiz

**Q1: Lệnh nào kiểm tra consumer lag? Lag cao thì xử lý thế nào?**

<details>
<summary>👁️ Xem đáp án</summary>

`kafka-consumer-groups.sh --describe --group <group-id>` hiển thị CURRENT-OFFSET, LOG-END-OFFSET, và LAG.

Xử lý lag cao:
1. Thêm consumer vào group (scale out) — nhớ số consumer ≤ số partition
2. Tăng partition nếu cần (cẩn thận ordering)
3. Optimize consumer processing logic (giảm thời gian xử lý mỗi message)
4. Tăng `max.poll.records` để batch nhiều records hơn

</details>

---

**Q2: Tại sao nên set `enable.auto.commit=false` trong production?**

<details>
<summary>👁️ Xem đáp án</summary>

Auto commit: consumer commit offset **tự động theo interval** (default 5s), bất kể message đã xử lý xong hay chưa. Nếu consumer crash giữa chừng → offset đã commit nhưng message chưa xử lý → mất data (at-most-once).

Manual commit: consumer chỉ commit sau khi xử lý thành công → nếu crash → message được re-read → at-least-once (kết hợp idempotent sink → exactly-once).

</details>

---

**Q3: `batch.size` và `linger.ms` ảnh hưởng thế nào đến throughput vs latency?**

<details>
<summary>👁️ Xem đáp án</summary>

`batch.size` lớn hơn → gom nhiều messages vào 1 request → ít network round-trips → throughput tăng. Nhưng phải chờ đầy batch → latency tăng.

`linger.ms` lớn hơn → producer chờ lâu hơn để gom batch → throughput tăng. Nhưng message bị delay → latency tăng.

Trade-off: latency-sensitive systems (real-time trading) → batch nhỏ, linger thấp. Throughput-heavy systems (log aggregation) → batch lớn, linger cao.

</details>

---
**Tags:** #data-engineering #kafka #streaming #ingestion #operations #tool #intermediate
