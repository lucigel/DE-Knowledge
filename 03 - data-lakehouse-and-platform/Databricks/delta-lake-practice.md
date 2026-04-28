Trong Databricks, **Database** v **Schema** l hai tn gi cho cng mt th  dng ln nhau hon ton c. y l di sn t Hive, ni `CREATE DATABASE` v `CREATE SCHEMA` cho ra cng mt kt qu.
```sql
-- Hai cu ny hon ton nh nhau
CREATE DATABASE finance_bronze;
CREATE SCHEMA finance_bronze;
```
Khi dng Unity Catalg, schema  lun nm bn trong mt catalog 
```sql
CREATE SCHEMA finance.bronze;
--               
--             catalog  schema mi
```
## HOW TO CREATE TABLE

**CCH 1 -- CREATE TABLE trng, nh ngha schema trc, dng khi bit trc cu trc d liu v mun enforce schema t u** 

```sql
CREATE TABLE finance.bronze.transactions (
  transaction_id  BIGINT,
  customer_id     BIGINT,
  amount          DOUBLE,
  status          STRING,
  created_at      TIMESTAMP
)
USING DELTA;
-- USING DELTA l default trong Databricks, c th b qua
-- nhng nn vit r  c code d hiu hn
```
**CCH 2 -- CREATE TABLE AS SELECT (CTAS)**
Dng khi mun to bng mi t kt qu ca mt query. Schema c t ng suy ra t d liu 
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
-- Bng mi c to v data c insert ngay trong 1 lnh
-- Schema t suy ra: customer_id BIGINT, total_spent DOUBLE, ...
```
**CCH 3 -- CREATE OR REPLACE TABLE** 
Dng khi mun to bng t u nu  tn ti -- thay th c schema ln data. Hay dng trong mi trng dev/staging khi chy li script nhiu ln 
```sql 
CREATE OR REPLACE TABLE finance.gold.monthly_summary
AS
SELECT
  DATE_TRUNC('month', created_at) AS month,
  SUM(amount)                     AS total_revenue
FROM finance.silver.transactions
GROUP BY 1;
-- Nu bng monthly_summary  tn ti  xa v to li
-- Nu cha tn ti  to mi bnh thng
```
*khng ging vi **DROP TABLE** ri **CREATE TABLE** : **CREATE OR REPLACE** giu nguyn permissions c GRANT trn bng c, khng mt quyn truy cp* 
## Views - 3 loi v khi no dng 
View khng lu data -- ch lu cu query. Mi ln SELECT vo view, Databricks chy li query  
**Regular View -- tn ti lu di, dng chung c** 
```sql 
CREATE VIEW finance.gold.vw_active_customers
AS
SELECT *
FROM finance.silver.customers
WHERE is_active = true
  AND last_login > CURRENT_DATE - INTERVAL 90 DAYS;

-- Dng nh bng thng
SELECT * FROM finance.gold.vw_active_customers;
```
Temporary View -- ch sng trong session hin ti, t mt khi ng notebook 
```sql 
CREATE TEMP VIEW tmp_large_orders
AS
SELECT * FROM finance.silver.transactions
WHERE amount > 5000;

-- Khng c catalog.schema prefix v khng c persist
SELECT COUNT(*) FROM tmp_large_orders;
```
Global Temporary View -- sng trong ton b Spark session, dng c gia cc notebook trong cng cluster, nhng mt khi cluster restart 
```sql 
CREATE GLOBAL TEMP VIEW global_tmp_summary
AS SELECT ...;

