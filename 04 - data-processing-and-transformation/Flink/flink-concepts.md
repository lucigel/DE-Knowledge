---
tags:
  - flink
  - streaming
  - pyflink
updated: 2026-04-22
prerequisite:
  - "[[Overview Flink]]"
related:
  - "[[Overview Kafka]]"
  - "[[Data Change Management]]"
---

## Prerequisite
- [[Overview Flink]] — Đọc trước để hiểu Flink là gì, tại sao dùng, kiến trúc JobManager/TaskManager

---

## Lộ trình học Flink (Python / PyFlink)

```
Cơ bản
  └── Môi trường & Job đầu tiên
  └── DataStream API (map, filter, keyBy, window)

Trung cấp
  └── Event Time & Watermark
  └── State Management (ValueState, ListState...)
  └── Kết nối Kafka
  └── Checkpointing & Fault Tolerance

Nâng cao
  └── Flink SQL / Table API
  └── CEP (Complex Event Processing)
  └── Deploy lên Kubernetes / YARN
  └── Tuning performance
```

---

# 🟢 CƠ BẢN

## 1. Môi trường & Job đầu tiên

### Tại sao cần setup môi trường?

Flink là một **distributed system** — kể cả khi chạy local trên máy bạn, nó vẫn cần khởi động một **mini-cluster** gồm JobManager (điều phối) và TaskManager (thực thi). PyFlink là thư viện Python để bạn viết logic, nhưng bên dưới Flink vẫn chạy trên JVM (Java Virtual Machine).

Điều này có nghĩa là:
- Máy bạn phải có **Java 11** cài sẵn (Flink chạy trên JVM)
- `pip install apache-flink` tải về PyFlink wrapper + Flink JARs đi kèm
- Khi bạn gọi `env.execute()`, Python giao tiếp với JVM qua Py4J bridge

```
Your Python code
      ↓ Py4J
   JVM process  ←→  JobManager (lên lịch task)
                ←→  TaskManager (chạy thực sự)
```

### Setup

```bash
# Yêu cầu: Java 11+
java -version  # kiểm tra

# Cài PyFlink
pip install apache-flink

# Kiểm tra cài thành công
python -c "import pyflink; print(pyflink.__version__)"
```

### Cấu trúc một PyFlink job

Mọi Flink job đều có 3 phần bắt buộc: **Source** (lấy data từ đâu) → **Transformation** (xử lý gì) → **Sink** (ghi ra đâu). Ngoài ra cần một **ExecutionEnvironment** — đây là object quản lý toàn bộ job: cấu hình, parallelism, checkpoint, v.v.

```python
from pyflink.datastream import StreamExecutionEnvironment

# Tạo environment — đây là "bộ não" quản lý job
# get_execution_environment() tự detect: nếu chạy local → tạo mini-cluster
#                                         nếu submit lên cluster → kết nối cluster
env = StreamExecutionEnvironment.get_execution_environment()

# Parallelism = số task chạy song song cho mỗi operator
# Local dev: đặt 1 để dễ debug (log tuần tự, dễ đọc)
# Production: đặt bằng số Kafka partitions hoặc số CPU cores
env.set_parallelism(1)

# SOURCE: tạo stream từ list tĩnh (chỉ dùng để học/test)
# Trong production sẽ là Kafka, file, database
ds = env.from_collection([1, 2, 3, 4, 5])

# TRANSFORMATION: nhân đôi mỗi phần tử
ds.map(lambda x: x * 2).print()  # print() là sink tạm thời để xem output

# Bắt đầu chạy job — không có dòng này, job không chạy gì cả
# Flink build DAG xong mới execute khi gọi hàm này
env.execute("My First Flink Job")
```

Chạy: `python job.py` — bạn sẽ thấy Flink log khởi động rồi in ra `2, 4, 6, 8, 10`.

> **Lưu ý quan trọng:** `env.execute()` là blocking call — nó chạy đến khi stream kết thúc hoặc bạn Ctrl+C. Với stream thật từ Kafka, nó chạy vô tận.

---

## 2. DataStream API — map, filter, keyBy, window

### Khái niệm: Stream là gì?

Hãy hình dung Flink nhận một **dòng chảy liên tục** của events — giống băng chuyền sân bay. Mỗi kiện hàng (event) chạy qua các trạm xử lý (operators) theo thứ tự. Không có "batch" — mỗi event được xử lý ngay khi đến, không đợi event khác.

```
Kafka → [event1] [event2] [event3] [event4] ...
                ↓ map
          [result1][result2][result3]...
                ↓ filter
          [result1]         [result3]...  (giữ những cái thỏa điều kiện)
```

