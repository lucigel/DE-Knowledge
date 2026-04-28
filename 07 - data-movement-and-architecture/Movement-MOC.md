---
tags:
  - moc
  - data-movement
  - cdc
updated: 2026-04-19
---

# Data Movement & Architecture

Tầng xử lý **luồng thay đổi dữ liệu** giữa các hệ thống — từ source đến destination, giữ toàn bộ lịch sử thay đổi.

---

## Các note trong module này

### Change Data Capture (CDC)
- [[Data Change Management]] — Tổng quan đầy đủ: log-based CDC, trigger CDC, polling, SCD Type 1/2, Incremental Processing, kiến trúc CDC + Lakehouse
- [[Debezium - CDC Platform]] — Cơ chế log-based CDC cụ thể: cách đọc binlog/WAL, cấu trúc change event (before/after/op), snapshot, exactly-once

---

## Learning Flow

```
Data Change Management  →  Debezium - CDC Platform
(CDC concepts & patterns)   (concrete implementation)
```

**Đọc theo thứ tự:**
1. [[Data Change Management]] — hiểu tại sao cần CDC, các phương pháp, SCD
2. [[Debezium - CDC Platform]] — hiểu Debezium hoạt động cụ thể như thế nào

---

## Related Topics

Prerequisite:
- [[Storage-MOC|Storage & Formats]] — Data đích của CDC pipeline thường là Delta Lake / Iceberg ([[Table Format]])

Integration:
- [[Ingestion-MOC|Ingestion]] — Kafka là transport layer cho CDC events ([[Overview Kafka]])
- [[Orchestration-MOC|Orchestration]] — Airflow/dbt orchestrate các CDC pipeline

---