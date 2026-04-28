# Time Travel & Restore

## ❓ Vấn đề Tool này giải quyết

Ai đó chạy `DELETE WHERE status='cancelled'` nhầm → xóa mất data quan trọng. Trong RDBMS truyền thống, data đã DELETE là mất vĩnh viễn (trừ khi có backup). Cần cách để **xem lại data tại bất kỳ thời điểm nào** và **khôi phục** nếu cần.

## ⚙️ Cách hoạt động

Delta Lake không xóa file cũ ngay. Mỗi operation (INSERT, UPDATE, DELETE, MERGE) tạo entry mới trong `_delta_log/`, đánh số version tăng dần. File cũ vẫn tồn tại → có thể đọc lại bất kỳ version nào.

```
_delta_log/
  00000000000000000000.json ← v0: CREATE TABLE
  00000000000000000001.json ← v1: INSERT 1000 rows
  00000000000000000002.json ← v2: UPDATE 50 rows
  00000000000000000003.json ← v3: DELETE 10 rows (nhầm!)
  00000000000000000004.json ← v4: MERGE
```

## 💻 Cú pháp / Code Examples

### Query dữ liệu quá khứ

```sql
-- Theo version number
SELECT * FROM finance.silver.customers VERSION AS OF 2;

-- Theo timestamp
SELECT * FROM finance.silver.customers
TIMESTAMP AS OF '2024-01-15 09:00:00';

-- Dùng biểu thức thời gian
SELECT * FROM finance.silver.customers
TIMESTAMP AS OF CURRENT_TIMESTAMP - INTERVAL 2 DAYS;
```

```python
# PySpark — theo version
df = spark.read.format("delta").option("versionAsOf", 2).load("s3://bucket/customers")

# PySpark — theo timestamp
df = spark.read.format("delta").option("timestampAsOf", "2024-01-15").load("s3://bucket/customers")
```

### DESCRIBE HISTORY — xem lịch sử

```sql
DESCRIBE HISTORY finance.silver.customers;
-- | version | timestamp        | operation | operationParameters              |
-- | 4       | 2024-01-20 10:30 | MERGE     | numTargetRowsUpdated: 300        |
-- | 3       | 2024-01-19 08:00 | DELETE    | predicate: [status='cancelled']  |
-- | 2       | 2024-01-18 14:00 | UPDATE    | predicate: [city='HCM']          |
```

### RESTORE — khôi phục bảng

```sql
-- Khôi phục về version 2 (trước DELETE nhầm ở v3)
RESTORE TABLE finance.silver.customers TO VERSION AS OF 2;

-- Hoặc theo timestamp
RESTORE TABLE finance.silver.customers TO TIMESTAMP AS OF '2024-01-18 13:59:00';

-- RESTORE tạo version MỚI — không xóa lịch sử
-- v5: RESTORE (to version 2) ← version mới, data = version 2
```

## ⚠️ Gotchas & Common Mistakes

- **Time Travel ≠ RESTORE:** Time Travel chỉ **đọc** data cũ. RESTORE **khôi phục** bảng hiện tại về trạng thái cũ.
- **RESTORE tạo version mới** — không xóa lịch sử, chỉ thêm vào.
- **VACUUM phá Time Travel:** Sau VACUUM, không thể Time Travel về versions có files đã bị xóa.
- **Retention mặc định:** Delta giữ files 30 ngày, nhưng VACUUM default xóa files > 7 ngày.

## 🔗 Related Notes

- [[optimize-zorder-vacuum]] — VACUUM ảnh hưởng Time Travel
- [[delta-lake-practice]] — DESCRIBE HISTORY để xem versions
- [[table-formats]] — Transaction log là nền tảng cho Time Travel

## 🧠 Quiz

**Q1: Time Travel khác RESTORE thế nào?**

<details>
<summary>👁️ Xem đáp án</summary>

Time Travel: chỉ **đọc** data tại version/timestamp cũ — bảng hiện tại không thay đổi. RESTORE: **khôi phục** bảng hiện tại về trạng thái cũ — tạo version mới trong transaction log với data của version cũ. RESTORE là write operation, Time Travel là read operation.

</details>

---
**Tags:** #data-engineering #lakehouse #databricks #delta-lake #time-travel #restore #tool #intermediate
