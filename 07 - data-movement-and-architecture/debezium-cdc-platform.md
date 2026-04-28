---
tags:
  - tool
  - cdc
  - streaming
  - debezium
updated: 2026-04-19
prerequisite:
  - "[[Data Change Management]]"
related:
  - "[[Overview Kafka]]"
  - "[[Table Format]]"
  - "[[File Format]]"
  - "[[Indexes and Indexing Strategy]]"
---

## Prerequisite
- [[Data Change Management]] — Cần hiểu khái niệm CDC, SCD, và log-based CDC trước khi học cơ chế cụ thể của Debezium

---

## 1. Tại sao Debezium ra đời?

Trước Debezium, có hai cách phổ biến để đồng bộ dữ liệu từ database sang hệ thống khác:

**Polling (High-watermark):** Job chạy định kỳ, query `SELECT * FROM orders WHERE updated_at > last_sync_time`. Vấn đề: độ trễ cao (batch interval = độ trễ tối thiểu), dễ bỏ sót thay đổi nếu cột `updated_at` không được cập nhật đúng, và không bắt được `DELETE`.

**Trigger-based:** Gắn trigger vào bảng, mỗi lần INSERT/UPDATE/DELETE thì ghi vào bảng log trung gian. Vấn đề: trigger tăng load trực tiếp lên production database — mỗi ghi dữ liệu phải chạy thêm trigger, chậm hệ thống, khó maintain.

Debezium giải quyết cả hai vấn đề bằng cách đọc **transaction log** — thứ database đã viết sẵn cho mục đích crash recovery. Debezium không động vào bảng dữ liệu, không thêm trigger, không tăng load. Nó chỉ đọc log và phát lại các thay đổi như một subscriber.

---

## 2. Transaction Log là gì và tại sao có thể đọc được?

Mọi database hiện đại đều viết **Write-Ahead Log (WAL)** hoặc **transaction log** trước khi thực sự thay đổi data — đây là cơ chế đảm bảo durability trong ACID. Nếu database crash, nó dùng log này để phục hồi.

Mỗi loại database có tên riêng cho log này:
- **MySQL/MariaDB:** Binary Log (binlog)
- **PostgreSQL:** Write-Ahead Log (WAL)
- **SQL Server:** Transaction Log
- **Oracle:** Redo Log

Log này ghi đầy đủ mọi thay đổi: INSERT row nào, UPDATE column nào từ giá trị gì sang giá trị gì, DELETE row nào — theo đúng thứ tự thực hiện. Đây chính xác là thông tin mà một CDC tool cần.

Debezium đăng ký vào log với vai trò **replica** — giống như một MySQL slave, nó nhận log stream từ master. Database không phân biệt Debezium với một replica thực sự.

---

## 3. Kiến trúc Debezium hoạt động như thế nào?

```
Database (MySQL/PG/...)
    ↓  transaction log (binlog / WAL / ...)
Debezium Connector  ←→  Kafka Connect Worker
    ↓  change events (JSON/Avro)
Kafka Topic  (một topic per table)
    ↓
Consumers (Spark, Flink, Sink Connectors, microservices...)
    ↓
Destination (Data Lake, Elasticsearch, another DB, ...)
```

**Debezium Connector** là Kafka Connect plugin. Nó chạy bên trong Kafka Connect worker, không phải standalone server. Điều này có nghĩa:
- Scaling được quản lý bởi Kafka Connect (thêm worker = tăng throughput)
- Offset (vị trí đọc trong log) được lưu trong Kafka — restart không mất vị trí
- Fault tolerance tự động — nếu connector crash, worker khác sẽ pick up từ offset đã lưu

Mỗi bảng được map sang một **Kafka topic** có format `<serverName>.<database>.<table>`, ví dụ: `mysql-prod.inventory.orders`.

---

## 4. Cấu trúc một Change Event

Khi Debezium đọc một thay đổi từ log, nó phát ra JSON event với cấu trúc:

```json
{
  "before": {
    "id": 1001,
    "status": "pending",
    "amount": 150.00
  },
  "after": {
    "id": 1001,
    "status": "shipped",
    "amount": 150.00
  },
  "source": {
    "db": "inventory",
    "table": "orders",
    "ts_ms": 1713520000000,
    "pos": 1234567
  },
  "op": "u",
  "ts_ms": 1713520001000
}
```

