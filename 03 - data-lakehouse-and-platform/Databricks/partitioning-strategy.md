## Partitioning l g v ti sao quan trng?

Partitioning chia bng thnh cc **th mc con** trn storage theo gi tr ca mt ct. Khi query c filter trn ct , Spark ch c ng partition cn thit  b qua hon ton phn cn li.

```
finance/silver/transactions/
   date=2024-01-01/
       part-0001.parquet
       part-0002.parquet
   date=2024-01-02/
       part-0001.parquet
   date=2024-01-03/
        part-0001.parquet

-- Query ny ch c 1 th mc, b qua 2 th mc cn li
SELECT * FROM transactions WHERE date = '2024-01-01';
```

---

### Cch to partitioned table

````sql
-- To bng vi partition theo date
CREATE TABLE finance.silver.transactions (
  transaction_id  BIGINT,
  customer_id     BIGINT,
  amount          DOUBLE,
  status          STRING,
  date            DATE          -- ct dng  partition
)
PARTITIONED BY (date);          -- khai bo partition column

-- Ghi data vo  t ng to th mc theo date
INSERT INTO finance.silver.transactions
VALUES (1, 101, 500.0, 'completed', '2024-01-01');
```

---

### Chn ct partition nh th no?

y l quyt nh quan trng nht khi thit k bng  chn sai th t hn khng partition:
```
Ct tt  partition:          Ct khng nn partition:
 date, year, month             customer_id (qu nhiu gi tr)
 region (vd: VN, SG, US)      transaction_id (unique  mi record 1 folder)
 status (vd: active/inactive)  amount (continuous value)
 event_type (vd: click/buy)    name (free text)
````

Nguyn tc: ct partition nn c **cardinality thp** (t gi tr unique) v **thng xut hin trong WHERE**.

---

### Partition Pruning  c ch b qua partition

sql

```sql
-- Spark c TT C partitions  khng c pruning
SELECT * FROM transactions
WHERE amount > 1000;             -- amount khng phi partition column

-- Spark ch c partition date=2024-01-01  pruning hot ng
SELECT * FROM transactions
WHERE date = '2024-01-01'        -- ng partition column
  AND amount > 1000;
```

---

### Over-partitioning  ci by hay gp nht

```sql
-- BAD: partition theo customer_id  1 triu customer = 1 triu th mc
CREATE TABLE transactions
PARTITIONED BY (customer_id);
--  1 triu th mc, mi th mc vi KB
--  Small file problem nghim trng hn khng partition
--  Query lit metadata ca 1 triu th mc rt chm

-- GOOD: partition theo date, ZORDER theo customer_id
CREATE TABLE transactions
PARTITIONED BY (date);

OPTIMIZE transactions ZORDER BY (customer_id);
--  Vi chc partition theo ngy
--  Trong mi partition, data sp xp theo customer_id
--  Query WHERE date AND customer_id u nhanh
```

> **Exam tips:**
> 
> 1. Partition column nn c **cardinality thp**  vi chc n vi trm gi tr unique l l tng
> 2. Over-partitioning (qu nhiu partition nh) cn t hn khng partition
> 3. Kt hp partition + ZORDER: partition cho **filter coarse-grained** (ngy, thng), ZORDER cho **filter fine-grained** (customer_id)
> 4. **Khng th thay i partition column** sau khi to bng  phi to li bng mi