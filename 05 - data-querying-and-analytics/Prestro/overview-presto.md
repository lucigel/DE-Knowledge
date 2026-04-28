---
tags:
  - presto
  - query-engine
  - analytics
  - sql
updated: 2026-04-19
prerequisite:
  - "[[SQL Fundamentals]]"
  - "[[File Format]]"
related:
  - "[[Overview Trino]]"
  - "[[HiveQL]]"
  - "[[Table Format]]"
  - "[[Partitioning Strategy]]"
---

## Prerequisite
- [[SQL Fundamentals]] — Presto dùng SQL tiêu chuẩn ANSI, cần SQL tốt
- [[File Format]] — Presto đọc Parquet, ORC, Avro trực tiếp từ S3/HDFS

---

## 1. Presto là gì và tại sao Facebook tạo ra nó?

Facebook xây dựng Presto vào 2012 để giải quyết một vấn đề cụ thể: họ có **petabytes data trên HDFS** nhưng Hive MapReduce quá chậm cho interactive analytics — một query đơn giản mất hàng giờ. Analysts cần kết quả trong **giây, không phải giờ**.

**Vấn đề Hive MapReduce:**
- Ghi intermediate results ra disk giữa mỗi MapReduce stage
- Overhead startup của job cao
- Không tối ưu cho small-medium queries

**Presto giải quyết bằng:**
- **In-memory processing** — không ghi ra disk giữa các stages
- **Pipeline execution** — data chảy trực tiếp từ operator này sang operator khác trong memory
- **MPP architecture** — query được chia nhỏ và chạy song song trên nhiều workers

Presto **không lưu data** — nó là pure query engine. Data vẫn nằm ở S3/HDFS/PostgreSQL/... Presto chỉ đọc, tính toán trong memory, trả kết quả.

---

## 2. Kiến trúc — Coordinator + Workers

```
Client (CLI/JDBC/BI Tool)
    ↓ SQL query
Coordinator (1 node)
  - Parse SQL → logical plan
  - Optimize (cost-based optimizer)
  - Tạo execution plan: chia thành Stages
  - Phân phối tasks cho Workers
    ↓ tasks
Workers (N nodes)
  - Thực thi tasks song song
  - Đọc data từ connectors (S3, HDFS, PostgreSQL...)
  - Trao đổi intermediate data qua network (shuffle)
  - Gửi kết quả về Coordinator → Client
```

**Stages và Tasks:**
- Query được chia thành nhiều **Stage** (tương ứng với các bước trong query plan)
- Mỗi Stage được chia thành nhiều **Task**, mỗi Task chạy trên một Worker
- Tasks trong cùng Stage chạy **song song** — đây là MPP

**Ví dụ:** Query GROUP BY trên bảng 1TB:
1. **Stage 1 (Scan):** 100 workers mỗi worker đọc 10GB từ S3 song song
2. **Stage 2 (Partial Aggregate):** Mỗi worker tính partial aggregate cho data nó đọc
3. **Shuffle:** Redistribute data theo GROUP BY key (cùng key → cùng worker)
4. **Stage 3 (Final Aggregate):** Tính aggregate cuối cùng, merge kết quả

---

## 3. Connectors — Query Federation

Đây là tính năng đặc biệt nhất của Presto. **Connectors** cho phép Presto query nhiều data sources khác nhau trong **một câu SQL**:

```sql
-- Query kết hợp data từ Hive (S3) + PostgreSQL (operational DB)
SELECT
    h.user_id,
    h.total_orders,    -- từ Hive table trên S3
    p.email,           -- từ PostgreSQL
    p.signup_date
FROM hive.analytics.user_orders h      -- prefix: catalog.schema.table
JOIN postgresql.public.users p
    ON h.user_id = p.id
WHERE h.total_orders > 100;
```

**Các connectors phổ biến:**
- `hive` — Hive Metastore + HDFS/S3 (Parquet, ORC, CSV...)
- `delta` — Delta Lake tables
- `iceberg` — Apache Iceberg tables
- `postgresql`, `mysql`, `oracle` — OLTP databases
- `kafka` — Kafka topics
- `elasticsearch` — Elasticsearch indexes
- `tpch`, `tpcds` — Benchmark datasets built-in

**Coordinator đẩy filter xuống connector (predicate pushdown):**
```sql
WHERE year = 2026 AND month = 4
-- Hive connector chỉ đọc partition year=2026/month=4
-- Parquet connector chỉ đọc row groups cần thiết (column pruning)
```

---

## 4. Query Execution — Tại sao nhanh hơn Hive?

**Pipeline Execution (không ghi ra disk):**
```
Hive:    [Scan → write disk] → [shuffle → write disk] → [aggregate → write disk]
Presto:  [Scan] → [shuffle in-memory] → [aggregate] → kết quả
```

Presto giữ tất cả intermediate data trong JVM heap memory. Chỉ khi memory không đủ mới spill ra disk.

**Vectorized execution (trên một số backends):**
- Xử lý data theo columns thay vì rows
- Tận dụng CPU SIMD instructions
- Đặc biệt hiệu quả với Parquet (columnar format)

**Cost-Based Optimizer:**
- Presto analyze table statistics để chọn JOIN order tối ưu
- Tự động chọn Broadcast Join (bảng nhỏ) vs Hash Join (bảng lớn)

---

## 5. Presto vs Spark — Khi nào dùng cái nào?

| | Presto/Trino | Spark |
|---|---|---|
| **Thiết kế cho** | Interactive queries (giây) | Batch processing (phút-giờ) |
| **Xử lý** | In-memory, pipeline | RDD/DataFrame, lazy evaluation |
| **Memory** | Giới hạn RAM cluster | Spill ra disk tốt hơn |
| **Khi dùng** | Ad-hoc SQL, BI tools | ETL, ML, long-running jobs |
| **Fault tolerance** | Query fail → retry toàn bộ | Checkpoint, restart từng stage |

**Rule of thumb:** Analysts query → Presto. Engineers transform → Spark/dbt.

---

## Câu hỏi ôn tập

1. Tại sao Presto nhanh hơn Hive MapReduce cho interactive queries? Giải thích in-memory pipeline execution.
2. Coordinator và Worker có nhiệm vụ gì trong Presto? Query được chia thành Stage như thế nào?
3. Query Federation là gì? Cho ví dụ JOIN data từ hai sources khác nhau.
4. Predicate pushdown trong Presto connector hoạt động như thế nào? Tại sao nó quan trọng?
5. Khi nào dùng Presto thay vì Spark? Giới hạn của Presto là gì?

---

## Related Topics

Prerequisite:
- [[SQL Fundamentals]] — Presto dùng SQL ANSI standard
- [[File Format]] — Presto đọc Parquet/ORC — hiểu columnar format giúp hiểu tại sao nhanh

Liên quan:
- [[Overview Trino]] — Trino là fork của Presto, cải tiến nhiều hơn — so sánh và khi nào dùng cái nào
- [[HiveQL]] — Hive connector dùng Hive Metastore, cùng table definitions
- [[Table Format]] — Presto có native connectors cho Delta Lake và Iceberg
- [[Partitioning Strategy]] — Partition pruning qua Presto connector