**Trường `op`** là quan trọng nhất:
- `c` (create) — INSERT mới
- `u` (update) — UPDATE
- `d` (delete) — DELETE. `after` sẽ là `null`, chỉ có `before`
- `r` (read) — snapshot (xem mục 5)

**Trường `before`/`after`** chứa trạng thái trước và sau của row. Consumer dùng hai trường này để biết cần làm gì với destination.

**Trường `source.pos`** là offset trong transaction log — dùng để resume từ đúng vị trí sau khi restart.

---

## 5. Initial Snapshot — Bắt đầu từ đâu?

Khi connector lần đầu kết nối, database đã có sẵn dữ liệu cũ. Debezium xử lý bằng **snapshot**:

1. Debezium acquire `GLOBAL READ LOCK` hoặc dùng consistent read để lấy snapshot nhất quán
2. Đọc toàn bộ dữ liệu hiện tại trong các bảng được configure
3. Phát ra event với `op: r` (read) cho từng row
4. Ghi lại vị trí log tại thời điểm snapshot
5. Sau khi snapshot xong, chuyển sang streaming mode — đọc log từ vị trí đã ghi

Nhờ đó, consumer nhận được: toàn bộ trạng thái ban đầu (snapshot) + mọi thay đổi tiếp theo (streaming) — không bỏ sót thay đổi nào trong khoảng giữa.

---

## 6. Exactly-Once và Ordering Guarantee

**Kafka delivery:** Debezium chỉ đảm bảo **at-least-once** — trong trường hợp connector restart, có thể phát lại một số event trùng lặp. Consumer phải xử lý idempotent.

**Ordering trong một partition:** Debezium map mỗi bảng sang một topic, và các row cùng bảng được gửi theo đúng thứ tự commit trong database. Nếu consumer cần order per-row, dùng `key` = primary key để Kafka route cùng key vào cùng partition.

**Transactions spanning nhiều bảng:** Debezium phát event từng bảng riêng biệt. Nếu cần atomicity across tables ở consumer side (ví dụ `orders` và `order_items` cập nhật cùng transaction), dùng **Transaction Metadata** — Debezium có thể phát `BEGIN` / `END` events kèm theo `transaction_id` để consumer tự group lại.

---

## 7. Ứng dụng thực tế trong Data Engineering

**CDC pipeline vào Data Lakehouse:**

```
MySQL (production)
  → Debezium (đọc binlog)
  → Kafka topic: mysql.inventory.orders
  → Spark Structured Streaming hoặc Flink
  → MERGE INTO Delta Lake / Iceberg table
```

Consumer đọc event, dựa vào `op`:
- `c` hoặc `u` → MERGE (upsert theo primary key)
- `d` → DELETE hoặc soft-delete (đặt `is_deleted = true`)

**Schema Evolution:** Khi MySQL ALTER TABLE thêm column, Debezium tự detect từ binlog và cập nhật Avro schema trong Schema Registry. Consumer nhận schema mới tự động — không cần restart pipeline.

---

## Câu hỏi ôn tập

1. Tại sao log-based CDC (Debezium) ít tốn tài nguyên hơn polling-based CDC? Cơ chế nào giúp điều này?
2. Giải thích 4 giá trị của trường `op` trong Debezium change event. Tại sao cần phân biệt `c` và `r`?
3. Initial snapshot trong Debezium hoạt động như thế nào? Tại sao cần acquire lock lúc snapshot?
4. Debezium không đảm bảo exactly-once. Consumer phải thiết kế như thế nào để xử lý duplicate events?
5. Nếu một MySQL transaction UPDATE cả `orders` và `order_items`, Debezium phát event theo thứ tự nào? Làm thế nào để consumer biết hai event này thuộc cùng transaction?

---

## Related Topics

Prerequisite:
- [[Data Change Management]] — Tổng quan về CDC methods (log-based vs trigger vs polling), SCD Type 1/2, và chiến lược xử lý thay đổi

Liên quan:
- [[Overview Kafka]] — Debezium chạy trên Kafka Connect, events đi vào Kafka topics — cần hiểu Kafka để vận hành pipeline
- [[Table Format]] — Events từ Debezium thường được apply vào Delta Lake / Iceberg qua MERGE INTO (upsert)
- [[File Format]] — Debezium serialize events dưới dạng **Avro** (với Schema Registry) hoặc JSON
- [[Indexes and Indexing Strategy]] — Bảng đích cần index trên primary key để MERGE/UPSERT hiệu quả