### 2.1 map — biến đổi từng event

`map` nhận vào 1 event, trả ra 1 event đã biến đổi. Tỉ lệ 1:1.

Dưới đây là ví dụ thực tế: stream orders từ e-commerce, mỗi order là tuple `(user_id, category, amount)`. Ta cần thêm thuế VAT 10%:

```python
from pyflink.datastream import StreamExecutionEnvironment
from pyflink.common.typeinfo import Types

env = StreamExecutionEnvironment.get_execution_environment()
env.set_parallelism(1)

# Dữ liệu mẫu: (user_id, category, amount)
# Trong production, đây sẽ đến từ Kafka
data = [
    ("u1", "food", 50.0),
    ("u2", "tech", 200.0),
    ("u1", "food", 30.0),
    ("u3", "tech", 150.0),
]

# Khai báo kiểu dữ liệu — PyFlink cần biết schema để serialize/deserialize
# khi truyền data giữa các operators (có thể qua network)
ds = env.from_collection(data, type_info=Types.TUPLE([
    Types.STRING(), Types.STRING(), Types.FLOAT()
]))

# map: cộng thuế 10% vào amount
# output_type bắt buộc khi output schema khác input
with_tax = ds.map(
    lambda x: (x[0], x[1], round(x[2] * 1.1, 2)),
    output_type=Types.TUPLE([Types.STRING(), Types.STRING(), Types.FLOAT()])
)

with_tax.print()
env.execute("Map Demo")
```

> **Tại sao phải khai báo `type_info`?** Flink cần serialize dữ liệu để gửi giữa TaskManagers qua network. Nếu không khai báo, Flink dùng Pickle (Python) — chậm hơn và không tương thích Java. Khai báo Types giúp Flink dùng serializer nhanh hơn.

### 2.2 filter — loại bỏ event không cần

`filter` nhận predicate (hàm trả True/False), giữ lại event thỏa điều kiện.

```python
# Chỉ giữ orders > 100 (đơn hàng lớn, cần xử lý ưu tiên)
big_orders = ds.filter(lambda x: x[2] > 100)

# Kết hợp map + filter thành pipeline
result = ds \
    .filter(lambda x: x[2] > 100) \
    .map(lambda x: (x[0], x[2] * 1.1),
         output_type=Types.TUPLE([Types.STRING(), Types.FLOAT()]))

result.print()
env.execute("Filter Demo")
```

### 2.3 keyBy — chia stream theo key

`keyBy` là bước quan trọng nhất trước khi tính aggregate hay dùng state. Nó **partition** stream: mọi event cùng key sẽ luôn đến cùng một operator instance.

**Tại sao cần keyBy?** Hình dung bạn có 4 TaskManagers chạy song song. Nếu không có keyBy, event của user "u1" có thể đến TaskManager 1 lần này, TaskManager 3 lần khác — không thể tính tổng đúng được. Sau keyBy, TẤT CẢ events của "u1" luôn đến cùng 1 slot.

```
Before keyBy:     TM1: [u1,100][u3,150]   TM2: [u2,200][u1,30]
                       (u1 bị split → không sum đúng được)

After keyBy:      TM1: [u1,100][u1,30]    TM2: [u2,200]    TM3: [u3,150]
                       (u1 luôn ở TM1 → sum đúng)
```

```python
# keyBy theo user_id — lambda nhận 1 event, trả về key
keyed = ds.key_by(lambda x: x[0])  # x[0] = user_id

# Sau keyBy, có thể dùng reduce để tính tổng per-user
total_per_user = keyed.reduce(
    lambda a, b: (a[0], a[1], a[2] + b[2])
    # Cộng dồn amount, giữ user_id và category của event mới nhất
)
total_per_user.print()
env.execute("KeyBy Demo")
```

### 2.4 window — tính aggregate theo thời gian

**Vấn đề:** Stream chạy vô tận — không có "kết thúc" để tính SUM hay COUNT. Window giải quyết điều này bằng cách **chia stream thành các đoạn thời gian** có thể tính aggregate.

Ví dụ: "Tổng doanh thu mỗi phút" → chia stream thành cửa sổ 1 phút, tính SUM trong mỗi cửa sổ.

```python
from pyflink.datastream.window import TumblingProcessingTimeWindows
from pyflink.common.time import Time

# Đếm số orders mỗi 1 phút, theo từng user
# Cần keyBy trước — window luôn tính per-key
result = ds \
    .key_by(lambda x: x[0]) \
    .window(TumblingProcessingTimeWindows.of(Time.minutes(1))) \
    .reduce(lambda a, b: (a[0], a[1], a[2] + b[2]))

result.print()
env.execute("Window Demo")
```

