# Table Formats — Hive → Delta Lake, Iceberg, Hudi

## ❓ Vấn đề

Hive Table Format truyền thống quản lý bảng bằng cách **list toàn bộ file** trong thư mục trên HDFS/S3. Khi data nhỏ và ít thay đổi, cách này ổn. Nhưng khi scale lên hàng tỷ records, nó bộc lộ nghiêm trọng:

- **Không có ACID transactions:** Job ghi fail giữa chừng → bảng ở trạng thái "nửa cũ nửa mới" (corrupt state), không rollback được.
- **Unsafe reads:** Reader đọc data đang bị writer ghi dở → dirty reads.
- **File listing chậm:** Hàng triệu file trong hàng nghìn partitions → list file trên S3 cực chậm — bottleneck lớn nhất.
- **Schema evolution khó:** Hive dựa vào thứ tự column trong file → thay đổi schema dễ hỏng pipeline.
- **Không hỗ trợ upsert:** Muốn update 1 row → phải rewrite toàn bộ partition chứa row đó.
- **Không có partition evolution:** Đổi partition key → rewrite toàn bộ data.

## 💡 Giải pháp & Tư duy

Thay vì dựa vào file listing như Hive, xây dựng một **lớp metadata riêng** (transaction log, manifest files, hoặc timeline) để theo dõi chính xác trạng thái bảng tại mọi thời điểm. Data vẫn lưu dưới dạng Parquet/ORC trên storage, nhưng metadata layer đảm bảo ACID, schema evolution, time travel, và upsert.

3 modern table formats ra đời để giải quyết cùng bài toán:
- **Delta Lake** (Databricks) — JSON transaction log
- **Apache Iceberg** (Netflix) — Manifest files hierarchy
- **Apache Hudi** (Uber) — Timeline metadata

## 🔧 Công cụ / Khái niệm ra đời

### 1. Hive Table Format — Điểm xuất phát

Hive lưu data dưới dạng files (Parquet/ORC) trên HDFS/S3. Metadata (schema, partition columns, đường dẫn thư mục) lưu trong **Hive Metastore** (MySQL/PostgreSQL).

Khi query: đọc metadata từ Metastore → list toàn bộ files → mở từng file → filter theo WHERE.

### 2. Delta Lake — Transaction Log

Delta Lake mở rộng Data Lake bằng cách thêm **`_delta_log/`** — thư mục chứa transaction log.

Mỗi transaction được commit tương ứng với 1 file JSON mới trong `_delta_log`, chứa:
- File nào được thêm (add file)
- File nào bị loại bỏ (remove file)
- Schema tại thời điểm đó
- Thống kê cơ bản (số dòng, min/max)
- Operation type (append, overwrite, merge)

**Cơ chế hoạt động:**
1. Spark đọc transaction log
2. Xác định version mới nhất (hoặc version cụ thể — time travel)
3. Từ log, xác định danh sách file Parquet hợp lệ
4. Chỉ đọc những file này

**Ghi data:**
1. Data được ghi thành files Parquet mới
2. Delta tạo file JSON mới trong `_delta_log`
3. Transaction commit (atomic)
4. Version tăng thêm 1

Chỉ khi commit thành công, files mới được coi là hợp lệ → ACID guarantee.

### 3. Apache Iceberg — Manifest Hierarchy

Iceberg sử dụng cấu trúc metadata 3 tầng:
- **Metadata file:** snapshot hiện tại, schema, partition spec
- **Manifest list:** danh sách các manifest files
- **Manifest files:** danh sách data files + statistics

Ưu điểm: **partition evolution** — đổi partition key mà không cần rewrite data. Iceberg track partition spec tại thời điểm ghi, không phải tại thời điểm đọc.

### 4. Apache Hudi — Timeline

Hudi track thay đổi qua **Timeline** — chuỗi các actions (commits, compactions, cleans) được ordered theo thời gian. Hỗ trợ 2 table types:
- **Copy-on-Write (CoW):** mỗi upsert rewrite toàn bộ file → read-optimized
- **Merge-on-Read (MoR):** ghi delta logs, merge khi đọc → write-optimized

## 📌 Key Concepts

- **ACID Transactions:** Cả 3 formats đều đảm bảo Atomicity, Consistency, Isolation, Durability cho mỗi write operation.
- **Time Travel:** Đọc data tại bất kỳ version/timestamp nào trong quá khứ. Hữu ích cho audit, debugging, và reproducibility.
- **Schema Evolution:** Thêm/xóa/rename columns mà không break data cũ.
- **Partition Evolution (Iceberg):** Đổi partition strategy mà không rewrite data — Iceberg track partition spec per snapshot.
- **MERGE INTO (Upsert):** Update existing rows + insert new rows trong 1 operation — giải quyết bài toán CDC sink.
- **OPTIMIZE & Z-ORDER (Delta Lake):** Compaction — gom small files thành large files. Z-ORDER sắp xếp data theo nhiều dimensions để tối ưu data skipping.
- **VACUUM:** Xóa files cũ không còn referenced bởi transaction log, giải phóng storage.

