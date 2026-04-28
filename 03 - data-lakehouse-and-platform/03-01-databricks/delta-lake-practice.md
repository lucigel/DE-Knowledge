# Delta Lake Practice — Database, Tables, Views

## ❓ Vấn đề Tool này giải quyết

Khi bắt đầu làm việc với Databricks/Delta Lake, cần nắm cách tổ chức data: tạo database/schema, tạo table (3 cách khác nhau), và hiểu 3 loại Views. Đây là nền tảng trước khi đi sâu vào MERGE, OPTIMIZE, Time Travel.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

Trong Databricks, **Database** và **Schema** là cùng một thứ (di sản từ Hive). Khi dùng Unity Catalog, schema luôn nằm trong một catalog: `catalog.schema.table`.

Delta Lake mặc định enforce schema khi ghi — nếu data không khớp schema bảng → reject. Data lưu dưới dạng Parquet files + `_delta_log/` cho transaction log.

## 💻 Cú pháp / Code Examples

### Tạo Table — 3 cách

```sql
-- CÁCH 1: CREATE TABLE trống — biết trước schema
CREATE TABLE finance.bronze.transactions (
  transaction_id  BIGINT,
  customer_id     BIGINT,
  amount          DOUBLE,
  status          STRING,
  created_at      TIMESTAMP
) USING DELTA;

-- CÁCH 2: CTAS (Create Table As Select) — schema tự suy từ query
CREATE TABLE finance.gold.high_value_customers AS
SELECT customer_id, SUM(amount) AS total_spent, COUNT(*) AS txn_count
FROM finance.silver.transactions
WHERE status = 'completed'
GROUP BY customer_id
HAVING SUM(amount) > 10000;

-- CÁCH 3: CREATE OR REPLACE — tạo mới hoặc thay thế (giữ permissions)
CREATE OR REPLACE TABLE finance.gold.monthly_summary AS
SELECT DATE_TRUNC('month', created_at) AS month, SUM(amount) AS revenue
FROM finance.silver.transactions
GROUP BY 1;
-- Khác DROP + CREATE: CREATE OR REPLACE giữ nguyên GRANT permissions
```

### Views — 3 loại

```sql
-- Regular View: tồn tại lâu dài, dùng chung được
CREATE VIEW finance.gold.vw_active_customers AS
SELECT * FROM finance.silver.customers
WHERE is_active = true AND last_login > CURRENT_DATE - INTERVAL 90 DAYS;

-- Temp View: chỉ sống trong session hiện tại
CREATE TEMP VIEW tmp_large_orders AS
SELECT * FROM finance.silver.transactions WHERE amount > 5000;

-- Global Temp View: sống trong toàn bộ Spark session (cross-notebook)
CREATE GLOBAL TEMP VIEW global_tmp_summary AS SELECT ...;
SELECT * FROM global_temp.global_tmp_summary; -- prefix bắt buộc
```

| Loại View | Lifetime | Scope | Prefix |
|---|---|---|---|
| Regular View | Vĩnh viễn | Mọi session/user | `catalog.schema.view` |
| Temp View | Hết khi đóng session | Session hiện tại | Tên view trực tiếp |
| Global Temp | Hết khi cluster tắt | Cả cluster | `global_temp.view` |

### DROP và DESCRIBE

```sql
-- Managed table: DROP xóa cả metadata lẫn data vật lý
DROP TABLE finance.bronze.transactions;

-- External table: DROP chỉ xóa metadata, files trên S3 VẪN CÒN
DROP TABLE finance.bronze.transactions_ext;

-- DROP SCHEMA CASCADE: xóa schema + tất cả objects bên trong (NGUY HIỂM)
DROP SCHEMA finance.bronze CASCADE;

-- Xem schema + metadata
DESCRIBE TABLE EXTENDED finance.silver.customers;

-- Xem lịch sử thay đổi Delta table
DESCRIBE HISTORY finance.silver.customers;
```

## ⚠️ Gotchas & Common Mistakes

- **Database = Schema** trong Databricks. `CREATE DATABASE` và `CREATE SCHEMA` hoàn toàn giống nhau.
- **CREATE OR REPLACE** giữ permissions, khác với DROP + CREATE (mất permissions).
- **DROP TABLE managed** = xóa hết data vật lý, không khôi phục được.
- **Global Temp View** phải dùng prefix `global_temp.` khi query.

## 🔗 Related Notes

- [[table-formats]] — Delta Lake là modern table format dựa trên transaction log
- [[merge-into-upsert]] — MERGE INTO cho upsert operations
- [[schema-evolution]] — Schema enforcement vs evolution
- [[time-travel-restore]] — Time Travel dựa trên transaction log history

## 🧠 Quiz

**Q1: CREATE OR REPLACE TABLE khác gì so với DROP TABLE rồi CREATE TABLE?**

<details>
<summary>👁️ Xem đáp án</summary>

CREATE OR REPLACE giữ nguyên permissions (GRANT) đã cấp trên bảng cũ. DROP + CREATE sẽ mất toàn bộ permissions — phải GRANT lại từ đầu. Trong production, luôn ưu tiên CREATE OR REPLACE.

</details>

---

**Q2: 3 loại Views trong Databricks khác nhau thế nào?**

<details>
<summary>👁️ Xem đáp án</summary>

Regular View: persistent, mọi user/session dùng được, lưu trong catalog. Temp View: chỉ sống trong session hiện tại, tự mất khi đóng notebook. Global Temp View: sống trong toàn bộ Spark session (cross-notebook trong cùng cluster), mất khi cluster restart, phải dùng prefix `global_temp.`.

</details>

---
**Tags:** #data-engineering #lakehouse #databricks #delta-lake #sql #tool #intermediate