> **ProcessingTime vs EventTime:** Ở đây dùng `ProcessingTimeWindows` — cửa sổ dựa trên đồng hồ máy chủ Flink, đơn giản nhất để học. Phần Trung cấp sẽ giải thích tại sao production cần **EventTime** và **Watermark** thay thế.

---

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

# 🔴 NÂNG CAO

## 9. Flink SQL / Table API

### Tại sao cần Flink SQL?

DataStream API rất linh hoạt nhưng verbose. Flink SQL viết SQL trực tiếp trên stream, Flink tự tối ưu execution plan. Ưu tiên dùng Flink SQL cho ETL thông thường, chỉ xuống DataStream API khi cần logic phức tạp.

| API | Khi dùng |
|-----|---------|
| DataStream API | Custom logic, CEP, ML inference |
| Table API | Mix Python + SQL, type-safe |
| Flink SQL | ETL, aggregation thông thường |

### 9.1 Khởi tạo TableEnvironment

TableEnvironment là entry point cho SQL/Table API — tương đương StreamExecutionEnvironment nhưng dành cho SQL.

```python
from pyflink.table import EnvironmentSettings, TableEnvironment

settings = EnvironmentSettings.in_streaming_mode()
t_env = TableEnvironment.create(settings)
```

### 9.2 Khai báo Source và Sink bằng DDL

Thay vì tạo KafkaSource object trong Python, Flink SQL khai báo schema + connector config trực tiếp trong SQL DDL:

```python
# WATERMARK FOR ... → Flink tự gắn watermark theo event_time field
t_env.execute_sql("""
    CREATE TABLE orders (
        order_id   BIGINT,
        user_id    STRING,
        amount     DOUBLE,
        category   STRING,
        event_time TIMESTAMP(3),
        WATERMARK FOR event_time AS event_time - INTERVAL '5' SECOND
    ) WITH (
        'connector' = 'kafka',
        'topic' = 'orders',
        'properties.bootstrap.servers' = 'localhost:9092',
        'scan.startup.mode' = 'latest-offset',
        'format' = 'json'
    )
""")

t_env.execute_sql("""
    CREATE TABLE order_summary (
        category   STRING,
        total      DOUBLE,
        window_end TIMESTAMP(3),
        PRIMARY KEY (category, window_end) NOT ENFORCED
    ) WITH (
        'connector' = 'jdbc',
        'url' = 'jdbc:postgresql://localhost/mydb',
        'table-name' = 'order_summary'
    )
""")

# TUMBLE() = Tumbling Window theo event_time đã khai báo
# execute_sql với INSERT INTO là async — submit xong là return
t_env.execute_sql("""
    INSERT INTO order_summary
    SELECT
        category,
        SUM(amount) AS total,
        TUMBLE_END(event_time, INTERVAL '1' MINUTE) AS window_end
    FROM orders
    GROUP BY category, TUMBLE(event_time, INTERVAL '1' MINUTE)
""")
```

---

## 10. CEP — Complex Event Processing

### CEP là gì và khi nào cần?

CEP phát hiện **pattern** trong chuỗi events — không xử lý từng event riêng lẻ mà tìm sự kết hợp theo thứ tự/điều kiện:
- Fraud: "3 giao dịch lớn trong 10 phút từ các quốc gia khác nhau"
- Security: "Login fail 5 lần liên tiếp trong 2 phút" → brute-force alert
- Business: "Order tạo → không thanh toán 30 phút" → gửi reminder

```python
from pyflink.datastream import StreamExecutionEnvironment
from pyflink.cep import CEP, Pattern
from pyflink.common.time import Time
from pyflink.common.typeinfo import Types

env = StreamExecutionEnvironment.get_execution_environment()
env.set_parallelism(1)

# Stream: (user_id, action, timestamp_ms)
ds = env.from_collection(
    [
        ("u1", "login_fail", 1000),
        ("u1", "login_fail", 2000),
        ("u1", "login_fail", 3000),  # 3 fail liên tiếp → alert
        ("u2", "login_success", 1500),
    ],
    type_info=Types.TUPLE([Types.STRING(), Types.STRING(), Types.LONG()])
)

# Pattern: 3 lần fail liên tiếp trong 5 phút
# begin() → tên event đầu tiên trong pattern
# where() → điều kiện lọc
# times(3) → phải xảy ra đúng 3 lần
# consecutive() → liên tiếp, không có event khác xen giữa
# within() → toàn bộ pattern trong 5 phút
pattern = (Pattern.begin("fail")
    .where(lambda e, _: e[1] == "login_fail")
    .times(3)
    .consecutive()
    .within(Time.minutes(5)))

# Phải keyBy trước — CEP track pattern per key (per user)
pattern_stream = CEP.pattern(ds.key_by(lambda x: x[0]), pattern)

alerts = pattern_stream.select(
    lambda matched: (matched["fail"][0][0], "BRUTE_FORCE_ALERT")
)
alerts.print()
env.execute("CEP Brute Force")
```

