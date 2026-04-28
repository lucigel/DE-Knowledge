---
tags:
  - moc
  - analytics
  - query-engine
  - search
updated: 2026-04-19
---

# Data Querying & Analytics

Tầng **truy vấn và phân tích** — các query engines và search systems cho phép khám phá data ở quy mô lớn.

---

## Các note trong module này

### Query Engines (SQL on Data Lake)

- [[Prestro/Overview Presto|Overview Presto]] — MPP architecture, connectors, query federation, tại sao nhanh hơn Hive MapReduce
    - [[Prestro/Presto Query Optimization|Presto Query Optimization]] — EXPLAIN, predicate pushdown, JOIN strategies, memory management, anti-patterns
- [[Trino/Overview Trino|Overview Trino]] — Fork của Presto, fault-tolerant execution, AWS Athena, dbt integration

### Search & Analytics

- [[elasticsearch/Overview Elasticsearch|Overview Elasticsearch]] — Inverted index, full-text search, aggregations, DE pipeline use cases
    - [[elasticsearch/Elasticsearch Mapping & Analyzers|Elasticsearch Mapping & Analyzers]] — Field types, custom analyzers, ILM, bulk indexing, reindex
    - [[elasticsearch/Elasticsearch Query DSL|Elasticsearch Query DSL]] — Bool query, leaf queries, aggregations, deep pagination, highlighting

---

## Learning Flow

```
Overview Presto
    ↓
Overview Trino          ← Athena = Trino
    ↓
Overview Elasticsearch  ← khác hoàn toàn (search, không phải SQL analytics)
```

**Presto vs Trino:** Đọc Presto trước (nền tảng), Trino là evolution.
**Elasticsearch:** Hoàn toàn độc lập — học khi cần full-text search hoặc log analytics.

---

## Vị trí trong Data Stack

```
Storage (S3/HDFS + Parquet)
    ↓
Transform (dbt on Trino)
    ↓
Query (Presto/Trino → BI users, Elasticsearch → search users)
    ↓
Visualization (Superset, Grafana, Kibana)
```

---

## So sánh nhanh

| Tool | Use case | Query | Latency |
|---|---|---|---|
| Presto | SQL analytics on Data Lake | SQL | Giây |
| Trino | SQL analytics (cloud-native) | SQL | Giây |
| Elasticsearch | Full-text search, log analytics | KQL/Query DSL | Milliseconds |
| Hive | Batch ETL | HiveQL | Phút |
| Spark SQL | Batch + streaming | SQL | Phút |

---

## Related Topics

Prerequisite:
- [[Storage-MOC|Storage & Formats]] — Presto/Trino đọc Parquet, ORC từ Data Lake
- [[Query-MOC|Processing & Transformation]] — SQL skills cần thiết

Building on this:
- [[Monitoring-MOC|Monitoring & Visualization]] — Kibana visualize Elasticsearch, Superset visualize Presto/Trino results

---
