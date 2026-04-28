# Debezium — CDC Platform

## ❓ Vấn đề Tool này giải quyết

CDC ở mức khái niệm là một chuyện, nhưng triển khai nó trong production lại là chuyện khác. Polling bằng `updated_at` dễ bỏ sót delete, trigger làm tăng load lên database, còn việc tự viết tool đọc transaction log là cực kỳ phức tạp và rủi ro.

Cần một nền tảng có thể đọc transaction log chuẩn hóa, phát change events đáng tin cậy, và tích hợp tốt với streaming ecosystem.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

Debezium là nền tảng **log-based CDC** thường chạy cùng Kafka Connect.

### 1. Đọc transaction log

Debezium không query từng bảng để tìm thay đổi. Nó đọc trực tiếp transaction log của database:

- MySQL binlog
- PostgreSQL WAL
- SQL Server transaction log
- Oracle redo logs

Nhờ đó nó bắt được insert, update, delete theo đúng thứ tự commit.

### 2. Chạy như connector trong Kafka Connect

Debezium connector thường không chạy standalone. Nó chạy trong Kafka Connect ecosystem, giúp:

- scale bằng workers
- lưu offsets bền vững
- restart/resume dễ hơn
- tích hợp sink/source connectors downstream

### 3. Change events

Mỗi thay đổi được phát thành event với các trường quan trọng như:

- `before`
- `after`
- `op`
- `source`
- `ts_ms`

Điều này giúp downstream systems biết cần update state ra sao.

### 4. Initial snapshot + streaming

Khi mới connect, Debezium thường cần bootstrap state hiện tại của bảng bằng **snapshot**, sau đó mới chuyển sang đọc stream thay đổi mới từ log position đã ghi nhận.

### 5. Why Debezium matters

Điểm mạnh của Debezium là biến transaction log thành stream events chuẩn hóa, để downstream có thể dùng Kafka, Flink, Spark, lakehouse merge logic hoặc search indexing theo cùng một pattern.

## 💻 Cú pháp / Code Examples

```json
{
  "name": "mysql-orders-cdc",
  "config": {
    "connector.class": "io.debezium.connector.mysql.MySqlConnector",
    "database.hostname": "mysql",
    "database.port": "3306",
    "database.user": "debezium",
    "database.password": "dbz",
    "database.server.id": "184054",
    "database.server.name": "mysql-prod",
    "database.include.list": "inventory",
    "table.include.list": "inventory.orders",
    "topic.prefix": "mysql-prod"
  }
}
```

```json
{
  "before": {
    "id": 1001,
    "status": "pending"
  },
  "after": {
    "id": 1001,
    "status": "shipped"
  },
  "op": "u",
  "source": {
    "db": "inventory",
    "table": "orders"
  },
  "ts_ms": 1713520001000
}
```

```text
Database log -> Debezium connector -> Kafka topic -> Consumers -> Lakehouse/Search/Serving DB
```

## ⚠️ Gotchas & Common Mistakes

- **Không hiểu snapshot behavior**: lần đầu bootstrap có thể rất nặng nếu bảng lớn.
- **Schema changes không được quản lý kỹ**: downstream consumers dễ vỡ khi source schema đổi.
- **Delete semantics bị hiểu sai**: delete event cần xử lý rõ ở sink, nếu không downstream state sẽ drift.
- **Xem Debezium như magic replication tool**: nó chỉ là source CDC layer; merge logic và serving semantics vẫn là trách nhiệm downstream.
- **Không thiết kế topic/key hợp lý**: ordering và partitioning trong Kafka rất quan trọng cho correctness.

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"debezium architecture kafka connect cdc"`
- `"debezium snapshot and streaming flow"`
- `"debezium change event structure before after op"`
- Nguồn gợi ý: Debezium docs, Kafka Connect docs

## 🔗 Related Notes

- [[data-change-management]] — nền tảng khái niệm trước khi đi vào Debezium cụ thể.
- [[kafka-overview]] — Debezium rất hay dùng Kafka làm event transport layer.
- [[flink-overview]] — Flink thường tiêu thụ Debezium events cho streaming transforms.
- [[table-formats]] — CDC events từ Debezium thường được merge vào Delta/Iceberg tables ở downstream.

## 🧠 Quiz

**Q1: Debezium khác polling CDC ở điểm cốt lõi nào?**
<details>
<summary>👁️ Xem đáp án</summary>
Debezium đọc transaction log trực tiếp thay vì query bảng định kỳ. Điều này giúp bắt thay đổi chính xác hơn, giữ ordering tốt hơn và ít gây load lên source tables hơn.
</details>

**Q2: Vì sao Debezium thường đi cùng Kafka Connect?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì Kafka Connect cung cấp runtime để chạy connectors, quản lý offsets, scaling, restart và tích hợp tốt với toàn bộ streaming ecosystem xung quanh Kafka.
</details>

**Q3: Snapshot trong Debezium dùng để làm gì?**
<details>
<summary>👁️ Xem đáp án</summary>
Nó dùng để bootstrap trạng thái hiện tại của dữ liệu trước khi hệ thống chuyển sang bắt các thay đổi mới từ transaction log.
</details>

---
**Tags:** #data-engineering #debezium #cdc #kafka #tool #intermediate