## 💻 Code Example

### Delta Lake — Basic Operations

```python
# Write Delta table
df.write.format("delta").mode("overwrite").save("/data/orders")

# Read Delta table
df = spark.read.format("delta").load("/data/orders")

# Time Travel — đọc version cụ thể
df_v3 = spark.read.format("delta").option("versionAsOf", 3).load("/data/orders")
df_ts = spark.read.format("delta").option("timestampAsOf", "2024-01-01").load("/data/orders")

# MERGE INTO — Upsert pattern
from delta.tables import DeltaTable
delta_table = DeltaTable.forPath(spark, "/data/orders")

delta_table.alias("target").merge(
    updates_df.alias("source"),
    "target.order_id = source.order_id"
).whenMatchedUpdateAll() \
 .whenNotMatchedInsertAll() \
 .execute()
```

### Delta Lake — Maintenance

```sql
-- OPTIMIZE: compact small files into larger ones
OPTIMIZE orders;

-- Z-ORDER: co-locate related data for better data skipping
OPTIMIZE orders ZORDER BY (customer_id, order_date);

-- VACUUM: remove old files (default: retain 7 days)
VACUUM orders RETAIN 168 HOURS;

-- Schema Evolution
ALTER TABLE orders ADD COLUMNS (discount DOUBLE AFTER amount);

-- Time Travel
SELECT * FROM orders VERSION AS OF 5;
SELECT * FROM orders TIMESTAMP AS OF '2024-01-01T00:00:00';

-- Restore to previous version
RESTORE TABLE orders TO VERSION AS OF 3;
```

## Summary

| Feature | Hive | Delta Lake | Iceberg | Hudi |
|---|---|---|---|---|
| ACID | ❌ | ✅ | ✅ | ✅ |
| Time Travel | ❌ | ✅ | ✅ | ✅ |
| Schema Evolution | Hạn chế | ✅ | ✅ | ✅ |
| Partition Evolution | ❌ | ❌ | ✅ | ❌ |
| Upsert (MERGE) | ❌ | ✅ | ✅ | ✅ |
| Metadata | Hive Metastore | Transaction Log | Manifest Files | Timeline |
| Ecosystem | Hadoop | Databricks/Spark | Open (multi-engine) | Open (Spark focus) |

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"delta lake transaction log architecture"`
- `"apache iceberg metadata hierarchy manifest files"`
- `"hive vs delta lake vs iceberg comparison"`
- Nguồn gợi ý: Databricks docs, Iceberg spec, Onehouse blog

## 🔗 Related Notes

- [[file-formats]] — Table Format được xây dựng **trên** File Format (Parquet/ORC)
- [[partitioning-strategy]] — Iceberg hỗ trợ partition evolution
- [[indexes-and-indexing-strategy]] — Z-ORDER trong Delta Lake tương tự multi-dimensional index
- [[data-change-management]] — CDC events thường được MERGE INTO Delta/Iceberg tables
- [[delta-lake-practice]] — Hands-on practice với Delta Lake trên Databricks

## 🧠 Quiz

**Q1: Hive Table Format có những hạn chế gì? Tại sao cần modern table formats?**

<details>
<summary>👁️ Xem đáp án</summary>

Hive không có ACID → crash giữa chừng gây corrupt state. Không có isolation → dirty reads. File listing chậm trên S3 với hàng triệu files. Schema evolution hạn chế (dựa vào thứ tự column). Không hỗ trợ upsert (phải rewrite toàn bộ partition). Modern table formats (Delta, Iceberg, Hudi) giải quyết tất cả bằng cách xây dựng metadata layer riêng.

</details>

---

**Q2: Transaction log trong Delta Lake hoạt động thế nào?**

<details>
<summary>👁️ Xem đáp án</summary>

Mỗi transaction commit = 1 file JSON mới trong `_delta_log/`. File JSON chứa: files added/removed, schema, statistics. Khi query, Spark đọc transaction log trước → xác định danh sách Parquet files hợp lệ → chỉ đọc đúng files đó. Không cần file listing trên S3. ACID đảm bảo bởi atomic commit — chỉ khi commit thành công thì files mới được coi là hợp lệ.

</details>

---

**Q3: Partition evolution trong Iceberg khác gì so với Delta Lake?**

<details>
<summary>👁️ Xem đáp án</summary>

Iceberg hỗ trợ partition evolution: đổi partition key (ví dụ: từ monthly → daily) mà **không cần rewrite data cũ**. Iceberg track partition spec tại thời điểm ghi — data cũ vẫn dùng partition spec cũ, data mới dùng spec mới. Delta Lake không hỗ trợ — đổi partition key yêu cầu rewrite toàn bộ data.

</details>

---
**Tags:** #data-engineering #storage #table-format #delta-lake #iceberg #hudi #lakehouse #concept #intermediate
