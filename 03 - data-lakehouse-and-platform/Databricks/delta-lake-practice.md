Trong Databricks, **Database** và **Schema** là hai tên gọi cho cùng một thứ — dùng lẫn nhau hoàn toàn được. Đây là di sản từ Hive, nơi `CREATE DATABASE` và `CREATE SCHEMA` cho ra cùng một kết quả.
```sql
-- Hai câu này hoàn toàn như nhau
CREATE DATABASE finance_bronze;
CREATE SCHEMA finance_bronze;
```
Khi dùng Unity Catalg, schema  luôn nằm bên trong một catalog 
```sql
CREATE SCHEMA finance.bronze;
--             ───────  ──────
--             catalog  schema mới
```
## HOW TO CREATE TABLE

**CÁCH 1 -- CREATE TABLE trống, định nghĩa schema trước, dùng khi biêt trước cấu trúc dữ liệu và muốn enforce schema từ đầu** 

```sql
CREATE TABLE finance.bronze.transactions (
  transaction_id  BIGINT,
  customer_id     BIGINT,
  amount          DOUBLE,
  status          STRING,
  created_at      TIMESTAMP
)
USING DELTA;
-- USING DELTA là default trong Databricks, có thể bỏ qua
-- nhưng nên viết rõ để đọc code dễ hiểu hơn
```
**CÁCH 2 -- CREATE TABLE AS SELECT (CTAS)**
Dùng khi muốn tạo bảng mới từ kết quả của một query. Schema được tự động suy ra từ dữ liệu 
```sql 
CREATE TABLE finance.gold.high_value_customers
AS
SELECT
  customer_id,
  SUM(amount) AS total_spent,
  COUNT(*)    AS transaction_count
FROM finance.silver.transactions
WHERE status = 'completed'
GROUP BY customer_id
HAVING SUM(amount) > 10000;
-- Bảng mới được tạo và data được insert ngay trong 1 lệnh
-- Schema tự suy ra: customer_id BIGINT, total_spent DOUBLE, ...
```
**CÁCH 3 -- CREATE OR REPLACE TABLE** 
Dùng khi muốn tạo bảng từ đầu nếu đã tồn tại -- thay thể cả schema lẫn data. Hay dùng trong môi trường dev/staging khi chạy lại script nhiều lần 
```sql 
CREATE OR REPLACE TABLE finance.gold.monthly_summary
AS
SELECT
  DATE_TRUNC('month', created_at) AS month,
  SUM(amount)                     AS total_revenue
FROM finance.silver.transactions
GROUP BY 1;
-- Nếu bảng monthly_summary đã tồn tại → xóa và tạo lại
-- Nếu chưa tồn tại → tạo mới bình thường
```
*không giống với **DROP TABLE** rồi **CREATE TABLE** : **CREATE OR REPLACE** giữu nguyên permissions được GRANT trên bảng cũ, không mất quyền truy cập* 
## Views - 3 loại và khi nào dùng 
View không lưu data -- chỉ lưu câu query. Mỗi lần SELECT vào view, Databricks chạy lại query đó 
**Regular View -- tồn tại lâu dài, dùng chung được** 
```sql 
CREATE VIEW finance.gold.vw_active_customers
AS
SELECT *
FROM finance.silver.customers
WHERE is_active = true
  AND last_login > CURRENT_DATE - INTERVAL 90 DAYS;

-- Dùng như bảng thường
SELECT * FROM finance.gold.vw_active_customers;
```
Temporary View -- chỉ sống trong session hiện tại, tự mất khi đóng notebook 
```sql 
CREATE TEMP VIEW tmp_large_orders
AS
SELECT * FROM finance.silver.transactions
WHERE amount > 5000;

-- Không có catalog.schema prefix vì không được persist
SELECT COUNT(*) FROM tmp_large_orders;
```
Global Temporary View -- sống trong toàn bộ Spark session, dùng được giữa các notebook trong cùng cluster, nhưng mất khi cluster restart 
```sql 
CREATE GLOBAL TEMP VIEW global_tmp_summary
AS SELECT ...;

-- Phải dùng prefix đặc biệt khi query
SELECT * FROM global_temp.global_tmp_summary;
--             ───────────
--             prefix bắt buộc
```

