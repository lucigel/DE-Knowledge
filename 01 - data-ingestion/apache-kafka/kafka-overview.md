# Apache Kafka — Overview

## ❓ Vấn đề

Trong kiến trúc microservices, hàng chục service cần giao tiếp với nhau. Service A ghi log, Service B cần đọc log đó, Service C cần tracking user behavior, Service D cần sync database changes... Nếu mỗi service kết nối trực tiếp (point-to-point) → tạo ra mạng lưới N×N connections, cực kỳ khó quản lý. Thêm vào đó, nếu Service B bị downtime 5 phút → mất toàn bộ data gửi trong 5 phút đó.

Cần một "trạm trung chuyển" (message bus) có thể:
- Nhận data từ nhiều nguồn cùng lúc
- Lưu trữ bền vững (durable) — không mất data khi consumer offline
- Cho phép nhiều consumer đọc cùng data độc lập
- Scale lên hàng triệu messages/giây

## 💡 Giải pháp & Tư duy

Thay vì point-to-point, dùng mô hình **publish/subscribe** với một message broker ở giữa. Producer gửi message vào broker, consumer tự đến lấy khi sẵn sàng. Key insight: thiết kế broker như **append-only log** (giống transaction log trong database) — chỉ ghi thêm, không sửa/xóa → sequential I/O cực nhanh trên disk.

**Trade-off so với message queue truyền thống (RabbitMQ):**

| Yếu tố | Kafka | RabbitMQ |
|---|---|---|
| Throughput | Hàng triệu msg/s | Hàng chục nghìn msg/s |
| Message retention | Giữ lại trên disk (replay) | Xóa sau khi consume |
| Consumer model | Pull (long polling) | Push |
| Use case | Event streaming, data pipeline | Task queue, request/reply |

## 🔧 Công cụ / Khái niệm ra đời

**Apache Kafka** — nền tảng xử lý luồng dữ liệu phân tán (distributed streaming platform). Được LinkedIn tạo ra năm 2011, open-sourced qua Apache Foundation.

**Đặc điểm cốt lõi:**
- **Distributed:** chạy trên nhiều broker tạo thành cluster
- **Fault-tolerant:** data replicate trên nhiều broker
- **High-throughput:** hàng triệu messages/giây nhờ sequential I/O và zero-copy
- **Durable:** messages lưu trên disk, có thể replay bất cứ lúc nào

## 📌 Key Concepts

- **Topic:** nhóm dữ liệu theo chủ đề (ví dụ: `orders`, `user-events`). Mỗi topic hoạt động như append-only log — message là **immutable**, chỉ append vào cuối.
- **Partition:** topic được chia thành nhiều partition để xử lý song song. Mỗi partition có riêng **offset** (vị trí đọc). Message trong cùng partition đảm bảo ordering.
- **Broker:** server Kafka nhận data từ producer, lưu trữ, phục vụ cho consumer qua TCP port 9092.
- **Producer:** gửi message vào topic. Chọn partition dựa trên partition key (cùng key → cùng partition → đảm bảo ordering).
- **Consumer & Consumer Group:** consumer đọc message bằng long polling. Consumer group cho phép scale: mỗi partition chỉ được 1 consumer trong group xử lý. Số consumer ≤ số partition.
- **Replication:** mỗi partition có 1 leader + N-1 followers. Leader xử lý read/write, followers replicate data. Nếu leader chết → follower trong ISR lên thay.
- **Delivery Semantics:** at-most-once (có thể mất), at-least-once (có thể trùng), exactly-once (Kafka Transactions = idempotent producer + transactional consumer).

## 💻 Code Example

### Producer — gửi message

```python
from confluent_kafka import Producer

# Create producer instance
producer = Producer({
    'bootstrap.servers': 'localhost:9092',
    'acks': 'all',                    # Wait for all ISR replicas
    'enable.idempotence': True,       # Exactly-once on producer side
    'compression.type': 'lz4'         # Compress for better throughput
})

def delivery_report(err, msg):
    """Callback after message delivery"""
    if err:
        print(f'Delivery failed: {err}')
    else:
        print(f'Delivered to {msg.topic()} [{msg.partition()}] @ offset {msg.offset()}')

# Send messages with key (same key → same partition → ordering guaranteed)
for i in range(100):
    producer.produce(
        topic='orders',
        key=f'user-{i % 10}',        # Partition key
        value=f'{{"order_id": {i}, "amount": {i * 10}}}',
        callback=delivery_report
    )

producer.flush()  # Wait for all messages to be delivered
```