-- Phi dng prefix c bit khi query
SELECT * FROM global_temp.global_tmp_summary;
--             
--             prefix bt buc
```

<svg width="680" height="260" viewBox="0 0 680 260" xmlns="http://www.w3.org/2000/svg" font-family="sans-serif">

  <!-- Background -->
  <rect width="680" height="260" fill="#ffffff" rx="12"/>

  <!-- Header row -->
  <rect x="40" y="30" width="140" height="36" rx="4" fill="#f1efe8" stroke="#888780" stroke-width="0.5"/>
  <text x="110" y="48" text-anchor="middle" dominant-baseline="central" font-size="14" font-weight="500" fill="#2c2c2a">Loi View</text>

  <rect x="192" y="30" width="140" height="36" rx="4" fill="#f1efe8" stroke="#888780" stroke-width="0.5"/>
  <text x="262" y="48" text-anchor="middle" dominant-baseline="central" font-size="14" font-weight="500" fill="#2c2c2a">Lifetime</text>

  <rect x="344" y="30" width="140" height="36" rx="4" fill="#f1efe8" stroke="#888780" stroke-width="0.5"/>
  <text x="414" y="48" text-anchor="middle" dominant-baseline="central" font-size="14" font-weight="500" fill="#2c2c2a">Scope</text>

  <rect x="496" y="30" width="154" height="36" rx="4" fill="#f1efe8" stroke="#888780" stroke-width="0.5"/>
  <text x="573" y="48" text-anchor="middle" dominant-baseline="central" font-size="14" font-weight="500" fill="#2c2c2a">Prefix khi dng</text>

  <!-- Row 1: Regular View (Teal) -->
  <rect x="40" y="78" width="140" height="48" rx="4" fill="#E1F5EE" stroke="#0F6E56" stroke-width="0.5"/>
  <text x="110" y="96" text-anchor="middle" dominant-baseline="central" font-size="14" font-weight="500" fill="#085041">Regular View</text>
  <text x="110" y="114" text-anchor="middle" dominant-baseline="central" font-size="12" fill="#0F6E56">CREATE VIEW</text>

  <rect x="192" y="78" width="140" height="48" rx="4" fill="#f1efe8" stroke="#b4b2a9" stroke-width="0.5"/>
  <text x="262" y="102" text-anchor="middle" dominant-baseline="central" font-size="12" fill="#5f5e5a">Vnh vin</text>

  <rect x="344" y="78" width="140" height="48" rx="4" fill="#f1efe8" stroke="#b4b2a9" stroke-width="0.5"/>
  <text x="414" y="102" text-anchor="middle" dominant-baseline="central" font-size="12" fill="#5f5e5a">Mi session / user</text>

  <rect x="496" y="78" width="154" height="48" rx="4" fill="#f1efe8" stroke="#b4b2a9" stroke-width="0.5"/>
  <text x="573" y="102" text-anchor="middle" dominant-baseline="central" font-size="12" fill="#5f5e5a">catalog.schema.view</text>

  <!-- Row 2: Temp View (Amber) -->
  <rect x="40" y="138" width="140" height="48" rx="4" fill="#FAEEDA" stroke="#854F0B" stroke-width="0.5"/>
  <text x="110" y="156" text-anchor="middle" dominant-baseline="central" font-size="14" font-weight="500" fill="#633806">Temp View</text>
  <text x="110" y="174" text-anchor="middle" dominant-baseline="central" font-size="12" fill="#854F0B">CREATE TEMP VIEW</text>

  <rect x="192" y="138" width="140" height="48" rx="4" fill="#f1efe8" stroke="#b4b2a9" stroke-width="0.5"/>
  <text x="262" y="162" text-anchor="middle" dominant-baseline="central" font-size="12" fill="#5f5e5a">Ht khi ng session</text>

  <rect x="344" y="138" width="140" height="48" rx="4" fill="#f1efe8" stroke="#b4b2a9" stroke-width="0.5"/>
  <text x="414" y="162" text-anchor="middle" dominant-baseline="central" font-size="12" fill="#5f5e5a">Session hin ti</text>

  <rect x="496" y="138" width="154" height="48" rx="4" fill="#f1efe8" stroke="#b4b2a9" stroke-width="0.5"/>
  <text x="573" y="162" text-anchor="middle" dominant-baseline="central" font-size="12" fill="#5f5e5a">tn view trc tip</text>

  <!-- Row 3: Global Temp View (Coral) -->
  <rect x="40" y="198" width="140" height="48" rx="4" fill="#FAECE7" stroke="#993C1D" stroke-width="0.5"/>
  <text x="110" y="213" text-anchor="middle" dominant-baseline="central" font-size="14" font-weight="500" fill="#712B13">Global Temp</text>
  <text x="110" y="231" text-anchor="middle" dominant-baseline="central" font-size="12" fill="#993C1D">CREATE GLOBAL TEMP</text>

  <rect x="192" y="198" width="140" height="48" rx="4" fill="#f1efe8" stroke="#b4b2a9" stroke-width="0.5"/>
  <text x="262" y="222" text-anchor="middle" dominant-baseline="central" font-size="12" fill="#5f5e5a">Ht khi cluster tt</text>

  <rect x="344" y="198" width="140" height="48" rx="4" fill="#f1efe8" stroke="#b4b2a9" stroke-width="0.5"/>
  <text x="414" y="222" text-anchor="middle" dominant-baseline="central" font-size="12" fill="#5f5e5a">C cluster</text>

  <rect x="496" y="198" width="154" height="48" rx="4" fill="#f1efe8" stroke="#b4b2a9" stroke-width="0.5"/>
  <text x="573" y="222" text-anchor="middle" dominant-baseline="central" font-size="12" fill="#5f5e5a">global_temp.view</text>

</svg>

## DROP TABLE v DROP SCHEMA -- cn thn vi managed vs external 
```sql 
-- Managed table: DROP xa c metadata ln data vt l
DROP TABLE finance.bronze.transactions;
--  File Parquet trn storage b xa hon ton, khng khi phc c

-- External table: DROP ch xa metadata trong Unity Catalog
DROP TABLE finance.bronze.transactions_ext;
--  Metadata b xa khi catalog
--  File trn s3://my-bucket/transactions/ VN CN NGUYN
```
Tng t vi DROP SCHEMA -- nu schema c bng bn trong: 
```sql
-- S bo li nu schema cn cha tables
DROP SCHEMA finance.bronze;
-- Error: Schema is not empty

-- Phi dng CASCADE  xa schema cng tt c objects bn trong
DROP SCHEMA finance.bronze CASCADE;
-- Cc k nguy him vi managed tables  xa ht data lun
```
DESCRIBE -- xem thng tin ca bng 
```sql 
-- Xem schema (tn ct, kiu d liu)
DESCRIBE TABLE finance.silver.customers;

-- Xem thm metadata: location, format, partition columns
DESCRIBE TABLE EXTENDED finance.silver.customers;
-- Output thm: Type (MANAGED/EXTERNAL), Location, Provider (delta)

-- Xem lch s thay i ca Delta table
DESCRIBE HISTORY finance.silver.customers;
-- Output: version, timestamp, operation, operationParameters
-- y l nn tng  hiu Time Travel  section sau
```
