---
tags:
  - moc
  - sql
  - data-processing
  - transformation
updated: 2026-04-19
---

# Data Processing & Transformation

Tầng xử lý và biến đổi data — từ raw data sang analytics-ready tables.

---

## Learning Path

### 1. SQL Foundation (bắt đầu ở đây)

- [[SQL Fundamentals]] — Execution model, JOIN mechanics, aggregations, indexes ảnh hưởng query
- [[Advanced SQL Technique]] — CTE (đệ quy), Window Functions, Subqueries

### 2. Transformation at Scale

- [[Overview dbt|Overview dbt]] — ELT transformation layer, models, ref(), DAG, tests
- [[DBT Materialization|DBT Materialization]] — view/table/incremental/ephemeral, merge strategy

### 3. Stream Processing

- [[Flink/Overview Flink|Overview Flink]] — Stream-first architecture, DataStream API, Flink SQL
- [[Flink/Flink Concepts|Flink Concepts]] — Watermarks, tumbling/sliding/session windows, keyed state, checkpointing

### 4. Query Engines

- [[Hive/HiveQL|HiveQL]] — Query on Data Lake, external vs managed tables, partition management
- [[zeppelin/Apache Zeppelin|Apache Zeppelin]] — Interactive notebook cho Spark/Hive/Flink

---

## Recommended Order

```
SQL Fundamentals
    ↓
Advanced SQL Technique
    ↓              ↓
Overview dbt    Overview Flink
    ↓              ↓
dbt Materialization   Flink Concepts
    ↓
HiveQL (optional — nếu làm Hadoop/legacy systems)
```

---

## Related Topics

Prerequisite:
- [[Storage-MOC|Storage & Formats]] — Indexes, Page, File Format ảnh hưởng query performance
- [[Foundations-MOC|Foundations]] — B-Tree & Hash Table, nền tảng cho SQL query mechanics

Building on this:
- [[Movement-MOC|Data Movement]] — dbt incremental + CDC pipeline kết hợp với nhau
- [[Orchestration-MOC|Orchestration]] — Airflow/dbt orchestrate transformation jobs

---