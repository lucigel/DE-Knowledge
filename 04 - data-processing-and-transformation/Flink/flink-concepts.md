# Flink Concepts

## ❓ Vấn đề Tool này giải quyết

Khi bắt đầu dùng Flink, phần khó nhất không nằm ở việc viết `map` hay `filter`, mà là hiểu các concept quyết định tính đúng/sai của cả pipeline:

- event time khác gì processing time
- watermark dùng để làm gì
- cửa sổ nào phù hợp với bài toán
- state được lưu ở đâu
- checkpoint giúp recovery ra sao

Nếu không hiểu các concept này, pipeline streaming rất dễ cho kết quả sai âm thầm.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

### 1. Event Time vs Processing Time

- **Processing Time**: thời điểm hệ thống xử lý event.
- **Event Time**: thời điểm event thực sự xảy ra ngoài đời thực.

Trong production analytics, event time thường quan trọng hơn vì network delay và out-of-order arrival là chuyện bình thường.

### 2. Watermarks

Watermark là cơ chế để Flink ước lượng rằng "các event cũ hơn mốc thời gian này hầu như đã đến đủ". Nhờ đó Flink biết khi nào có thể đóng window và phát kết quả.

### 3. Windows

- **Tumbling Window**: các khoảng thời gian rời nhau, không overlap.
- **Sliding Window**: các khoảng thời gian overlap.
- **Session Window**: nhóm event theo khoảng im lặng giữa các events.

### 4. State

State giúp operator nhớ dữ liệu từ các event trước đó. Có nhiều loại state như keyed state hoặc operator state, tùy theo logic xử lý.

### 5. Checkpointing

Checkpoint là snapshot định kỳ của state và progress. Nếu job fail, Flink có thể restore từ checkpoint gần nhất thay vì tính lại từ đầu.

## 💻 Cú pháp / Code Examples

```python
from pyflink.common.watermark_strategy import WatermarkStrategy
from pyflink.common import Duration

strategy = WatermarkStrategy \
    .for_bounded_out_of_orderness(Duration.of_seconds(5)) \
    .with_timestamp_assigner(MyTimestampAssigner())
```

```python
stream.assign_timestamps_and_watermarks(strategy)
```

```python
# Example tumbling window
stream \
  .key_by(lambda x: x.user_id) \
  .window(TumblingEventTimeWindows.of(Time.minutes(1)))
```

```python
env.enable_checkpointing(60000)  # every 60 seconds
```

## ⚠️ Gotchas & Common Mistakes

- **Dùng processing time cho bài toán cần event truth**: rất dễ làm metric lệch.
- **Watermark quá chặt**: late events bị bỏ qua nhiều.
- **Watermark quá lỏng**: latency tăng vì windows đóng chậm.
- **State backend không phù hợp**: state lớn có thể làm checkpoint chậm và recovery nặng.
- **Không thiết kế late event handling**: đây là lỗi cực phổ biến trong real-time analytics.

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"flink event time vs processing time"`
- `"flink watermark late events diagram"`
- `"flink tumbling sliding session windows"`
- Nguồn gợi ý: Apache Flink docs, Ververica training materials

## 🔗 Related Notes

- [[flink-overview]] — bức tranh tổng thể về Flink trước khi đi vào internals.
- [[kafka-overview]] — Kafka thường cung cấp event stream đầu vào cho Flink.
- [[advanced-sql-technique]] — một số tư duy windowing trong SQL giúp dễ hiểu hơn các window trong streaming.
- [[data-validation]] — streaming outputs cũng cần validation, đặc biệt với late/out-of-order events.

## 🧠 Quiz

**Q1: Vì sao event time thường quan trọng hơn processing time trong analytics?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì processing time phụ thuộc vào lúc hệ thống nhận được event, trong khi event time phản ánh thời điểm business event thực sự xảy ra. Khi có network delay hoặc out-of-order data, event time cho kết quả đúng hơn.
</details>

**Q2: Watermark giúp Flink làm gì?**
<details>
<summary>👁️ Xem đáp án</summary>
Nó giúp Flink quyết định khi nào có thể xem một mốc thời gian là đủ dữ liệu để đóng window và phát kết quả mà vẫn chấp nhận một mức late data nhất định.
</details>

**Q3: Checkpoint khác gì cache hay save tạm thông thường?**
<details>
<summary>👁️ Xem đáp án</summary>
Checkpoint là snapshot có chủ đích của state và progress để phục vụ recovery và correctness của streaming job, không chỉ đơn giản là lưu tạm dữ liệu.
</details>

---
**Tags:** #data-engineering #flink #watermark #window #state #checkpoint #tool #intermediate
