Trong thc t, d liu khng ch n theo mt chiu. H thng ngun lin tc gi cc bn ghi mi ln bn ghi  tn ti nhng  b thay i. V d: bng customers hm nay nhn c 1000 records (c 700 khch hng mi, 300 khch hng c va i a ch). Nu dng INSERT thng thng th 300 records c b duplicate. Nu DELETE ri INSERT li th tn km v khng an ton. 
MERGE INTO gii quyt c hai trong 1 lnh duy nht - gi l upsert (update + insert)
Syntax 
```sql 
MERGE INTO target_table AS target        -- bng ch (Silver/Gold)
USING source_table AS source             -- bng ngun (Bronze hoc staging)
ON target.id = source.id                 -- iu kin khp

WHEN MATCHED THEN                        -- khi tm thy record trng
  UPDATE SET
    target.name    = source.name,
    target.email   = source.email,
    target.updated = source.updated

WHEN NOT MATCHED THEN                    -- khi khng tm thy  record mi
  INSERT (id, name, email, updated)
  VALUES (source.id, source.name, source.email, source.updated);
```
gii thch: Vi mi record trong source, tm record tng ng trong target theo iu kin ON. Nu tm thy th UPDATE, nu khng tm thy th INSERT
### Cc bin th vi cu lnh MERGE INTO 
TH1: Ch update mt s ct, khng phi tt c: 
```sql 
MERGE INTO finance.silver.customers AS target
USING finance.bronze.customers_raw AS source
ON target.customer_id = source.customer_id

WHEN MATCHED AND source.updated_at > target.updated_at THEN
  -- Thm iu kin: ch update khi source mi hn target
  -- Trnh ghi  d liu mi hn bng d liu c hn
  UPDATE SET
    target.email      = source.email,
    target.address    = source.address,
    target.updated_at = source.updated_at

WHEN NOT MATCHED THEN
  INSERT *;
  -- INSERT * = insert tt c ct, source v target phi cng schema
```
TH2: trng hp soft delete 
```sql 
MERGE INTO finance.silver.customers AS target
USING finance.bronze.customers_raw AS source
ON target.customer_id = source.customer_id

WHEN MATCHED AND source.is_deleted = true THEN
  -- Khng xa tht, ch nh du is_active = false
  UPDATE SET target.is_active = false

WHEN MATCHED AND source.is_deleted = false THEN
  UPDATE SET *

WHEN NOT MATCHED AND source.is_deleted = false THEN
  INSERT *;
  -- Khng insert record  b xa t u
```
TH3: Dng subquery thay v bng trc tip lm source 
```sql 
MERGE INTO finance.silver.transactions AS target
USING (
  -- Source l kt qu ca mt query, khng phi bng c nh
  SELECT *
  FROM finance.bronze.transactions
  WHERE DATE(created_at) = CURRENT_DATE   -- ch ly d liu hm nay
) AS source
ON target.transaction_id = source.transaction_id

WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;
```
![[MergeInto.png]]
WHEN NOTE MATCHED BY SOURCE, ngoi MATCHED v NOT MATCHED, Delta lake cn h tr 
```sql 
MERGE INTO target USING source ON target.id = source.id

WHEN MATCHED THEN UPDATE SET *

WHEN NOT MATCHED BY TARGET THEN  -- c trong source, khng c trong target  INSERT
  INSERT *

WHEN NOT MATCHED BY SOURCE THEN   -- c trong target, khng c trong source thng DELETE
  DELETE;
  -- Dng khi source l "full snapshot"  mun target lun phn nh ng source
  -- Nguy him nu source ch l incremental load  s xa nhm records c
```

---

> **Exam tips cho MERGE INTO:**
> 1. `MERGE INTO` lun l **atomic**  hoc thnh cng ton b, hoc rollback hon ton
> 2. Mt record trong source ch c match **ti a 1 record** trong target  nu ON condition cho ra nhiu matches th li
> 3. `INSERT *` ch dng c khi source v target c **cng tn ct**  khc tn phi lit k r
> 4. `NOT MATCHED BY SOURCE` ch c trong Delta Lake, khng c trong SQL chun  exam Databricks hay hi ci ny

## Other 
source of truth c 2 loi cn ch  l 
- incremental: bng  sourcee l nhng record thay i hoc mi so vi bng target 
- full snapshot: ton b bng ang tn ti