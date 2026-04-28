# Flink Concepts — Time, Window, State, Checkpoint

## ❓ Vấn đề Tool này giải quyết

Khi code ứng dụng streaming thực tế (DataStream API / PyFlink), developer đối mặt với nhiều bài toán phức tạp mà batch processing không có:
- Làm sao phân biệt thời gian event xảy ra và thời gian event đến hệ thống?
- Stream không bao giờ kết thúc, làm sao để gom nhóm dữ liệu và tính tổng/trung bình?
- Khi tính toán aggregation, làm sao để lưu "trạng thái" (state) mà không sợ mất khi server sập?
- Làm sao đảm bảo dữ liệu không bị nhân đôi (Exactly-once) khi restart hệ thống?

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

- **Event Time & Watermarks:** Phân loại thời gian. Watermark báo cho Flink biết cửa sổ thời gian đã sẵn sàng đóng lại để tính toán.
- **Windowing:** Cắt stream vô tận thành các khoảng hữu hạn (Tumbling, Sliding, Session).
- **State Backend:** Vùng nhớ cục bộ của Flink để lưu trạng thái giữa các events.
- **Checkpoint Barrier:** Cơ chế chèn barrier vào stream. Khi barrier chạy qua tất cả operators, snapshot của State sẽ được lưu xuống S3/HDFS.

## 💻 Cú pháp / Code Examples

### 1. DataStream API Cơ bản (map, filter, keyBy)

```python
from pyflink.datastream import StreamExecutionEnvironment
from pyflink.common.typeinfo import Types

env = StreamExecutionEnvironment.get_execution_environment()
ds = env.from_collection([("u1", 50.0), ("u2", 200.0), ("u1", 30.0)],
                         type_info=Types.TUPLE([Types.STRING(), Types.FLOAT()]))

# filter: chỉ lấy amount > 40
# map: + 10% thuế
# key_by: gom nhóm theo user (index 0) để tính tổng
ds.filter(lambda x: x[1] > 40) \
  .map(lambda x: (x[0], x[1] * 1.1), output_type=Types.TUPLE([Types.STRING(), Types.FLOAT()])) \
  .key_by(lambda x: x[0]) \
  .reduce(lambda a, b: (a[0], a[1] + b[1])) \
  .print()

env.execute()
```

### 2. Time & Watermarks

- **Event Time:** Lúc event xảy ra (theo log từ client). Production luôn dùng loại này.
- **Processing Time:** Lúc Flink nhận được event. Dùng cho Dev/Test.

**Watermark** là tín hiệu chèn vào stream biểu thị "Mọi event có Event Time <= W đã đến rồi". Nếu event đến trễ hơn Watermark, nó bị coi là **Late Data**.

```python
from pyflink.common.watermark_strategy import WatermarkStrategy
from pyflink.common import Duration

# Chấp nhận data trễ tối đa 5 giây (Bounded Out-of-Orderness)
strategy = WatermarkStrategy \
    .for_bounded_out_of_orderness(Duration.of_seconds(5)) \
    .with_timestamp_assigner(MyTimestampAssigner())

ds.assign_timestamps_and_watermarks(strategy)
```

### 3. Các loại Window

- **Tumbling Window:** Các cửa sổ có kích thước cố định, **không đè lên nhau** (overlap). Dùng cho: "Đếm đơn hàng mỗi ngày".
- **Sliding Window:** Các cửa sổ có kích thước cố định nhưng **có đè lên nhau**. Một event có thể nằm trong nhiều cửa sổ. Dùng cho: "Moving average (trung bình động) trong 5 phút, cập nhật mỗi 1 phút".
- **Session Window:** Cửa sổ mở khi có event, đóng lại khi **khoảng cách giữa các event (gap)** vượt quá ngưỡng định trước. Dùng cho: "User session analysis".

```python
# Tumbling Window 1 phút
ds.key_by(lambda x: x[0]) \
  .window(TumblingEventTimeWindows.of(Time.minutes(1)))

# Sliding Window (Size 5m, Slide 1m)
ds.key_by(lambda x: x[0]) \
  .window(SlidingEventTimeWindows.of(Time.minutes(5), Time.minutes(1)))
```

### 4. Checkpointing & State Management

**Checkpointing** lưu state hiện tại của tất cả operators và Kafka offset xuống S3/HDFS. 

```python
from pyflink.datastream.checkpoint_config import CheckpointingMode
from pyflink.datastream.state_backend import EmbeddedRocksDBStateBackend

# Tạo checkpoint mỗi 60 giây, lưu trên disk bằng RocksDB
env.enable_checkpointing(60000)
env.get_checkpoint_config().set_checkpointing_mode(CheckpointingMode.EXACTLY_ONCE)
env.set_state_backend(EmbeddedRocksDBStateBackend(incremental=True))
env.get_checkpoint_config().set_checkpoint_storage("s3://bucket/checkpoints")
```

## ⚠️ Gotchas & Common Mistakes

- **Quên `env.execute()`:** Code Python/Java chỉ build DAG. Không có lệnh này, pipeline sẽ không bao giờ chạy.
- **Bỏ qua TypeInfo trong PyFlink:** PyFlink cần biết schema thông qua `Types.TUPLE(...)` để serialize dữ liệu hiệu quả, nếu không nó sẽ fallback về Pickle (rất chậm).
- **Không dùng keyBy trước Window/State:** Phải luôn chia luồng dữ liệu (keyBy) trước khi áp dụng Window hoặc State để tránh dồn toàn bộ task vào 1 single slot (gây nghẽn).

## 🔗 Related Notes

- [[flink-overview]] — Kiến trúc tổng quan của Flink.
- [[kafka-overview]] — Sự kết hợp Kafka (Replayable Log) và Flink Checkpoint mang lại Exactly-Once.

## 🧠 Quiz

**Q1: Sự khác biệt cốt lõi giữa Processing Time và Event Time là gì? Tại sao Production lại chọn Event Time?**

<details>
<summary>👁️ Xem đáp án</summary>

Processing Time là thời gian máy chủ Flink nhận được event, Event Time là thời gian thực tế event được sinh ra tại nguồn. Production luôn dùng Event Time vì mạng có thể bị trễ, dẫn đến event đến Flink sai thứ tự. Event Time đảm bảo kết quả tính toán cửa sổ luôn chính xác bất kể dữ liệu tới nhanh hay chậm.

</details>

---

**Q2: Tumbling Window khác Sliding Window như thế nào?**

<details>
<summary>👁️ Xem đáp án</summary>

Tumbling Window chia thời gian thành các khung cố định liền kề nhau và KHÔNG chồng lấp (VD: [0-5m], [5-10m]). Một event thuộc duy nhất 1 cửa sổ. Sliding Window có kích thước cố định nhưng trượt đi một khoảng (Slide) và CÓ chồng lấp. Một event có thể thuộc nhiều cửa sổ khác nhau (VD: window 5m, trượt 1m).

</details>

---
**Tags:** #data-engineering #processing #flink #streaming #concept #advanced
