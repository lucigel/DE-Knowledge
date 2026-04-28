---
tags:
  - trino
  - query-engine
  - analytics
  - sql
updated: 2026-04-19
prerequisite:
  - "[[Overview Presto]]"
related:
  - "[[HiveQL]]"
  - "[[Table Format]]"
  - "[[Overview dbt]]"
---

## Prerequisite
- [[Overview Presto]] — Trino và Presto cùng kiến trúc — đọc Presto trước để hiểu nền tảng

---

## 1. Lịch sử: Trino là gì và tại sao fork khỏi Presto?

2012: Facebook tạo Presto, open source năm 2013.

2019: Các creator gốc rời Facebook, tạo **PrestoSQL** như một community fork độc lập với roadmap khác Facebook.

2020: **PrestoSQL đổi tên thành Trino** để tránh confusion với Facebook's Presto.

Hiện tại:
- **Trino** (trino.io) — community-driven, nhiều contributors từ các công ty (Starburst, Confluent, Databricks...)
- **Presto** (prestodb.io) — tiếp tục phát triển bởi Meta/Facebook

**Khác nhau về roadmap:**
- Trino tập trung: performance, security, cloud-native deployment
- Presto (Meta): scale extreme (hyperscale), internal use cases

**Trong thực tế DE:** Trino phổ biến hơn ở startups/mid-size companies. Presto phổ biến hơn ở on-premise Hadoop environments. **AWS Athena v3 dùng Trino engine.**

---

## 2. Kiến trúc — Giống Presto, cải tiến thêm

Trino kế thừa toàn bộ kiến trúc Coordinator + Workers của Presto. Khác biệt chính là các cải tiến bên trong:

**Fault-tolerant execution (Trino 398+):**
```sql
SET SESSION fault_tolerant_execution_enabled = true;
```
Cho phép query lớn retry từng stage bị fail thay vì retry toàn bộ — quan trọng với queries chạy hàng giờ.

**Resource Groups** — kiểm soát resource allocation:
```json
{
  "rootGroups": [{
    "name": "analytics",
    "softMemoryLimit": "80%",
    "maxQueued": 100,
    "maxRunning": 50,
    "subGroups": [
      {"name": "bi_tools", "softMemoryLimit": "30%", "maxRunning": 20},
      {"name": "adhoc",    "softMemoryLimit": "50%", "maxRunning": 30}
    ]
  }]
}
```

---

## 3. Connectors — Tương tự Presto, nhiều hơn

```sql
-- Delta Lake connector
SELECT * FROM delta.default.orders WHERE year = 2026;

-- Iceberg connector
SELECT * FROM iceberg.analytics.events
WHERE event_date BETWEEN DATE '2026-04-01' AND DATE '2026-04-30';

-- Hive connector (backward compatible)
SELECT * FROM hive.raw.customers;

-- Query federation: kết hợp nhiều sources
SELECT t.*, h.raw_data
FROM iceberg.analytics.transactions t
JOIN hive.raw.enrichment_data h ON t.id = h.transaction_id;
```

**Trino với AWS:**
- **AWS Athena** dùng Trino engine — bạn có thể viết Trino SQL trực tiếp
- **Glue Data Catalog** đóng vai trò Hive Metastore trên AWS
- **S3** là storage backend

---

## 4. Trino CLI và JDBC

```bash
# Trino CLI
trino --server http://trino-coordinator:8080 \
      --catalog hive \
      --schema analytics

# Chạy query
trino> SELECT COUNT(*) FROM orders WHERE year = 2026;
```

```python
# Python + trino library
import trino

conn = trino.dbapi.connect(
    host='trino-coordinator',
    port=8080,
    user='analyst',
    catalog='hive',
    schema='analytics'
)

cursor = conn.cursor()
cursor.execute("SELECT category, SUM(amount) FROM orders GROUP BY 1")
rows = cursor.fetchall()
```

---

## 5. Trino với dbt

Trino có official dbt adapter — cho phép dbt models chạy trên Trino:

```yaml
# profiles.yml
my_project:
  target: dev
  outputs:
    dev:
      type: trino
      host: trino-coordinator
      port: 8080
      database: iceberg          # catalog
      schema: analytics
      http_scheme: http
```

```sql
-- dbt model chạy trên Trino (Iceberg materialization)
{{ config(
    materialized='incremental',
    incremental_strategy='merge',
    unique_key='order_id',
    file_format='parquet'
) }}

SELECT order_id, status, updated_at
FROM {{ source('raw', 'orders') }}
```

---

## 6. Trino vs Presto — Chọn cái nào?

| | Trino | Presto (Meta) |
|---|---|---|
| **Governance** | Community (Apache-like) | Meta-controlled |
| **Cloud** | Cloud-native, Kubernetes-friendly | Tốt hơn cho on-premise |
| **AWS Athena** | ✅ Athena dùng Trino | ❌ |
| **Fault tolerance** | ✅ Native (v398+) | ❌ Hạn chế |
| **Community** | Lớn hơn, nhiều connectors | Nhỏ hơn |
| **Khi dùng** | Cloud, startup, Kubernetes | Hadoop on-premise, Meta scale |

---

## Câu hỏi ôn tập

1. Trino và Presto có cùng kiến trúc không? Tại sao Trino được fork khỏi Presto?
2. AWS Athena dùng query engine nào? Điều này có nghĩa gì với người dùng Athena?
3. Fault-tolerant execution trong Trino giải quyết vấn đề gì? Khác gì với Presto?
4. Làm thế nào để dbt chạy trên Trino? Cần config gì?
5. Trong môi trường cloud (AWS), khi nào dùng Trino thay vì Spark?

---

## Related Topics

Prerequisite:
- [[Overview Presto]] — Trino kế thừa kiến trúc Presto, đọc Presto trước

Liên quan:
- [[HiveQL]] — Trino Hive connector dùng Hive Metastore
- [[Table Format]] — Trino có native support cho Delta Lake và Iceberg tables
- [[Overview dbt]] — dbt-trino adapter cho phép dbt models chạy trên Trino