<svg width="680" height="260" viewBox="0 0 680 260" xmlns="http://www.w3.org/2000/svg" font-family="sans-serif">

  <!-- Background -->
  <rect width="680" height="260" fill="#ffffff" rx="12"/>

  <!-- Header row -->
  <rect x="40" y="30" width="140" height="36" rx="4" fill="#f1efe8" stroke="#888780" stroke-width="0.5"/>
  <text x="110" y="48" text-anchor="middle" dominant-baseline="central" font-size="14" font-weight="500" fill="#2c2c2a">Loại View</text>

  <rect x="192" y="30" width="140" height="36" rx="4" fill="#f1efe8" stroke="#888780" stroke-width="0.5"/>
  <text x="262" y="48" text-anchor="middle" dominant-baseline="central" font-size="14" font-weight="500" fill="#2c2c2a">Lifetime</text>

  <rect x="344" y="30" width="140" height="36" rx="4" fill="#f1efe8" stroke="#888780" stroke-width="0.5"/>
  <text x="414" y="48" text-anchor="middle" dominant-baseline="central" font-size="14" font-weight="500" fill="#2c2c2a">Scope</text>

  <rect x="496" y="30" width="154" height="36" rx="4" fill="#f1efe8" stroke="#888780" stroke-width="0.5"/>
  <text x="573" y="48" text-anchor="middle" dominant-baseline="central" font-size="14" font-weight="500" fill="#2c2c2a">Prefix khi dùng</text>

  <!-- Row 1: Regular View (Teal) -->
  <rect x="40" y="78" width="140" height="48" rx="4" fill="#E1F5EE" stroke="#0F6E56" stroke-width="0.5"/>
  <text x="110" y="96" text-anchor="middle" dominant-baseline="central" font-size="14" font-weight="500" fill="#085041">Regular View</text>
  <text x="110" y="114" text-anchor="middle" dominant-baseline="central" font-size="12" fill="#0F6E56">CREATE VIEW</text>

  <rect x="192" y="78" width="140" height="48" rx="4" fill="#f1efe8" stroke="#b4b2a9" stroke-width="0.5"/>
  <text x="262" y="102" text-anchor="middle" dominant-baseline="central" font-size="12" fill="#5f5e5a">Vĩnh viễn</text>

  <rect x="344" y="78" width="140" height="48" rx="4" fill="#f1efe8" stroke="#b4b2a9" stroke-width="0.5"/>
  <text x="414" y="102" text-anchor="middle" dominant-baseline="central" font-size="12" fill="#5f5e5a">Mọi session / user</text>

  <rect x="496" y="78" width="154" height="48" rx="4" fill="#f1efe8" stroke="#b4b2a9" stroke-width="0.5"/>
  <text x="573" y="102" text-anchor="middle" dominant-baseline="central" font-size="12" fill="#5f5e5a">catalog.schema.view</text>

  <!-- Row 2: Temp View (Amber) -->
  <rect x="40" y="138" width="140" height="48" rx="4" fill="#FAEEDA" stroke="#854F0B" stroke-width="0.5"/>
  <text x="110" y="156" text-anchor="middle" dominant-baseline="central" font-size="14" font-weight="500" fill="#633806">Temp View</text>
  <text x="110" y="174" text-anchor="middle" dominant-baseline="central" font-size="12" fill="#854F0B">CREATE TEMP VIEW</text>

  <rect x="192" y="138" width="140" height="48" rx="4" fill="#f1efe8" stroke="#b4b2a9" stroke-width="0.5"/>
  <text x="262" y="162" text-anchor="middle" dominant-baseline="central" font-size="12" fill="#5f5e5a">Hết khi đóng session</text>

  <rect x="344" y="138" width="140" height="48" rx="4" fill="#f1efe8" stroke="#b4b2a9" stroke-width="0.5"/>
  <text x="414" y="162" text-anchor="middle" dominant-baseline="central" font-size="12" fill="#5f5e5a">Session hiện tại</text>

  <rect x="496" y="138" width="154" height="48" rx="4" fill="#f1efe8" stroke="#b4b2a9" stroke-width="0.5"/>
  <text x="573" y="162" text-anchor="middle" dominant-baseline="central" font-size="12" fill="#5f5e5a">tên view trực tiếp</text>

  <!-- Row 3: Global Temp View (Coral) -->
  <rect x="40" y="198" width="140" height="48" rx="4" fill="#FAECE7" stroke="#993C1D" stroke-width="0.5"/>
  <text x="110" y="213" text-anchor="middle" dominant-baseline="central" font-size="14" font-weight="500" fill="#712B13">Global Temp</text>
  <text x="110" y="231" text-anchor="middle" dominant-baseline="central" font-size="12" fill="#993C1D">CREATE GLOBAL TEMP</text>

  <rect x="192" y="198" width="140" height="48" rx="4" fill="#f1efe8" stroke="#b4b2a9" stroke-width="0.5"/>
  <text x="262" y="222" text-anchor="middle" dominant-baseline="central" font-size="12" fill="#5f5e5a">Hết khi cluster tắt</text>

  <rect x="344" y="198" width="140" height="48" rx="4" fill="#f1efe8" stroke="#b4b2a9" stroke-width="0.5"/>
  <text x="414" y="222" text-anchor="middle" dominant-baseline="central" font-size="12" fill="#5f5e5a">Cả cluster</text>

  <rect x="496" y="198" width="154" height="48" rx="4" fill="#f1efe8" stroke="#b4b2a9" stroke-width="0.5"/>
  <text x="573" y="222" text-anchor="middle" dominant-baseline="central" font-size="12" fill="#5f5e5a">global_temp.view</text>

</svg>

## DROP TABLE và DROP SCHEMA -- cẩn thận với managed vs external 
```sql 
-- Managed table: DROP xóa cả metadata lẫn data vật lý
DROP TABLE finance.bronze.transactions;
-- → File Parquet trên storage bị xóa hoàn toàn, không khôi phục được

-- External table: DROP chỉ xóa metadata trong Unity Catalog
DROP TABLE finance.bronze.transactions_ext;
-- → Metadata bị xóa khỏi catalog
-- → File trên s3://my-bucket/transactions/ VẪN CÒN NGUYÊN
```
Tương tự với DROP SCHEMA -- nếu schema có bảng bên trong: 
```sql
-- Sẽ báo lỗi nếu schema còn chứa tables
DROP SCHEMA finance.bronze;
-- Error: Schema is not empty

-- Phải dùng CASCADE để xóa schema cùng tất cả objects bên trong
DROP SCHEMA finance.bronze CASCADE;
-- Cực kỳ nguy hiểm với managed tables — xóa hết data luôn
```
DESCRIBE -- xem thông tin của bảng 
```sql 
-- Xem schema (tên cột, kiểu dữ liệu)
DESCRIBE TABLE finance.silver.customers;

-- Xem thêm metadata: location, format, partition columns
DESCRIBE TABLE EXTENDED finance.silver.customers;
-- Output thêm: Type (MANAGED/EXTERNAL), Location, Provider (delta)

-- Xem lịch sử thay đổi của Delta table
DESCRIBE HISTORY finance.silver.customers;
-- Output: version, timestamp, operation, operationParameters
-- Đây là nền tảng để hiểu Time Travel ở section sau
```
