---
tags:
  - MOC
  - storage
  - data-engineering
updated: 2026-04-19
---

# Storage & File Formats

> **Mục tiêu**: Hiểu cách dữ liệu được lưu trữ vật lý, các format phổ biến, và chiến lược tối ưu truy vấn.

## Luồng học tập

```
Page in DBMS → File Format → Table Format → Indexes → Partitioning → Performance
```

---

## Physical Storage

Hiểu nền tảng lưu trữ vật lý (disk, memory, page):

- [[Page in DBMS]] — Cách DBMS tổ chức dữ liệu trên disk theo page
- [[Schema Evolution & Enforcement]]

---

## File Formats

Chọn đúng format cho đúng use case:

- [[File Format]] — So sánh Parquet, ORC, Avro, JSON, CSV
- [[Table Format]] — Delta Lake, Apache Iceberg, Apache Hudi

---

## Indexing & Partitioning

Tăng tốc truy vấn:

- [[Indexes and Indexing Strategy]] — B-Tree, Hash, Bitmap, Composite, Covering Index
- [[Partitioning Strategy]] — Range, Hash, List partitioning

---

## Data Warehousing

Traditional warehouse concepts:

- [[Hive]]

---

## Performance Concepts

- [[OPTIMIZE, ZORDER, VACCUM]]
    - Hive optimization
    - Lakehouse optimization

---

## Related Topics

Prerequisite:

- [[Foundations-MOC|Foundations]] — B-Tree & Hash Table là nền tảng để hiểu Indexing Strategy

Liên quan:

- [[Query-MOC|Query & Transform]] — Indexes và Partitioning ảnh hưởng trực tiếp đến tốc độ truy vấn
- [[Movement-MOC|Data Movement]] — Medallion Architecture (Bronze/Silver/Gold) sử dụng Table Format + Partitioning
- [[Data Change Management]] — CDC pipeline cần hiểu Table Format và File Format để hoạt động hiệu quả
- [[Overview Kafka]] — Kafka là nguồn ingestion chính, dữ liệu landing vào Storage layer

---