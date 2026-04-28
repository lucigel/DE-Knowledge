Mi khi thc hin bt k thao tc no trn Delta table - INSERT, UPDATE, DELETE, MERGE - Delta lake khng xa file c ngay lp tc. Thay vo  n ghi thm mt entry mi vo *transaction log* (`_delta_log/`), nh s version tng dn. 
```sql
_delta_log/ 
	00000000000000000000.json  version 0: CREATE TABLE 
	00000000000000000001.json  version 1: INSERT 1000 rows     00000000000000000002.json  version 2: UPDATE 50 rows 
	00000000000000000003.json  version 3: DELETE 10 rows 00000000000000000004.json  version 4: MERGE (300 updates, 700 inserts
```
v file d liu c vn cn, nn c th quay v bt k version no 
## Cch query d liu trong qu kh 
Cch 1: Theo version Number 
```sql 
-- Xem d liu ti version 2 (trc khi DELETE)
SELECT * FROM finance.silver.customers VERSION AS OF 2;

-- m xem version 1 c bao nhiu records
SELECT COUNT(*) FROM finance.silver.customers VERSION AS OF 1;
```
CCH 2: Theo Timestamp 
```sql 
-- Xem d liu ti mt thi im c th
SELECT * FROM finance.silver.customers
TIMESTAMP AS OF '2024-01-15 09:00:00';

-- Hoc dng biu thc thi gian
SELECT * FROM finance.silver.customers
TIMESTAMP AS OF CURRENT_TIMESTAMP - INTERVAL 2 DAYS;
```
Trong Pyspark 
```python 
# Theo version
df = spark.read.format("delta") \
    .option("versionAsOf", 2) \
    .load("s3://bucket/finance/silver/customers")

# Theo timestamp
df = spark.read.format("delta") \
    .option("timestampAsOf", "2024-01-15") \
    .load("s3://bucket/finance/silver/customers")
```
DESCRIBE HISTORY -- xem ton b lch s 
Trc khi Time Travel, bn cn bit c nhng version no 
```sql 
DESCRIBE HISTORY finance.silver.customers
```
Output tr v mt bng: 

| version | timestamp        | operation    | operationParameters             |
| ------- | ---------------- | ------------ | ------------------------------- |
| 4       | 2024-01-20 10:30 | MERGE        | numTargetRowsUpdated: 300       |
| 3       | 2024-01-19 08:00 | DELETE       | predicate: [status='cancelled'] |
| 2       | 2024-01-18 14:00 | UPDATE       | predicate: [city='HCM']         |
| 1       | 2024-01-17 09:00 | WRITE        | mode: Append                    |
| 0       | 2024-01-15 11:00 | CREATE TABLE |                                 |
RESTORE - khi phc bng v version c 
Time Travel ch cho bn c d liu c. Nu mun khi phc bng hin ti v trng thi c phi dng RESTORE 
```sql 
-- Khi phc v version 2 (trc khi c DELETE nhm  version 3)
RESTORE TABLE finance.silver.customers TO VERSION AS OF 2;

-- Hoc khi phc theo timestamp
RESTORE TABLE finance.silver.customers TO TIMESTAMP AS OF '2024-01-18 13:59:00';
```

Sau khi RESTORE, bng s c thm mt **version mi** trong transaction log  RESTORE khng xa lch s, n ch thm vo.
```sql
version 5: RESTORE (to version 2)    version mi, nhng data = version 2
```

![[TimeTravel.png]]
## VACCUM 
Time Travel hot ng c v file c cha b xa. Nhng nu chy lnh VACCUM, cc file c hn ngng retention (threshold time) s b xa vnh vin
```sql 
-- VACUUM xa file c hn 7 ngy (default)
VACUUM finance.silver.customers;

-- Sau lnh ny, khng th Time Travel v version
-- no c file  b VACUUM xa mt
SELECT * FROM finance.silver.customers VERSION AS OF 1;
-- Error: version 1 khng cn files  c
```
Mc nh Delta Lake gi file trong 30 ngy - nhng VACCUM ch gi 7 ngy nu khng cu hnh g thm. y l im hay b nhm 
```sql 
-- Tng retention ln 30 ngy trc khi VACUUM
ALTER TABLE finance.silver.customers
SET TBLPROPERTIES ('delta.deletedFileRetentionDuration' = 'interval 30 days');

VACUUM finance.silver.customers RETAIN 30 HOURS;
--                                      
--                             khng th thp hn 168 gi (7 ngy)
--                             tr khi tt safety check
```
