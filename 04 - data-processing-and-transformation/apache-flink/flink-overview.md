# Apache Flink — Overview

## ❓ Vấn đề Tool này giải quyết

Các framework xử lý dữ liệu truyền thống như Apache Spark được thiết kế theo mô hình **batch-first**: xử lý dữ liệu theo lô. Spark Streaming chia stream thành các lô nhỏ (micro-batch) để xử lý. Điều này tạo ra **độ trễ cố hữu** (bằng thời gian của batch interval) và gây khó khăn khi xử lý event time (late data, out-of-order events).

Các hệ thống yêu cầu độ trễ cực thấp (milliseconds) như fraud detection, real-time analytics, high-frequency trading cần một framework xử lý **stream-first**: mỗi event được xử lý ngay lập tức khi đến mà không cần chờ gom thành lô.

## 💡 Giải pháp & Tư duy

**Apache Flink** là framework xử lý dữ liệu theo mô hình **true streaming** (stream-first). Mọi thứ trong Flink đều là stream; xử lý batch chỉ là một stream có điểm bắt đầu và kết thúc cố định. Không có micro-batch, mỗi event đi qua pipeline một cách độc lập. Flink cung cấp native state management, event time processing, và exact-once guarantees cực mạnh.

## 🔧 Công cụ / Khái niệm ra đời

**Kiến trúc Flink:**
- **JobManager (Master):** Nhận job từ client, biên dịch thành **JobGraph** (DAG), lên lịch phân bổ task cho các TaskManagers, và điều phối checkpoints.
- **TaskManager (Worker):** Chạy thực tế. Mỗi TaskManager chia tài nguyên thành các **Slots** (mỗi slot là một thread).
- **Parallelism:** Số lượng task chạy song song của một operator. Ví dụ parallelism = 4 → cần 4 slots để xử lý.

## 📌 Key Concepts

- **True Streaming vs Micro-batch:** Flink xử lý từng event ngay khi đến (milliseconds latency) thay vì gom thành batch nhỏ như Spark Structured Streaming (seconds latency).
- **Event Time & Watermarks:** Flink hỗ trợ xử lý dữ liệu dựa trên thời gian event thực sự xảy ra (Event Time) thay vì thời gian server nhận được (Processing Time). Watermark là cơ chế giúp Flink biết khi nào "cửa sổ thời gian" đã an toàn để đóng lại.
- **Stateful Processing:** Flink quản lý State (trạng thái) của pipeline (ví dụ: tổng tiền user đã chi tiêu). Flink tự quản lý việc lưu trữ state vào RAM hoặc disk (RocksDB).
- **Checkpointing:** Cơ chế snapshot định kỳ toàn bộ State và Kafka offset xuống S3/HDFS mà không làm dừng stream. Nếu lỗi xảy ra, Flink khôi phục từ Checkpoint và đảm bảo Exactly-Once processing.
- **DataStream API vs Flink SQL:** DataStream API (Java/Python) linh hoạt cho logic phức tạp. Flink SQL cho phép viết câu truy vấn SQL trực tiếp trên các luồng dữ liệu liên tục, tự động tối ưu hóa state và watermarks.

## 💻 Code Example

### Flink SQL — Query trên Stream (Kafka)

```sql
-- Khai báo Source (Kafka Topic)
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

-- Khai báo Sink (Output ra PostgreSQL)
CREATE TABLE order_counts (
    category    STRING,
    cnt         BIGINT,
    window_end  TIMESTAMP(3),
    PRIMARY KEY (category, window_end) NOT ENFORCED
) WITH (
    'connector' = 'jdbc',
    'url' = 'jdbc:postgresql://host/mydb'
);

-- Tính tổng số đơn mỗi category trong cửa sổ 1 phút
INSERT INTO order_counts
SELECT
    category,
    COUNT(*) AS cnt,
    TUMBLE_END(event_time, INTERVAL '1' MINUTE) AS window_end
FROM orders
GROUP BY category, TUMBLE(event_time, INTERVAL '1' MINUTE);
```

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"flink architecture jobmanager taskmanager slots"`
- `"flink true streaming vs spark micro batching"`
- `"flink checkpoint barrier mechanism"`
- Nguồn gợi ý: Apache Flink documentation, Ververica blog.

## 🔗 Related Notes

- [[kafka-overview]] — Kafka và Flink là "cặp bài trùng", Kafka cung cấp replayable event log cho Flink.
- [[flink-concepts]] — Chi tiết về Event time, Watermarks, Windowing và State.
- [[data-change-management]] — Flink xử lý CDC events từ Debezium.

## 🧠 Quiz

**Q1: Tại sao Flink có độ trễ (latency) thấp hơn Spark Structured Streaming?**

<details>
<summary>👁️ Xem đáp án</summary>

Vì Spark Structured Streaming sử dụng cơ chế Micro-batch: phải đợi gom đủ một lượng events trong khoảng thời gian nhất định (batch interval, thường tính bằng giây) mới xử lý. Flink sử dụng mô hình True Streaming: xử lý từng event riêng lẻ ngay lập tức khi chúng đến hệ thống (tính bằng milliseconds).

</details>

---

**Q2: JobManager và TaskManager trong Flink đóng vai trò gì?**

<details>
<summary>👁️ Xem đáp án</summary>

JobManager là Master node, có nhiệm vụ biên dịch code thành execution graph, lập lịch chạy task và điều phối Checkpoint. TaskManager là Worker node, thực thi trực tiếp các tác vụ xử lý data trên các Task Slots.

</details>

---
**Tags:** #data-engineering #processing #flink #streaming #concept #intermediate
