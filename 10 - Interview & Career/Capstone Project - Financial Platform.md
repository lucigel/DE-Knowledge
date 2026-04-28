# Capstone Project: Modern Financial Data Platform

> [!IMPORTANT]
> Đây là project chuyển từ "học tool" sang "thiết kế production-like system". Mục tiêu là có một data platform nhỏ nhưng end-to-end và có thể giải thích trade-offs rõ ràng.

## 1) Mục tiêu kỹ thuật

- [ ] CDC pipeline bằng Debezium (low-impact ingestion)
- [ ] Stream processing bằng Flink (window + state)
- [ ] Storage theo modern table format (Iceberg/Delta)
- [ ] Query layer bằng Trino/Presto cho analytics
- [ ] Monitoring và data quality checks cơ bản

## 2) Kiến trúc gợi ý

### Ingestion: Debezium + Kafka
- Debezium đọc binlog/WAL, đẩy events vào Kafka topics
- Xử lý schema evolution và replay strategy

### Processing: Flink
- Deduplication + exactly-once semantics (theo scope thiết kế)
- Window aggregations cho KPI giao dịch

### Storage: Iceberg/Delta trên object storage
- ACID snapshots, schema evolution, compaction strategy

### Serving/BI: Trino + Superset
- Truy vấn ad-hoc và dashboard metrics

## 3) Roadmap triển khai

### Giai đoạn 1: Local infra
- Dựng Docker Compose (Kafka, Postgres, MinIO, Trino)

### Giai đoạn 2: CDC
- Tạo source table `transactions`
- Cấu hình Debezium connector và kiểm tra event flow

### Giai đoạn 3: Processing + Storage
- Viết Flink job đọc Kafka
- Sink vào Iceberg/Delta table partitioned

### Giai đoạn 4: Analytics
- Kết nối Trino catalog
- Xây dashboard trong Superset

## 4) Câu hỏi phỏng vấn thường gặp từ project này

1. Vì sao chọn CDC thay vì JDBC incremental polling?
2. Late data xử lý thế nào trong Flink windows?
3. Iceberg/Delta giải quyết gì mà Hive-style tables không làm tốt?
4. Làm sao phát hiện và xử lý backpressure trong pipeline?

---
**Tags:** #data-engineering #project #capstone #cdc #flink #lakehouse #intermediate
