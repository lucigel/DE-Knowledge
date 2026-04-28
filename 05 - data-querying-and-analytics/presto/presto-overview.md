# Presto Overview

## ❓ Vấn đề Tool này giải quyết

Khi dữ liệu nằm trên HDFS, S3, hay nhiều hệ thống khác nhau, Hive kiểu MapReduce quá chậm cho interactive analytics. Analyst không thể chờ vài phút hay vài chục phút chỉ để chạy một câu SQL khám phá dữ liệu.

Ngoài ra, nhiều tổ chức còn có dữ liệu rải ở nhiều nơi: data lake, PostgreSQL, MySQL, Kafka, Cassandra. Cần một engine có thể query và thậm chí join dữ liệu từ nhiều nguồn mà không phải copy tất cả về một chỗ trước.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

### 1. Distributed SQL query engine

Presto là một **query engine**, không phải storage engine. Nó không lưu dữ liệu chính, mà đọc dữ liệu từ các nguồn khác thông qua connectors.

### 2. Coordinator và workers

- **Coordinator** nhận SQL, parse, optimize, lập kế hoạch thực thi.
- **Workers** đọc dữ liệu, tính toán song song và trao đổi intermediate results với nhau.

### 3. In-memory / pipelined execution

Presto nổi tiếng vì xử lý theo kiểu pipeline trong RAM nhiều hơn so với mô hình ghi intermediate results ra disk kiểu MapReduce. Điều này giúp latency thấp hơn cho interactive analytics.

### 4. Query federation

Một điểm rất mạnh của Presto là **query federation**: cùng một câu SQL có thể đọc từ nhiều catalogs khác nhau.

## 💻 Cú pháp / Code Examples

```sql
SELECT
    h.user_id,
    h.total_orders,
    p.email,
    p.signup_date
FROM hive.analytics.user_orders h
JOIN postgresql.public.users p
  ON h.user_id = p.id
WHERE h.total_orders > 100;
```

```sql
SELECT *
FROM hive.analytics.orders
WHERE year = 2026 AND month = 4;
```

## ⚠️ Gotchas & Common Mistakes

- **Dùng Presto như ETL engine nặng**: Presto hợp cho interactive analytics hơn là pipeline transform dài, nặng và fault-tolerant.
- **Xem Presto như database lưu trữ**: nó không phải system of record.
- **JOIN bảng lớn thiếu kiểm soát**: rất dễ đốt RAM hoặc shuffle quá lớn.
- **Query federation không có nghĩa là miễn phí**: kéo data qua network giữa nhiều hệ thống có thể rất đắt.
- **Không hiểu data layout bên dưới**: partition, file format và statistics ảnh hưởng mạnh tới tốc độ query.

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"presto coordinator worker architecture"`
- `"presto query federation architecture"`
- `"presto in memory pipeline execution"`
- Nguồn gợi ý: Presto docs, Meta engineering blog

## 🔗 Related Notes

- [[presto-query-optimization]] — tối ưu query để Presto không bị memory pressure và shuffle quá lớn.
- [[trino-overview]] — Trino là nhánh phát triển khác của hệ Presto, phổ biến hơn trong cloud-native stack.
- [[hiveql]] — Presto thường query data lake có metadata từ Hive Metastore.
- [[file-formats]] — Parquet và ORC giúp Presto tận dụng column pruning và predicate pushdown tốt hơn.

## 🧠 Quiz

**Q1: Vì sao Presto thường nhanh hơn Hive MapReduce cho interactive analytics?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì Presto thực thi query theo kiểu distributed in-memory pipeline nhiều hơn, thay vì liên tục ghi intermediate results ra disk giữa các stage như MapReduce.
</details>

**Q2: Query federation của Presto nghĩa là gì?**
<details>
<summary>👁️ Xem đáp án</summary>
Là khả năng query và thậm chí join dữ liệu từ nhiều nguồn khác nhau trong cùng một câu SQL, thông qua các connectors.
</details>

**Q3: Vì sao Presto không nên là công cụ chính cho ETL rất nặng?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì Presto tối ưu cho interactive query hơn là các pipeline transform dài, fault-tolerant và write-heavy. Những workload đó thường hợp hơn với Spark hoặc hệ ETL/ELT chuyên dụng.
</details>

---
**Tags:** #data-engineering #presto #query-engine #sql #tool #intermediate
