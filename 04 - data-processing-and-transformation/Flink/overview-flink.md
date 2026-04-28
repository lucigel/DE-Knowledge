---
tags:
  - flink
  - streaming
  - data-processing
updated: 2026-04-19
prerequisite:
  - "[[Overview Kafka]]"
related:
  - "[[Flink Concepts]]"
  - "[[Data Change Management]]"
  - "[[Table Format]]"
---

## Prerequisite
- [[Overview Kafka]] — Flink thường consume data từ Kafka topics. Cần hiểu Kafka trước.

---

## 1. Tại sao Flink ra đời?

Trước Flink, Spark là dominant framework cho data processing. Spark được thiết kế là **batch-first**: xử lý data theo lô (micro-batch). Spark Streaming thực ra là Spark Structured Streaming — chia stream thành các micro-batch nhỏ (vài giây), xử lý từng batch. Điều này tạo ra **độ trễ cố hữu** bằng batch interval và làm phức tạp xử lý event time.

Flink được thiết kế là **stream-first**: mọi thứ đều là stream. Batch chỉ là stream có điểm đầu và điểm cuối. Không có micro-batch — mỗi event được xử lý ngay khi đến.

**Khi nào chọn Flink thay vì Spark Streaming?**
- Yêu cầu độ trễ thấp (milliseconds, không phải seconds)
- Cần xử lý event time chính xác (late data, out-of-order events)
- Stateful processing phức tạp (join nhiều stream, session windows)
- Exactly-once guarantees quan trọng

---

## 2. Kiến trúc Flink

![[Pasted image 20260422134421.png]]

```
Client
  ↓ submits job (JAR/Python/SQL)
JobManager (Master)
  - JobGraph: DAG của các tasks
  - Scheduler: phân task cho TaskManagers
  - Checkpoint Coordinator: quản lý fault tolerance
  ↓
TaskManager 1    TaskManager 2    TaskManager N
[Slot][Slot]     [Slot][Slot]     [Slot][Slot]
```

**JobManager** là master node, duy nhất (hoặc HA với standby). Nó:
- Nhận job từ client, biên dịch thành **JobGraph** (DAG các operators)
- Lên lịch task trên TaskManagers
- Coordinate checkpoints để đảm bảo fault tolerance

**TaskManager** là worker node. Mỗi TaskManager có một số **slots** — mỗi slot là một thread xử lý một phần của pipeline.

**Slot và Parallelism:**
- Mỗi operator trong pipeline có thể chạy song song nhiều instances
- `parallelism = 4` trên một operator → 4 slots được dùng cho operator đó
- Các operators trong cùng **task chain** có thể dùng chung 1 slot (operator fusion để giảm network overhead)

---

## 3. DataStream API — Cách code một Flink job

Một Flink job là một **pipeline** với ba phần:

```java
// Source → Transformation → Sink
StreamExecutionEnvironment env = StreamExecutionEnvironment.getExecutionEnvironment();

// 1. SOURCE: đọc từ Kafka
DataStream<String> rawStream = env
    .fromSource(KafkaSource.<String>builder()
        .setBootstrapServers("kafka:9092")
        .setTopics("orders")
        .setStartingOffsets(OffsetsInitializer.earliest())
        .build(),
        WatermarkStrategy.noWatermarks(),
        "Kafka Source");

// 2. TRANSFORMATION: parse và filter
DataStream<Order> orders = rawStream
    .map(json -> parseOrder(json))         // deserialize
    .filter(order -> order.amount > 100);  // filter

// 3. AGGREGATION: count theo category mỗi 1 phút
DataStream<Tuple2<String, Long>> result = orders
    .keyBy(order -> order.category)        // partition by key
    .window(TumblingEventTimeWindows.of(Time.minutes(1)))
    .aggregate(new CountAggregator());

// 4. SINK: ghi ra Kafka hoặc file
result.sinkTo(KafkaSink.<String>builder()...build());

env.execute("Order Count Job");
```

**Luồng dữ liệu:** mỗi event đi qua từng operator theo thứ tự, không đợi event khác. Không có batch.

---

## 4. Flink SQL — Chạy SQL trên stream

Flink hỗ trợ SQL trực tiếp trên data streams. Đây là cách dùng phổ biến nhất cho Data Engineers:

```sql
-- Khai báo source (Kafka topic)
CREATE TABLE orders (
    order_id    BIGINT,
    category    STRING,
    amount      DECIMAL(10, 2),
    event_time  TIMESTAMP(3),
    WATERMARK FOR event_time AS event_time - INTERVAL '5' SECOND
) WITH (
    'connector' = 'kafka',
    'topic' = 'orders',
    'properties.bootstrap.servers' = 'kafka:9092',
    'format' = 'json'
);

-- Khai báo sink (output)
CREATE TABLE order_counts (
    category    STRING,
    cnt         BIGINT,
    window_end  TIMESTAMP(3),
    PRIMARY KEY (category, window_end) NOT ENFORCED
) WITH (
    'connector' = 'jdbc',
    'url' = 'jdbc:postgresql://...'
);

-- Query: đếm orders theo category mỗi 1 phút
INSERT INTO order_counts
SELECT
    category,
    COUNT(*) AS cnt,
    TUMBLE_END(event_time, INTERVAL '1' MINUTE) AS window_end
FROM orders
GROUP BY category, TUMBLE(event_time, INTERVAL '1' MINUTE);
```

Flink SQL tự động xử lý state, watermarks, và late data — không cần viết Java/Python.

---

## 5. Flink vs Spark Streaming — So sánh thực tế

| | Flink | Spark Structured Streaming |
|---|---|---|
| **Mô hình** | True streaming (mỗi event ngay lập tức) | Micro-batch (xử lý từng batch nhỏ) |
| **Độ trễ** | Milliseconds | Seconds (= batch interval) |
| **Event time** | Native, built-in watermark | Có nhưng phức tạp hơn |
| **State management** | Native, RocksDB backend | Có nhưng giới hạn hơn |
| **Ecosystem** | Tốt với Kafka, JDBC, CDC | Tốt với Spark ecosystem (Delta, Parquet) |
| **Khi dùng** | Low latency, complex stateful processing | Tích hợp với Spark batch pipeline |

---

## Câu hỏi ôn tập

1. Flink khác Spark Streaming ở điểm gì cốt lõi? Tại sao Flink có thể đạt latency milliseconds còn Spark Streaming không?
2. JobManager và TaskManager có vai trò gì? Slot là gì?
3. Tại sao một Flink job cần khai báo Watermark? Watermark giải quyết vấn đề gì?
4. Flink SQL `TUMBLE` window khác `HOP` window như thế nào? (Gợi ý: xem [[Flink Concepts]])
5. Khi TaskManager bị crash, Flink phục hồi như thế nào? (Gợi ý: Checkpoint)

---

## Related Topics

Prerequisite:
- [[Overview Kafka]] — Flink thường consume từ Kafka, cần hiểu offset, partition, consumer group

Liên quan:
- [[Flink Concepts]] — Chi tiết watermarks, window types (tumbling/sliding/session), keyed state, checkpointing
- [[Data Change Management]] — Flink xử lý CDC events từ Debezium
- [[Table Format]] — Flink có thể ghi ra Iceberg/Hudi tables trực tiếp
