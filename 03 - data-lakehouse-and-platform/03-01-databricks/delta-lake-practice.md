# Delta Lake Practice — Database, Tables, Views

## ❓ Vấn đề Tool này giải quyết

Khi mới vào Databricks/Delta Lake, nhiều người chưa rõ cách tổ chức dữ liệu nền tảng: tạo schema/database, tạo bảng theo các kiểu khác nhau, dùng views đúng scope, và hiểu impact của `DROP`/`REPLACE`.

Nếu phần cơ bản này không chắc, các bước nâng cao như MERGE, OPTIMIZE, Time Travel sẽ rất dễ lỗi.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

Trong Databricks:

- `DATABASE` và `SCHEMA` thường dùng tương đương nhau
- với Unity Catalog, object path là `catalog.schema.table`
- Delta table lưu data files (Parquet) + transaction log trong `_delta_log`

## 💻 Cú pháp / Code Examples

```sql
-- Cách 1: create table với schema định nghĩa sẵn
CREATE TABLE finance.bronze.transactions (
  transaction_id BIGINT,
  customer_id BIGINT,
  amount DOUBLE,
  status STRING,
  created_at TIMESTAMP
) USING DELTA;

-- Cách 2: CTAS
CREATE TABLE finance.gold.high_value_customers AS
SELECT customer_id, SUM(amount) AS total_spent, COUNT(*) AS txn_count
FROM finance.silver.transactions
WHERE status = 'completed'
GROUP BY customer_id
HAVING SUM(amount) > 10000;

-- Cách 3: create or replace
CREATE OR REPLACE TABLE finance.gold.monthly_summary AS
SELECT DATE_TRUNC('month', created_at) AS month, SUM(amount) AS revenue
FROM finance.silver.transactions
GROUP BY 1;
```

```sql
-- Regular view
CREATE VIEW finance.gold.vw_active_customers AS
SELECT * FROM finance.silver.customers
WHERE is_active = true;

-- Temp view (session scope)
CREATE TEMP VIEW tmp_large_orders AS
SELECT * FROM finance.silver.transactions WHERE amount > 5000;

-- Global temp view (cluster scope)
CREATE GLOBAL TEMP VIEW global_tmp_summary AS SELECT ...;
SELECT * FROM global_temp.global_tmp_summary;
```

```sql
-- Metadata/history inspection
DESCRIBE TABLE EXTENDED finance.silver.customers;
DESCRIBE HISTORY finance.silver.customers;
```

## ⚠️ Gotchas & Common Mistakes

- hiểu sai scope giữa regular view, temp view và global temp view
- dùng `DROP TABLE` trên managed tables mà không ý thức impact mất data vật lý
- dùng `CREATE OR REPLACE` mà không kiểm tra downstream dependencies
- nhầm lẫn object path khi làm việc với Unity Catalog

## 🔗 Related Notes

- [[merge-into-upsert]] — thao tác upsert quan trọng trong Delta workflows.
- [[schema-evolution]] — enforcement/evolution khi source schema thay đổi.
- [[time-travel-restore]] — rollback/audit dựa trên Delta transaction log.
- [[table-formats]] — bối cảnh rộng hơn của modern table formats.

## 🧠 Quiz

**Q1: `CREATE OR REPLACE TABLE` khác gì `DROP` + `CREATE`?**
<details>
<summary>👁️ Xem đáp án</summary>
`CREATE OR REPLACE` thường an toàn hơn về vận hành và giữ flow nhất quán hơn so với `DROP` + `CREATE`, vốn có thể làm đứt dependencies hoặc gây side effects không mong muốn.
</details>

**Q2: Khi nào dùng temp view thay vì regular view?**
<details>
<summary>👁️ Xem đáp án</summary>
Khi chỉ cần dùng trong phạm vi session hiện tại để thử nghiệm/biến đổi tạm thời, không cần lưu metadata lâu dài trong catalog.
</details>

---
**Tags:** #data-engineering #lakehouse #databricks #delta-lake #tool #intermediate