### Consumer — đọc message

```python
from confluent_kafka import Consumer

consumer = Consumer({
    'bootstrap.servers': 'localhost:9092',
    'group.id': 'order-processing-group',
    'auto.offset.reset': 'earliest',    # Read from beginning if no offset
    'enable.auto.commit': False,        # Manual commit for exactly-once
    'isolation.level': 'read_committed' # Only read committed messages
})

consumer.subscribe(['orders'])

try:
    while True:
        msg = consumer.poll(timeout=1.0)  # Long polling — wait up to 1s
        if msg is None:
            continue
        if msg.error():
            print(f'Error: {msg.error()}')
            continue
        
        # Process message
        print(f'Key: {msg.key()}, Value: {msg.value()}, Offset: {msg.offset()}')
        
        # Manual commit after successful processing
        consumer.commit(asynchronous=False)
finally:
    consumer.close()
```

### Serialization — Avro với Schema Registry

```python
from confluent_kafka.avro import AvroProducer

# Avro schema definition
value_schema_str = """
{
    "type": "record",
    "name": "Order",
    "fields": [
        {"name": "order_id", "type": "int"},
        {"name": "customer_id", "type": "int"},
        {"name": "amount", "type": "double"},
        {"name": "status", "type": "string", "default": "pending"}
    ]
}
"""

# Producer with schema registry — enforces schema compatibility
avro_producer = AvroProducer({
    'bootstrap.servers': 'localhost:9092',
    'schema.registry.url': 'http://localhost:8081'
}, default_value_schema=value_schema_str)

avro_producer.produce(topic='orders-avro', value={
    'order_id': 1,
    'customer_id': 100,
    'amount': 99.99
})
```

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"kafka architecture producer consumer broker partition diagram"`
- `"kafka consumer group rebalancing"`
- `"kafka replication leader follower ISR"`
- Nguồn gợi ý: Confluent docs, Kafka: The Definitive Guide (O'Reilly)

## 🔗 Related Notes

- [[kafka-internals]] — cách Kafka lưu trữ trên disk, sequential I/O, zero-copy
- [[kafka-operations]] — CLI commands, configuration, monitoring, tuning
- [[data-change-management]] — CDC events thường đi qua Kafka topic
- [[debezium-cdc-platform]] — Debezium dựa trên Kafka Connect framework
- [[file-formats]] — Avro format được dùng phổ biến cho Kafka serialization

## 🧠 Quiz

**Q1: Tại sao Kafka nhanh hơn message queue truyền thống khi xử lý hàng triệu messages/giây?**

<details>
<summary>👁️ Xem đáp án</summary>

3 yếu tố chính:
1. **Sequential I/O:** Kafka chỉ append vào cuối log file → sequential write trên disk nhanh gấp ~100x random write.
2. **Zero-copy:** Transfer data trực tiếp từ disk → network card, bỏ qua user space → giảm CPU và memory copy.
3. **Batching:** Producer gom nhiều messages vào 1 batch trước khi gửi → giảm network round-trips.

</details>

---

**Q2: Tại sao số consumer trong 1 group không nên vượt quá số partition?**

<details>
<summary>👁️ Xem đáp án</summary>

Mỗi partition chỉ được gán cho đúng 1 consumer trong cùng group. Nếu có 3 partitions và 5 consumers → 2 consumers sẽ idle, không nhận được data nào. Lãng phí tài nguyên. Muốn scale consumer → phải tăng partition trước.

</details>

---

**Q3: Long Polling khác gì Push và Short Polling? Tại sao Kafka chọn Long Polling?**

<details>
<summary>👁️ Xem đáp án</summary>

- **Push:** Broker chủ động đẩy → consumer dễ bị overwhelm nếu không xử lý kịp.
- **Short Polling:** Consumer hỏi liên tục → tốn bandwidth, không real-time (có delay giữa các lần poll).
- **Long Polling:** Consumer gửi request, broker giữ request cho đến khi có data hoặc timeout → gần real-time + ít request thừa.

Kafka chọn long polling vì consumer tự kiểm soát tốc độ đọc (back-pressure tự nhiên), không bị overwhelm.

</details>

---
**Tags:** #data-engineering #kafka #streaming #ingestion #tool #intermediate
