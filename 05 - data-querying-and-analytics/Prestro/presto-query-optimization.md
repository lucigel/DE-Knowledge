---
tags:
  - presto
  - trino
  - performance
  - optimization
updated: 2026-04-19
prerequisite:
  - "[[Overview Presto]]"
related:
  - "[[Overview Trino]]"
  - "[[Partitioning Strategy]]"
  - "[[File Format]]"
---

## Prerequisite
- [[Overview Presto]] — Cần hiểu MPP architecture trước khi tối ưu

---

## 1. EXPLAIN — Đọc Query Plan

`EXPLAIN` là công cụ đầu tiên cần dùng khi query chậm:

```sql
EXPLAIN SELECT category, SUM(amount)
FROM hive.analytics.orders
WHERE year = 2026 AND month = 4
GROUP BY category;
```

Output (simplified):
```
Fragment 2 [HASH]
    Output: category, sum
    Aggregate[keys=[category], calls=[sum(amount)]]
        RemoteSource[1]            ← nhận data từ Fragment 1 qua network

Fragment 1 [SOURCE]
    Output: category, amount
    ScanFilter[orders]
        filterPredicate: (year = 2026) AND (month = 4)
        layout: [year, month, category, amount]
        Estimates: {rows: 5000000}    ← optimizer estimate
```

**Đọc từ dưới lên:** Scan → Filter → Aggregate → Remote.

**EXPLAIN ANALYZE** — chạy thực sự và báo cáo runtime stats:
```sql
EXPLAIN ANALYZE SELECT ...;
-- Output thêm actual rows, actual time, CPU time per operator
-- Tìm operator nào chiếm nhiều time nhất → đó là bottleneck
```

---

## 2. Predicate Pushdown — Filter sớm nhất có thể

**Vấn đề:** Nếu filter không được push xuống connector, Presto phải đọc toàn bộ data rồi mới filter trong engine.

**Case 1 — Partition pruning (Hive connector):**
```sql
-- ✅ Partition filter → Hive connector chỉ đọc partition tương ứng
SELECT * FROM hive.analytics.orders WHERE year = 2026 AND month = 4;

-- ❌ Function trên partition column → bypass partition pruning
SELECT * FROM hive.analytics.orders WHERE MONTH(created_at) = 4;
-- Fix: thêm cột partition riêng (year, month) và dùng cột đó trong WHERE
```

**Case 2 — Column pruning (Parquet):**
```sql
-- ✅ Chỉ đọc 2 columns cần thiết từ Parquet file
SELECT category, amount FROM orders;

-- ❌ SELECT * đọc tất cả columns (Parquet columnar → lãng phí)
SELECT * FROM orders WHERE category = 'electronics';
```

**Case 3 — Row group filtering (Parquet statistics):**
Parquet lưu min/max stats per column per row group. Presto dùng để skip row groups không thỏa điều kiện:
```sql
-- Nếu row group 1 có amount: [100, 500], row group 2 có amount: [1000, 5000]
WHERE amount > 800
-- → Presto skip row group 1, chỉ đọc row group 2
```

---

## 3. JOIN Strategies — Presto chọn cái nào?

**Broadcast Join** (bảng nhỏ vào bảng lớn):
- Bảng nhỏ được broadcast (copy) tới tất cả workers
- Không cần shuffle bảng lớn
- Presto tự chọn khi một bảng đủ nhỏ để fit vào memory

```sql
-- Force broadcast join
SELECT /*+ broadcast(d) */ f.order_id, d.category_name
FROM fact_orders f
JOIN dim_categories d ON f.category_id = d.id;
```

**Hash Join** (bảng lớn vs bảng lớn):
- Build phase: bảng nhỏ hơn build hash table
- Probe phase: scan bảng lớn, lookup hash table
- Cần shuffle cả hai bảng theo JOIN key

**Cost-Based Optimizer (CBO):**
Presto/Trino có CBO — cần **table statistics** để chọn JOIN order tốt:

```sql
-- Collect statistics (Hive connector)
ANALYZE hive.analytics.orders;

-- Xem statistics
SHOW STATS FOR hive.analytics.orders;
```

Không có stats → optimizer dùng heuristics → có thể chọn sai JOIN order → chậm.

---

## 4. Memory Management

