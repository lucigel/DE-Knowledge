# Data Movement & Architecture

> Phần `07` tập trung vào cách dữ liệu thay đổi được phát hiện, vận chuyển và áp dụng xuống downstream systems, đặc biệt trong các pipeline CDC và event-driven data movement.

## Luồng học nên đi

```text
data-change-management
→ debezium-cdc-platform
```

## Core Concepts

- [[data-change-management]] — hiểu vì sao CDC ra đời, các chiến lược change capture và cách apply changes xuống downstream.

## Tool Notes

- [[debezium-cdc-platform]] — implementation tiêu biểu cho log-based CDC trong modern data stack.

## Học cùng phần khác

- [[storage-moc|Storage & Formats]] — CDC thường đổ dữ liệu vào Parquet, Delta Lake hoặc Iceberg.
- [[kafka-overview]] — Kafka rất hay đóng vai trò transport/event bus cho CDC events.
- [[orchestration-moc|Orchestration]] — Airflow/dbt thường điều phối hoặc tiêu thụ downstream processing của CDC.
- [[table-formats]] — merge/upsert semantics ở downstream gắn chặt với modern table formats.

---
**Tags:** #data-engineering #cdc #data-movement #moc #intermediate