---

## 11. Deploy lên Kubernetes / YARN

### Tại sao không chạy local mãi?

Local mini-cluster không có fault tolerance thật, không scale. Production cần HA (JobManager standby), scalability (thêm TaskManagers), và resource isolation.

### 11.1 Deploy trên YARN

```bash
# Application mode: mỗi job có YARN application riêng (production recommended)
flink run-application \
  -t yarn-application \
  -Djobmanager.memory.process.size=1024m \
  -Dtaskmanager.memory.process.size=2048m \
  -Dtaskmanager.numberOfTaskSlots=4 \
  -py my_job.py

yarn application -list  # xem trạng thái
```

### 11.2 Deploy trên Kubernetes

```dockerfile
# Dockerfile
FROM apache/flink:1.18-python3
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY my_job.py /opt/flink/usrlib/my_job.py
COPY flink-sql-connector-kafka-1.18.0.jar /opt/flink/lib/
```

```bash
docker build -t my-registry/pyflink-job:v1.0 .
docker push my-registry/pyflink-job:v1.0

# Submit — Application mode (1 K8s deployment per job)
./bin/flink run-application \
  --target kubernetes-application \
  -Dkubernetes.cluster-id=order-job \
  -Dkubernetes.container.image=my-registry/pyflink-job:v1.0 \
  -Dkubernetes.taskmanager.replicas=3 \
  -Dstate.checkpoints.dir=s3://bucket/checkpoints \
  local:///opt/flink/usrlib/my_job.py
```

| Mode | Mô tả | Khi dùng |
|------|-------|----------|
| Session | Nhiều jobs dùng chung cluster | Dev/test |
| Application | 1 cluster per job | Production |

---

## 12. Performance Tuning

### Khi nào cần tuning?

Flink Web UI (port 8081) hiện **backpressure**:
- 🟢 OK: operator xử lý kịp
- 🔴 High backpressure: bottleneck — cần xử lý ngay

### 12.1 Parallelism

Quy tắc: **parallelism source = số Kafka partitions**. Nhiều hơn là lãng phí slots, ít hơn là bottleneck.

```python
env.set_parallelism(4)                           # global
ds.map(heavy_transform).set_parallelism(8)       # per-operator
```

### 12.2 Checklist Production

```
Parallelism = số Kafka partitions (source)
RocksDB backend khi state > vài GB
Checkpoint interval 60-120s (không quá ngắn — tốn I/O)
Tránh tạo objects mới trong hot path (GC pressure)
Ưu tiên Flink SQL (optimizer tự tune)
Monitor backpressure Web UI port 8081
Incremental checkpoint với RocksDB
```

```python
# Incremental checkpoint — chỉ lưu delta
from pyflink.datastream.state_backend import EmbeddedRocksDBStateBackend
env.set_state_backend(EmbeddedRocksDBStateBackend(incremental=True))
```

---

## Câu hỏi ôn tập

**Cơ bản:**
1. Viết PyFlink job đọc collection, filter số lẻ, nhân đôi rồi print.
2. `keyBy` làm gì? Tại sao cần trước window?
3. Tumbling vs Sliding Window — dùng khi nào?

**Trung cấp:**
4. Event Time vs Processing Time — khi nào Event Time quan trọng?
5. Watermark hoạt động thế nào để quyết định đóng cửa sổ?
6. Viết KeyedProcessFunction đếm số lần mỗi user xuất hiện.
7. Checkpoint barrier hoạt động thế nào? Tại sao đảm bảo exactly-once?

**Nâng cao:**
8. Khi nào dùng Flink SQL thay DataStream API?
9. Viết CEP pattern: "amount tăng 3 lần liên tiếp trong 10 phút".
10. Application mode K8s khác Session mode thế nào?
11. Backpressure đỏ — nguyên nhân và cách xử lý?

---

## Related Topics

- [[Overview Flink]] — Kiến trúc, DataStream API cơ bản
- [[Overview Kafka]] — Kafka offset trong checkpoint → exactly-once
- [[Data Change Management]] — Flink xử lý CDC events
- [[Table Format]] — Flink ghi ra Iceberg/Hudi