**Session memory limits:**
```sql
-- Max memory per query
SET SESSION query_max_memory = '10GB';
SET SESSION query_max_memory_per_node = '2GB';

-- Nếu vượt limit → query fail với "Query exceeded per-node memory limit"
```

**Spill to disk (Trino):**
```sql
-- Cho phép spill khi không đủ memory
SET SESSION spill_enabled = true;
-- Presto cũ không hỗ trợ tốt, Trino hỗ trợ tốt hơn
```

**Xác định memory hog:**
```sql
EXPLAIN ANALYZE SELECT ...;
-- Tìm operator có "peak memory" lớn nhất
-- Thường là: HashJoinOperator, HashAggregationOperator
```

---

## 5. Session Properties — Tune per query

```sql
-- Xem tất cả session properties
SHOW SESSION;

-- Parallel hash joins
SET SESSION join_distribution_type = 'PARTITIONED';  -- vs BROADCAST

-- Aggregation
SET SESSION hash_partition_count = 100;   -- số partitions cho GROUP BY

-- ORC/Parquet reader
SET SESSION hive.orc_bloom_filters_enabled = true;
SET SESSION hive.parquet_predicate_pushdown_enabled = true;

-- Connector-specific
SET SESSION hive.collect_column_statistics_on_write = true;
```

---

## 6. Common Anti-patterns và Fixes

**Anti-pattern 1: CROSS JOIN accidental**
```sql
-- SAI: bỏ quên ON condition → Cartesian product
SELECT * FROM orders, customers;  -- N × M rows!

-- FIX:
SELECT * FROM orders JOIN customers ON orders.customer_id = customers.id;
```

**Anti-pattern 2: Không dùng partition columns**
```sql
-- SAI: scan toàn bộ table
SELECT * FROM orders WHERE status = 'shipped';

-- FIX: thêm partition filter
SELECT * FROM orders WHERE year = 2026 AND month = 4 AND status = 'shipped';
```

**Anti-pattern 3: SELECT * trên bảng lớn**
```sql
-- SAI: đọc tất cả columns (lãng phí với Parquet)
SELECT * FROM large_table;

-- FIX: chỉ lấy columns cần thiết
SELECT id, category, amount FROM large_table;
```

**Anti-pattern 4: ORDER BY không có LIMIT trên bảng lớn**
```sql
-- SAI: sort toàn bộ table rồi mới lấy top 10
SELECT * FROM orders ORDER BY amount DESC;

-- FIX:
SELECT * FROM orders ORDER BY amount DESC LIMIT 100;
```

**Anti-pattern 5: OR thay vì IN**
```sql
-- Chậm hơn (đặc biệt nhiều values)
WHERE status = 'pending' OR status = 'shipped' OR status = 'processing'

-- Nhanh hơn
WHERE status IN ('pending', 'shipped', 'processing')
```

---

## 7. Query Profiling Workflow

```
1. Chạy query → chậm
2. EXPLAIN → xem query plan, tìm điều bất thường
   - Estimate rows rất khác thực tế? → thiếu statistics → ANALYZE table
   - Không thấy partition filter? → predicates không được push down
   - Broadcast join bảng lớn? → thêm hint hoặc collect stats

3. EXPLAIN ANALYZE → xem actual stats
   - Operator nào chiếm nhiều CPU/memory nhất?
   - Input rows >> Output rows → filter không hiệu quả?

4. Điều chỉnh:
   - Thêm partition columns vào WHERE
   - Collect table statistics
   - Điều chỉnh session properties
   - Rewrite query để tránh anti-patterns
```

---

## Câu hỏi ôn tập

1. `EXPLAIN` và `EXPLAIN ANALYZE` khác nhau thế nào? Khi nào dùng cái nào?
2. Tại sao `WHERE MONTH(created_at) = 4` không push xuống Hive connector được? Cách fix?
3. Broadcast Join và Hash Join khác nhau thế nào? Presto quyết định dùng cái nào dựa trên gì?
4. Tại sao `SELECT *` kém hiệu quả với Parquet? Giải thích qua column pruning.
5. Nếu query bị fail với "Query exceeded memory limit", có những cách nào để fix?

---

## Related Topics

Prerequisite:
- [[Overview Presto]] — Kiến trúc cơ bản
- [[File Format]] — Parquet row groups, column pruning, bloom filters
- [[Partitioning Strategy]] — Partition pruning qua Hive connector
