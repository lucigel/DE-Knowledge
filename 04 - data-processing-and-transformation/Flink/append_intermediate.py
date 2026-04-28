import pathlib

target = pathlib.Path(__file__).parent / "Flink Concepts.md"

section = r"""
# 🟡 TRUNG CẤP

## 3. Ba loại Time trong Flink

### Tại sao Flink cần quan tâm đến time?

Trong stream thực tế, thời gian là nguồn gốc của hầu hết bug. Ví dụ: bạn tính "số đơn mỗi phút" từ Kafka. Một event xảy ra lúc 10:00:30 nhưng do mạng chập chờn, đến Flink lúc 10:02:15.

| Loại | Ý nghĩa | Ai quyết định | Dùng khi nào |
|------|---------|--------------|-------------|
| **Event Time** | Lúc event thực sự xảy ra | Producer gắn vào message | Production — chính xác |
| **Processing Time** | Lúc Flink nhận event | Đồng hồ Flink server | Dev/test — đơn giản |
| **Ingestion Time** | Lúc vào Flink source | Flink source tự gắn | Deprecated |

- **Processing Time**: event đến 10:02:15 → cửa sổ 10:02-10:03 → **SAI về business**
- **Event Time**: event xảy ra 10:00:30 → cửa sổ 10:00-10:01 → **ĐÚNG**

Production dùng Event Time. Processing Time chỉ cho dev/test.

---

## 4. Watermark — Giải quyết bài toán "đợi bao lâu?"

### Vấn đề

Khi dùng Event Time, Flink phải biết "cửa sổ 10:00-10:01 đã đủ events chưa để đóng?". Không thể đợi mãi vì stream vô tận.

**Watermark** là tín hiệu Flink tự chèn vào stream:
> "Mọi event có event_time ≤ W đã đến rồi. Events muộn hơn bị coi là late."

Chiến lược phổ biến: **Bounded Out-of-Orderness**
```
Watermark = max(event_time đã thấy) - lag
lag = 5s → chấp nhận events đến muộn tối đa 5 giây
Khi Watermark > 10:01 → đóng cửa sổ [10:00-10:01)
```

```python
from pyflink.datastream import StreamExecutionEnvironment
from pyflink.common.watermark_strategy import WatermarkStrategy, TimestampAssigner
from pyflink.common import Duration
from pyflink.common.typeinfo import Types

env = StreamExecutionEnvironment.get_execution_environment()
env.set_parallelism(1)

# Bước 1: Lấy timestamp từ event — phải trả về epoch milliseconds
class OrderTimestampAssigner(TimestampAssigner):
    def extract_timestamp(self, value, record_timestamp):
        return int(value[2])  # value[2] = event_time_ms

# Bước 2: Tạo strategy
strategy = (WatermarkStrategy
    .for_bounded_out_of_orderness(Duration.of_seconds(5))
    .with_timestamp_assigner(OrderTimestampAssigner()))

# Bước 3: Gắn strategy vào stream
data = [("u1", 100.0, 1700000000000), ("u2", 200.0, 1700000005000)]
ds = env.from_collection(
    data,
    type_info=Types.TUPLE([Types.STRING(), Types.FLOAT(), Types.LONG()])
).assign_timestamps_and_watermarks(strategy)
# ds bây giờ có Event Time → dùng TumblingEventTimeWindows được
```

Late events sau khi cửa sổ đóng mặc định bị drop. Giữ lại:
```python
.allowed_lateness(Time.seconds(30))   # giữ cửa sổ thêm 30s
.side_output_late_data(late_tag)      # route late ra stream riêng
```

---

## 5. Window Types

### Tại sao có nhiều loại window?

- "Doanh thu mỗi giờ" → không overlap → **Tumbling**
- "Trung bình động 5 phút" → overlap → **Sliding**
- "Hành vi trong một phiên" → không fixed size → **Session**

### 5.1 Tumbling Window — Không overlap

```
|--0:00--|--0:01--|--0:02--|
```
Mỗi event thuộc đúng 1 cửa sổ.

```python
from pyflink.datastream.window import TumblingEventTimeWindows
from pyflink.common.time import Time

ds.key_by(lambda x: x[1]) \
  .window(TumblingEventTimeWindows.of(Time.minutes(1))) \
  .reduce(lambda a, b: (a[0], a[1], a[2] + b[2]))
```
Dùng khi: doanh thu theo giờ, đếm đơn theo ngày.

### 5.2 Sliding Window — Overlap

```
size=5m, slide=1m:
|----0:00-0:05----|
     |----0:01-0:06----|
```
Một event có thể thuộc nhiều cửa sổ. Slide nhỏ → tốn tài nguyên hơn.

```python
from pyflink.datastream.window import SlidingEventTimeWindows

ds.key_by(lambda x: x[0]) \
  .window(SlidingEventTimeWindows.of(Time.minutes(5), Time.minutes(1)))
```
Dùng khi: moving average, anomaly detection.

### 5.3 Session Window — Không fixed size

Mở khi event đến, đóng khi không có event trong gap time.

```
u1: [10:00][10:01]  [gap>5m]  [10:10]
    |--session 1--|            |-s2-|
```

```python
from pyflink.datastream.window import EventTimeSessionWindows

ds.key_by(lambda x: x[0]) \
  .window(EventTimeSessionWindows.with_gap(Time.minutes(5)))
```
Dùng khi: user session analysis.

---

## 6. State Management

### Tại sao cần State?

map/filter là **stateless** — mỗi event độc lập. Nhưng nhiều bài toán cần "nhớ":
- "Tổng chi tiêu user từ trước đến nay" → nhớ tổng cũ
- "User fail login bao nhiêu lần?" → đếm

Flink State = **vùng nhớ per-key, Flink quản lý** — có thể checkpoint và restore khi crash.

```python
from pyflink.datastream import StreamExecutionEnvironment
from pyflink.datastream.functions import KeyedProcessFunction
from pyflink.datastream.state import ValueStateDescriptor
from pyflink.common.typeinfo import Types

class RunningTotalFunction(KeyedProcessFunction):

    def open(self, runtime_context):
        # open() gọi 1 lần khi start — khai báo state ở đây
        # Tên "running-total" dùng để identify trong checkpoint
        descriptor = ValueStateDescriptor("running-total", Types.FLOAT())
        self.total_state = runtime_context.get_state(descriptor)

    def process_element(self, value, ctx, out):
        # Đọc state của KEY HIỆN TẠI — mỗi user_id có state riêng
        current = self.total_state.value() or 0.0
        new_total = current + value[1]
        self.total_state.update(new_total)  # lưu lại cho event tiếp theo
        out.collect((value[0], new_total))

env = StreamExecutionEnvironment.get_execution_environment()
env.set_parallelism(1)
ds = env.from_collection(
    [("u1", 100.0), ("u2", 200.0), ("u1", 50.0)],
    type_info=Types.TUPLE([Types.STRING(), Types.FLOAT()])
)
ds.key_by(lambda x: x[0]) \
  .process(RunningTotalFunction(),
           output_type=Types.TUPLE([Types.STRING(), Types.FLOAT()])) \
  .print()
env.execute("Running Total")
# Output: u1→100, u2→200, u1→150
```

**Các loại State:**

| State | Lưu gì | Ví dụ |
|-------|--------|-------|
| ValueState\<T\> | 1 giá trị per key | Running total |
| ListState\<T\> | Danh sách per key | N events gần nhất |
| MapState\<K,V\> | Map per key | Đếm theo category |

**State Backend:**
- HashMapStateBackend (default): RAM, nhanh, giới hạn heap
- EmbeddedRocksDBStateBackend: disk+RAM cache, handle state TB

```python
from pyflink.datastream.state_backend import EmbeddedRocksDBStateBackend
env.set_state_backend(EmbeddedRocksDBStateBackend())
```

---

## 7. Kết nối Kafka

### Tại sao Kafka + Flink luôn đi cùng?

Kafka lưu events có thứ tự, **replay được từ bất kỳ offset nào** — nền tảng cho exactly-once:
1. Checkpoint lưu state + Kafka offset hiện tại
2. Crash → restore state + seek Kafka về offset → replay events chưa xử lý
3. Không mất, không duplicate

PyFlink cần JAR riêng:
```bash
wget https://repo1.maven.org/maven2/org/apache/flink/flink-sql-connector-kafka/1.18.0/flink-sql-connector-kafka-1.18.0.jar
```

```python
from pyflink.datastream import StreamExecutionEnvironment
from pyflink.datastream.connectors.kafka import (
    KafkaSource, KafkaSink,
    KafkaRecordSerializationSchema, DeliveryGuarantee
)
from pyflink.common.serialization import SimpleStringSchema
from pyflink.common.watermark_strategy import WatermarkStrategy

env = StreamExecutionEnvironment.get_execution_environment()
# JAR phải thêm trước khi tạo source/sink
env.add_jars("file:///path/to/flink-sql-connector-kafka-1.18.0.jar")

source = KafkaSource.builder() \
    .set_bootstrap_servers("localhost:9092") \
    .set_topics("orders") \
    .set_group_id("flink-consumer-group") \
    .set_value_only_deserializer(SimpleStringSchema()) \
    .build()

ds = env.from_source(source, WatermarkStrategy.no_watermarks(), "Kafka Source")

sink = KafkaSink.builder() \
    .set_bootstrap_servers("localhost:9092") \
    .set_record_serializer(
        KafkaRecordSerializationSchema.builder()
            .set_topic("output-topic")
            .set_value_serialization_schema(SimpleStringSchema())
            .build()
    ) \
    .set_delivery_guarantee(DeliveryGuarantee.AT_LEAST_ONCE) \
    .build()

ds.map(lambda x: x.upper()).sink_to(sink)
env.execute("Kafka Pipeline")
```

---

## 8. Checkpointing & Fault Tolerance

### Tại sao cần Checkpoint?

Job chạy 24/7. Không có backup → TaskManager crash → state mất → chạy lại từ đầu.

Checkpoint = **định kỳ snapshot state** vào S3/HDFS. Crash → restore snapshot + replay Kafka.

**Cơ chế barrier — không pause stream:**
```
JobManager chèn barrier vào sources
  → Operator nhận đủ barriers → snapshot state → forward barrier
  → Tất cả sinks nhận barrier → checkpoint hoàn thành
Stream vẫn chạy suốt quá trình — không downtime
```

```python
from pyflink.datastream.checkpoint_config import CheckpointingMode

env.enable_checkpointing(60_000)  # mỗi 60 giây

config = env.get_checkpoint_config()
# EXACTLY_ONCE: mỗi record xử lý đúng 1 lần (cần Kafka transaction)
# AT_LEAST_ONCE: đơn giản hơn, có thể duplicate sau recover
config.set_checkpointing_mode(CheckpointingMode.EXACTLY_ONCE)
config.set_min_pause_between_checkpoints(30_000)  # tránh checkpoint chồng
config.set_checkpoint_timeout(20_000)             # abort nếu quá 20s
config.set_max_concurrent_checkpoints(1)
env.get_checkpoint_config().set_checkpoint_storage("s3://bucket/checkpoints")
```

Savepoint (thủ công) vs Checkpoint (tự động):
- Checkpoint: auto-recover khi crash
- Savepoint: upgrade job, migrate cluster

```bash
flink savepoint <job-id> s3://bucket/savepoints/
```

---
"""

with open(target, "a", encoding="utf-8") as f:
    f.write(section)

print("Done: intermediate section appended")
