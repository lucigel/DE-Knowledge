# Apache Flink — Overview

## ❓ Vấn đề Tool này giải quyết

Nhiều hệ thống xử lý dữ liệu truyền thống được thiết kế theo tư duy batch-first. Ngay cả khi xử lý streaming, chúng thường gom event thành micro-batch rồi mới tính toán. Cách này đủ tốt cho nhiều use case, nhưng sẽ lộ điểm yếu khi hệ thống cần:

- latency rất thấp
- xử lý theo event time
- xử lý late/out-of-order events
- stateful streaming chính xác
- recovery tốt khi job lỗi

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

### 1. Stream-first engine

Flink được thiết kế theo tư duy **mọi thứ đều là stream**. Batch chỉ là trường hợp đặc biệt của stream hữu hạn. Điều này giúp Flink mạnh ở các bài toán event-driven và continuous processing.

### 2. Architecture

- **JobManager**: nhận job, tối ưu execution graph, điều phối và theo dõi job.
- **TaskManager**: thực thi operators thực tế.
- **Slots**: đơn vị tài nguyên để chạy tasks song song.

### 3. Stateful processing

Flink nổi bật ở khả năng quản lý **state**. Điều này cực kỳ quan trọng cho các bài toán như:

- đếm event theo user
- sessionization
- fraud detection
- rolling aggregations

### 4. Event time và watermarks

Flink không chỉ xử lý theo processing time. Nó hỗ trợ **event time**, nghĩa là tính toán dựa trên thời điểm event thực sự xảy ra. Watermark được dùng để cho engine biết khi nào có thể xem một khoảng thời gian là đủ dữ liệu để đóng window.

### 5. Checkpointing và recovery

Flink định kỳ chụp snapshot state để có thể khôi phục job khi failure xảy ra. Đây là nền tảng để xây exact-once semantics cho nhiều pipeline streaming.

## 💻 Cú pháp / Code Examples

```sql
CREATE TABLE orders (
    order_id BIGINT,
    category STRING,
    amount DECIMAL(10, 2),
    event_time TIMESTAMP(3),
    WATERMARK FOR event_time AS event_time - INTERVAL '5' SECOND
) WITH (
    'connector' = 'kafka',
    'topic' = 'orders',
    'properties.bootstrap.servers' = 'kafka:9092',
    'format' = 'json'
);
```

```sql
SELECT
    category,
    COUNT(*) AS cnt,
    TUMBLE_END(event_time, INTERVAL '1' MINUTE) AS window_end
FROM orders
GROUP BY category, TUMBLE(event_time, INTERVAL '1' MINUTE);
```

```python
# PyFlink sketch
stream \
  .key_by(lambda x: x.user_id) \
  .process(MyStatefulFunction())
```

## ⚠️ Gotchas & Common Mistakes

- **Nhầm Flink với batch engine mở rộng**: Flink mạnh nhất khi bài toán thật sự cần stream-first semantics.
- **Không hiểu watermark**: rất dễ tính sai khi có late events.
- **State phình quá lớn**: state backend và checkpoint cost có thể tăng mạnh.
- **Windowing sai loại**: chọn tumbling/sliding/session không đúng sẽ cho kết quả business sai.
- **Xem nhẹ operational complexity**: Flink mạnh nhưng vận hành không hề đơn giản ở production scale.

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"flink architecture jobmanager taskmanager slots"`
- `"flink event time watermark window"`
- `"flink checkpoint barrier mechanism"`
- Nguồn gợi ý: Apache Flink docs, Ververica blog

## 🔗 Related Notes

- [[flink-concepts]] — phần internals quan trọng như watermarks, windows, state và checkpointing.
- [[kafka-overview]] — Kafka thường là nguồn event log phía trước Flink.
- [[data-change-management]] — Flink thường xử lý CDC stream hoặc event stream liên tục.
- [[dbt-overview]] — dbt mạnh cho batch/warehouse transforms, Flink mạnh cho continuous stream processing.

## 🧠 Quiz

**Q1: Vì sao Flink được gọi là stream-first engine?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì Flink coi stream là abstraction gốc. Batch chỉ là trường hợp đặc biệt của stream hữu hạn, chứ không phải ngược lại.
</details>

**Q2: Event time quan trọng ở điểm nào?**
<details>
<summary>👁️ Xem đáp án</summary>
Nó cho phép tính toán theo thời điểm event thực sự xảy ra thay vì lúc hệ thống nhận được event, rất quan trọng khi có out-of-order hoặc delayed events.
</details>

**Q3: Vì sao state là lợi thế lớn của Flink?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì nhiều bài toán streaming thực tế cần nhớ ngữ cảnh giữa các events. Flink có cơ chế stateful processing và checkpointing rất mạnh để hỗ trợ điều đó.
</details>

---
**Tags:** #data-engineering #flink #stream-processing #tool #intermediate
