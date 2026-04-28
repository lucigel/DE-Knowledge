Mỗi khi thực hiện bất kỳ thao tác nào trên Delta table - INSERT, UPDATE, DELETE, MERGE - Delta lake không xóa file cũ ngay lập tức. Thay vào đó nó ghi thêm một entry mới vào *transaction log* (`_delta_log/`), đánh số version tăng dần. 
```sql
_delta_log/ 
	00000000000000000000.json ← version 0: CREATE TABLE 
	00000000000000000001.json ← version 1: INSERT 1000 rows     00000000000000000002.json ← version 2: UPDATE 50 rows 
	00000000000000000003.json ← version 3: DELETE 10 rows 00000000000000000004.json ← version 4: MERGE (300 updates, 700 inserts
```
vì file dữ liệu cũ vẫn còn, nên có thể quay về bất kỳ version nào 
## Cách query dữ liệu trong quá khứ 
Cách 1: Theo version Number 
```sql 
-- Xem dữ liệu tại version 2 (trước khi DELETE)
SELECT * FROM finance.silver.customers VERSION AS OF 2;

-- Đếm xem version 1 có bao nhiêu records
SELECT COUNT(*) FROM finance.silver.customers VERSION AS OF 1;
```
CÁCH 2: Theo Timestamp 
```sql 
-- Xem dữ liệu tại một thời điểm cụ thể
SELECT * FROM finance.silver.customers
TIMESTAMP AS OF '2024-01-15 09:00:00';

-- Hoặc dùng biểu thức thời gian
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
DESCRIBE HISTORY -- xem toàn bộ lịch sử 
Trước khi Time Travel, bạn cần biết có những version nào 
```sql 
DESCRIBE HISTORY finance.silver.customers
```
Output trả về một bảng: 

| version | timestamp        | operation    | operationParameters             |
| ------- | ---------------- | ------------ | ------------------------------- |
| 4       | 2024-01-20 10:30 | MERGE        | numTargetRowsUpdated: 300       |
| 3       | 2024-01-19 08:00 | DELETE       | predicate: [status='cancelled'] |
| 2       | 2024-01-18 14:00 | UPDATE       | predicate: [city='HCM']         |
| 1       | 2024-01-17 09:00 | WRITE        | mode: Append                    |
| 0       | 2024-01-15 11:00 | CREATE TABLE |                                 |
RESTORE - khôi phục bảng về version cũ 
Time Travel chỉ cho bạn đọc dữ liệu cũ. Nếu muốn khôi phục bảng hiện tại về trạng thái cũ phải dùng RESTORE 
```sql 
-- Khôi phục về version 2 (trước khi có DELETE nhầm ở version 3)
RESTORE TABLE finance.silver.customers TO VERSION AS OF 2;

-- Hoặc khôi phục theo timestamp
RESTORE TABLE finance.silver.customers TO TIMESTAMP AS OF '2024-01-18 13:59:00';
```

Sau khi RESTORE, bảng sẽ có thêm một **version mới** trong transaction log — RESTORE không xóa lịch sử, nó chỉ thêm vào.
```sql
version 5: RESTORE (to version 2)   ← version mới, nhưng data = version 2
```

![[TimeTravel.png]]
## VACCUM 
Time Travel hoạt động được vì file cũ chưa bị xóa. Nhưng nếu chạy lệnh VACCUM, các file cũ hơn ngưỡng retention (threshold time) sẽ bị xóa vĩnh viễn
```sql 
-- VACUUM xóa file cũ hơn 7 ngày (default)
VACUUM finance.silver.customers;

-- Sau lệnh này, không thể Time Travel về version
-- nào có file đã bị VACUUM xóa mất
SELECT * FROM finance.silver.customers VERSION AS OF 1;
-- Error: version 1 không còn files để đọc
```
Mặc định Delta Lake giữ file trong 30 ngày - nhưng VACCUM chỉ giữ 7 ngày nếu không cấu hình gì thêm. Đây là điểm hay bị nhầm 
```sql 
-- Tăng retention lên 30 ngày trước khi VACUUM
ALTER TABLE finance.silver.customers
SET TBLPROPERTIES ('delta.deletedFileRetentionDuration' = 'interval 30 days');

VACUUM finance.silver.customers RETAIN 30 HOURS;
--                                      ──────────
--                             không thể thấp hơn 168 giờ (7 ngày)
--                             trừ khi tắt safety check
```
