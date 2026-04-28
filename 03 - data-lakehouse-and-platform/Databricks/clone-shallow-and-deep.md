`CLONE` to ra mt bn sao ca Delta table. Dng khi cn th nghim transformation m khng mun nh hng bng gc, hoc to bng backup nhanh.

C hai loi vi cch hot ng hon ton khc nhau:
### Deep Clone  sao chp ton b

```sql
-- Deep clone: copy c metadata ln ton b data files
CREATE TABLE finance.dev.transactions_backup
DEEP CLONE finance.silver.transactions;

-- Sau lnh ny:
--  Ton b file Parquet c copy sang location mi
--  Schema, properties, constraints u c copy
--  Bng mi HON TON C LP vi bng gc
--  Thay i  bng gc KHNG nh hng bn clone
--  Chim storage = bng gc (tn nhiu)
```

Dng khi: cn backup tht s, cn mi trng test hon ton tch bit vi production.

---

### Shallow Clone  ch sao chp metadata

```sql
-- Shallow clone: ch copy metadata, KHNG copy data files
CREATE TABLE finance.dev.transactions_test
SHALLOW CLONE finance.silver.transactions;

-- Sau lnh ny:
--  Ch copy transaction log (_delta_log)
--  Data files vn tr v location ca bng GC
--  To gn nh ngay lp tc, khng tn storage
--  Ghi vo bn clone  to files mi ring (copy-on-write)
--  Bng gc b VACUUM  files ca shallow clone c th b mt!
```

Dng khi: cn test nhanh, th nghim transformation, khng cn gi lu di.
![[CloneObject.png]]
### CLONE cho incremental update

```sql
-- Clone rt hay dng  sync d liu mi t gc vo bn clone
CREATE TABLE dev.transactions_backup
DEEP CLONE silver.transactions;

-- Sau mt tun, bng gc c thm data mi
-- Chy li lnh tng t  sync thm phn mi
CREATE OR REPLACE TABLE dev.transactions_backup
DEEP CLONE silver.transactions;
-- Ch copy phn THAY I  khng copy li ton b
-- Delta t pht hin version no cha c clone
```

---

> **Exam tips:**
> 
> 1. **Deep clone** = copy c data, c lp hon ton, tn storage gp i
> 2. **Shallow clone** = ch copy metadata, tr v data gc, gn nh min ph storage
> 3. Shallow clone b nh hng nu bng gc chy **VACUUM**  file b xa th shallow clone mt data
> 4. C hai loi u copy **schema, constraints, properties** ca bng gc
> 5. CLONE h tr **incremental sync**  chy li lnh ch copy phn thay i