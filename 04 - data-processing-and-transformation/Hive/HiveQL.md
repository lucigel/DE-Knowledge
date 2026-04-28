---
tags:
  - hive
  - sql
  - hiveql
  - query
updated: 2026-04-19
prerequisite:
  - "[[SQL Fundamentals]]"
  - "[[Table Format]]"
related:
  - "[[Partitioning Strategy]]"
  - "[[File Format]]"
---

## Prerequisite
- [[SQL Fundamentals]] — HiveQL cú pháp giống SQL, cần nền SQL trước
- [[Table Format]] — Section 1 giải thích Hive table format và tại sao Hive tồn tại

---

## 1. HiveQL — SQL trên Hadoop

HiveQL là ngôn ngữ query của Apache Hive — cho phép viết câu lệnh SQL-like để query data trên HDFS/S3. Về cú pháp, HiveQL rất giống SQL tiêu chuẩn nhưng có một số điểm khác biệt quan trọng.

**Cú pháp cơ bản giống SQL:**
```sql
SELECT category, SUM(amount) AS total
FROM orders
WHERE status = 'completed'
GROUP BY category
HAVING SUM(amount) > 10000
ORDER BY total DESC
LIMIT 100;
```

**Nhưng Hive không phải database OLTP:**
- Không có PRIMARY KEY enforcement
- UPDATE và DELETE rất chậm (phải rewrite file)
- Tối ưu cho **read-heavy, batch analytics**
- Query thường chạy hàng phút thay vì milli-giây

---

## 2. Tạo bảng với Partition

Đây là tính năng quan trọng nhất của Hive — partition theo column để tránh full scan:

```sql
-- Tạo bảng partition theo year và month
CREATE TABLE orders (
    order_id    BIGINT,
    customer_id BIGINT,
    amount      DECIMAL(10, 2),
    status      STRING
)
PARTITIONED BY (year INT, month INT)
STORED AS PARQUET
LOCATION 's3://datalake/orders/';

-- Insert data (Hive tự tạo thư mục partition)
INSERT INTO orders PARTITION (year=2026, month=4)
SELECT order_id, customer_id, amount, status
FROM orders_staging
WHERE YEAR(created_at) = 2026 AND MONTH(created_at) = 4;
```

**Cấu trúc thư mục kết quả:**
```
s3://datalake/orders/
├── year=2026/month=1/part-00000.parquet
├── year=2026/month=2/part-00000.parquet
└── year=2026/month=4/part-00000.parquet
```

**Query chỉ đọc partition cần thiết:**
```sql
-- CHỈ đọc partition year=2026/month=4 — không scan toàn bộ
SELECT * FROM orders WHERE year = 2026 AND month = 4;

-- SCAN TOÀN BỘ (partition pruning không hoạt động)
SELECT * FROM orders WHERE MONTH(created_at) = 4;  -- dùng function → bypass
```

---

## 3. Dynamic Partition Insert

Thay vì chỉ định partition cứng, dùng Dynamic Partition để Hive tự phân loại:

```sql
-- Enable dynamic partition
SET hive.exec.dynamic.partition = true;
SET hive.exec.dynamic.partition.mode = nonstrict;

-- Tự động tạo partition theo giá trị year/month trong data
INSERT INTO orders PARTITION (year, month)
SELECT
    order_id,
    customer_id,
    amount,
    status,
    YEAR(created_at)  AS year,     -- cột partition PHẢI ở cuối SELECT
    MONTH(created_at) AS month
FROM orders_staging;
```

---

## 4. External Table vs Managed Table

**Managed Table (Internal):** Hive kiểm soát data. Khi `DROP TABLE` → **data bị xóa khỏi storage**.

```sql
CREATE TABLE managed_orders (...)
STORED AS PARQUET;
-- Data lưu trong Hive warehouse directory
```

**External Table:** Hive chỉ lưu metadata, data ở nơi khác. Khi `DROP TABLE` → chỉ xóa metadata, **data vẫn còn trên storage**.

```sql
CREATE EXTERNAL TABLE external_orders (
    order_id BIGINT,
    amount   DECIMAL(10,2)
)
PARTITIONED BY (year INT, month INT)
STORED AS PARQUET
LOCATION 's3://datalake/orders/';   -- data đã có sẵn ở đây
```

**Trong thực tế Data Engineering:** Luôn dùng External Table khi data trên S3/HDFS — tránh mất data do lỗi. External table cũng cho phép nhiều tools (Spark, Athena, Presto) cùng đọc data mà không cần Hive.

---

## 5. ORC và Parquet — Lựa chọn file format

```sql
-- ORC (tối ưu cho Hive)
CREATE TABLE ... STORED AS ORC;

-- Parquet (cross-platform, tốt với Spark/Presto)
CREATE TABLE ... STORED AS PARQUET;

-- Text (CSV) — tránh dùng cho analytics
CREATE TABLE ... ROW FORMAT DELIMITED FIELDS TERMINATED BY ','
STORED AS TEXTFILE;
```

**Thêm compression:**
```sql
SET hive.exec.compress.output=true;
SET mapreduce.output.fileoutputformat.compress.codec=org.apache.hadoop.io.compress.SnappyCodec;
```

---

## 6. MSCK REPAIR TABLE — Fix metadata mismatch

Khi bạn thêm partition mới trực tiếp vào S3 (không qua Hive INSERT), Hive Metastore không biết partition đó tồn tại:

```sql
-- Hive Metastore không biết partition mới → query không thấy data
SELECT * FROM orders WHERE year = 2026 AND month = 5;  -- 0 rows!

-- Fix: sync Metastore với thực tế trên storage
MSCK REPAIR TABLE orders;
-- Hive scan LOCATION directory, tìm partition mới, thêm vào Metastore

-- Hoặc add thủ công:
ALTER TABLE orders ADD PARTITION (year=2026, month=5)
LOCATION 's3://datalake/orders/year=2026/month=5/';
```

---

## 7. Giới hạn của HiveQL (và khi nào nên dùng gì thay thế)

Hive tối ưu cho batch query trên rất nhiều data, nhưng:

- **Chậm cho queries nhỏ** — startup overhead của MapReduce/Tez cao
- **Không có UPDATE/DELETE hiệu quả** → dùng Delta Lake / Iceberg
- **Không hỗ trợ ACID tốt** → dùng Delta Lake / Iceberg
- **Latency cao** (phút) → dùng Presto/Trino/Athena cho interactive queries

**Khi nào Hive vẫn phù hợp:**
- ETL batch lớn, chạy ban đêm
- Export data ra file trên S3
- Manage partition metadata cho data lake
- Môi trường legacy Hadoop

---

## Câu hỏi ôn tập

1. Sự khác nhau giữa External Table và Managed Table trong Hive? Tại sao Data Engineering thường dùng External Table?
2. Tại sao `WHERE MONTH(created_at) = 4` không dùng được partition pruning dù table partition theo month?
3. `MSCK REPAIR TABLE` giải quyết vấn đề gì? Khi nào cần chạy lệnh này?
4. Khi nào nên dùng Hive, khi nào dùng Presto/Trino, khi nào dùng Delta Lake?
5. Dynamic Partition khác Static Partition ở điểm nào? Tại sao cần set `nonstrict` mode?

---

## Related Topics

Prerequisite:
- [[SQL Fundamentals]] — Cú pháp cơ bản
- [[Table Format]] — Section 1 giải thích Hive table format architecture và limitations

Liên quan:
- [[Partitioning Strategy]] — Chi tiết về partition strategies, partition pruning
- [[File Format]] — Parquet vs ORC trong context Hive
