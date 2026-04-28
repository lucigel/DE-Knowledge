# HiveQL — SQL trên Hadoop

## ❓ Vấn đề Tool này giải quyết

Dữ liệu lớn (Big Data) được lưu trên HDFS hoặc S3 (Cloud). Việc viết MapReduce jobs bằng Java để phân tích đống dữ liệu này rất khó, chậm và đòi hỏi kỹ năng lập trình cao. Cần một công cụ cho phép Data Analyst/Engineer dùng **SQL** quen thuộc để phân tích dữ liệu lớn.

## ⚙️ Cách hoạt động

**Apache Hive** biên dịch câu lệnh SQL (HiveQL) thành các MapReduce/Tez jobs để chạy trên Hadoop cluster. 
Hive quản lý metadata (tên bảng, schema, partition, location trên HDFS/S3) thông qua **Hive Metastore**. Data vật lý vẫn nằm dưới dạng file (Parquet/ORC) trên storage.

## 💻 Cú pháp / Code Examples

### Tạo bảng và Partition

Partition giúp tránh full table scan khi query.

```sql
-- Tạo External Table (Chỉ quản lý metadata, không quản lý data files)
CREATE EXTERNAL TABLE orders (
    order_id    BIGINT,
    customer_id BIGINT,
    amount      DECIMAL(10, 2),
    status      STRING
)
PARTITIONED BY (year INT, month INT)
STORED AS PARQUET
LOCATION 's3://datalake/orders/';
```

### Dynamic Partition Insert

Thay vì chỉ định partition cứng, Hive tự phân loại data vào các thư mục partition tương ứng:

```sql
-- Bắt buộc bật dynamic partition
SET hive.exec.dynamic.partition = true;
SET hive.exec.dynamic.partition.mode = nonstrict;

INSERT INTO orders PARTITION (year, month)
SELECT
    order_id,
    customer_id,
    amount,
    status,
    YEAR(created_at)  AS year,     -- Cột partition PHẢI ở cuối cùng
    MONTH(created_at) AS month
FROM orders_staging;
```

### MSCK REPAIR TABLE

Khi có partition mới được thêm thủ công vào S3 (ví dụ file Parquet được push thẳng lên s3://datalake/orders/year=2026/month=5/), Hive Metastore sẽ không biết.

```sql
-- Query sẽ trả về 0 rows vì Metastore không biết partition mới
SELECT * FROM orders WHERE year = 2026 AND month = 5;

-- Đồng bộ Metastore với storage vật lý
MSCK REPAIR TABLE orders;
-- Lệnh này scan LOCATION, tìm partition mới và thêm vào Metastore.
```

## ⚠️ Gotchas & Common Mistakes

- **Không phải OLTP:** Hive không có PRIMARY KEY enforcement, UPDATE/DELETE rất chậm. Tối ưu cho read-heavy, batch analytics.
- **External vs Managed Table:** 
  - `DROP TABLE` Managed: Xóa luôn data vật lý.
  - `DROP TABLE` External: Chỉ xóa metadata, data vật lý VẪN CÒN. Luôn dùng External cho Data Lake.
- **Partition Column Filter:**
  - `WHERE year = 2026 AND month = 4` → ✅ Partition pruning hoạt động.
  - `WHERE MONTH(created_at) = 4` → ❌ Bị bypass partition pruning, scan toàn bộ table! Cột filter phải đúng với cột khai báo trong `PARTITIONED BY`.

## 🔗 Related Notes

- [[table-formats]] — Table Format hiện đại như Delta Lake/Iceberg ra đời để giải quyết hạn chế của Hive (thiếu ACID, chậm).
- [[partitioning-strategy]] — Tư duy chọn cột partition (Cardinality thấp).
- [[sql-fundamentals]] — HiveQL kế thừa phần lớn cú pháp từ SQL Fundamentals.

## 🧠 Quiz

**Q1: Khi chạy `DROP TABLE` đối với External Table, điều gì sẽ xảy ra với dữ liệu trên HDFS/S3?**

<details>
<summary>👁️ Xem đáp án</summary>

Dữ liệu trên HDFS/S3 vẫn còn nguyên vẹn. `DROP TABLE` đối với External Table chỉ xóa metadata trong Hive Metastore. Đây là lý do External Table được dùng phổ biến trong Data Lake để đảm bảo an toàn dữ liệu.

</details>

---

**Q2: Tại sao câu query `SELECT * FROM orders WHERE MONTH(created_at) = 4` lại chạy rất chậm dù bảng đã được partition theo `month`?**

<details>
<summary>👁️ Xem đáp án</summary>

Vì dùng function `MONTH()` trên một cột khác thay vì truy vấn trực tiếp cột partition. Partition pruning chỉ hoạt động khi filter **chính xác** trên cột được khai báo trong `PARTITIONED BY` (ví dụ: `WHERE month = 4`). Cách viết sai khiến Hive phải scan toàn bộ dữ liệu.

</details>

---
**Tags:** #data-engineering #processing #hive #hiveql #sql #tool #intermediate
