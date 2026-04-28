# Debezium (CDC Platform)

## ❓ Vấn đề Tool này giải quyết

Dù lý thuyết Log-based CDC là hoàn hảo, nhưng mỗi loại Database lại có một cơ chế ghi Log khác nhau: MySQL ghi `binlog`, PostgreSQL ghi `WAL`, Oracle ghi `Redo Log`, SQL Server ghi `Transaction Log`. Để đọc và hiểu được cấu trúc nhị phân của các file log này là cực kỳ khó khăn. Nếu các công ty tự code ứng dụng đọc Log cho từng loại DB, họ sẽ mất hàng năm trời và đối mặt với rủi ro chệch nhịp (data loss).

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

**Debezium** là một bộ kết nối (Connectors) mã nguồn mở, sinh ra để làm nhiệm vụ "dịch giả". Nó giải mã Transaction Log của mọi loại Database phổ biến trên thế giới và chuyển đổi chúng thành một định dạng chuẩn chung (JSON hoặc Avro) để đưa vào Message Broker.

Cơ chế hoạt động của Debezium:
1. **Initial Snapshot (Chụp ảnh ban đầu):** Khi mới cài đặt, Debezium sẽ khóa bảng (cực nhanh) hoặc dùng Consistent Read để quét toàn bộ dữ liệu hiện có trong Database, tạo ra nền tảng gốc.
2. **Streaming Mode:** Ngay sau Snapshot, Debezium giả vờ làm một máy "Slave/Replica" (Ví dụ với MySQL) để bắt đầu hứng dữ liệu `binlog` liên tục từ máy Master.
3. **Kafka Connect:** Bản thân Debezium không phải là một Server độc lập. Nó là một Plugin chạy TRÊN NỀN kiến trúc của **Kafka Connect**. Điều này giúp Debezium hưởng lợi toàn bộ khả năng mở rộng (Scale), chịu lỗi (Fault tolerance) và khả năng giữ vị trí con trỏ (Offset) của Kafka.

## 💻 Cú pháp / Code Examples

### Cấu trúc JSON của một Debezium Event

Khi có một thao tác sửa (UPDATE) trên DB, Debezium sẽ nhả ra 1 cục JSON cực kỳ chi tiết, chứa cả trạng thái trước (`before`) và trạng thái sau (`after`) khi sửa.

```json
{
  "op": "u",                           // op (operation): u = update, c = create, d = delete, r = read (snapshot)
  "ts_ms": 1713520001000,              // Thời gian sự kiện được gửi đi
  "before": {                          // Dữ liệu CŨ trước khi UPDATE
    "id": 1001,
    "status": "pending",
    "amount": 150.00
  },
  "after": {                           // Dữ liệu MỚI sau khi UPDATE
    "id": 1001,
    "status": "shipped",
    "amount": 150.00
  },
  "source": {                          // Metadata để audit (từ DB nào, file binlog số mấy)
    "db": "inventory",
    "table": "orders",
    "pos": 1234567                     // Vị trí con trỏ trong file Log
  }
}
```

Dựa vào cục JSON này, hệ thống phía sau (như Spark, Flink) sẽ quyết định lệnh `MERGE` cho phù hợp.

### Ví dụ cấu hình Debezium MySQL Connector

Bạn kích hoạt Debezium bằng cách gửi 1 file JSON chứa cấu hình vào API của Kafka Connect.

```json
{
  "name": "mysql-connector-orders",
  "config": {
    "connector.class": "io.debezium.connector.mysql.MySqlConnector",
    "database.hostname": "mysql-master-host",
    "database.port": "3306",
    "database.user": "debezium_user",
    "database.password": "dbz_pass",
    "database.server.id": "184055",            // Đóng giả làm Slave ID 184055
    "topic.prefix": "prod_db",                 // Tên Topic trên Kafka sẽ là prod_db.schema.table
    "database.include.list": "inventory"       // Chỉ theo dõi database tên là inventory
  }
}
```

## ⚠️ Gotchas & Common Mistakes

- **Exactly-Once vs At-Least-Once:** Debezium chỉ đảm bảo gửi tin nhắn **At-least-once** (Ít nhất một lần). Nếu mạng chập chờn, nó có thể gửi trùng 1 event thay đổi lên Kafka 2 lần. Do đó, hệ thống nhận dữ liệu (Consumer / Sink) bắt buộc phải được thiết kế dạng **Idempotent** (Upsert theo Primary Key, chạy lại 100 lần vẫn ra kết quả như 1 lần).
- **Rác file Log quá lớn:** Để Debezium hoạt động, bạn phải cấu hình Database giữ lại các file `binlog/WAL` lâu hơn (Retention Period). Nếu Debezium bị sập cuối tuần và thứ 2 bạn mới sửa, mà DB đã tự động xóa mất file log cũ, bạn sẽ bị mất dấu (Data Loss) và phải chạy lại Snapshot từ số 0.
- **Thảm họa Schema Evolution:** Nếu có ai đó vào Database chạy lệnh `ALTER TABLE DROP COLUMN`, Debezium sẽ tự động phát hiện và cập nhật Schema vào Schema Registry. Tuy nhiên nếu các hệ thống Consumer (Spark/Flink) không được code để thích ứng với sự thiếu hụt cột này, pipeline sẽ sập hàng loạt.

## 🔗 Related Notes

- [[data-change-management]] — Nắm rõ lý thuyết CDC trước khi hiểu vai trò của Debezium.
- [[kafka-overview]] — Debezium phụ thuộc 100% vào hạ tầng của Apache Kafka để lưu trữ và vận chuyển luồng sự kiện.
- [[kafka-internals]] — Cơ chế Offset của Kafka chính là thứ giúp Debezium nhớ được mình đã đọc file Log đến dòng nào để resume nếu bị cúp điện.

## 🧠 Quiz

**Q1: Tại sao trường `after` lại có giá trị `null` khi Debezium trả về một thao tác có `op = "d"`?**

<details>
<summary>👁️ Xem đáp án</summary>

Giá trị `op = "d"` mang ý nghĩa là thao tác DELETE (xóa dòng dữ liệu). Khi một dòng bị xóa khỏi Database, nó không còn hình hài hay dữ liệu mới nào nữa, nên trạng thái sau khi cập nhật (`after`) chắc chắn là `null`. Hệ thống chỉ trả về trường `before` chứa nội dung dòng dữ liệu đó trước khi nó bị xóa, để phục vụ cho mục đích Audit hoặc xóa tương ứng ở hệ thống Data Warehouse.

</details>

---

**Q2: Debezium Connector chạy ở đâu trong hệ thống? Nó là một server độc lập (Standalone) hay chạy bám vào ứng dụng khác? Ưu điểm của kiến trúc này là gì?**

<details>
<summary>👁️ Xem đáp án</summary>

Debezium KHÔNG PHẢI là một Server độc lập. Nó là một Plugin (.jar file) được gắn và chạy bên trong các máy tính của cụm **Kafka Connect Worker**. 
Ưu điểm: Kafka Connect sẽ lo toàn bộ việc chịu lỗi (Fault tolerance) và mở rộng. Nếu một máy Kafka Connect Worker bị sập, Kafka Connect tự động chuyển dịch Debezium Connector sang một máy Worker khác còn sống, đọc tiếp tục từ vị trí Offset (đã lưu trên Kafka Topic) mà không bị rớt nhịp.

</details>

---
**Tags:** #data-engineering #movement #cdc #debezium #kafka #tool #advanced
