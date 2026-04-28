## Small file problem 
Mỗi lần ghi vào Delta table -- đặc biệt khi streaming hoặc MERGE liên tục -> Delta tạo ra nhiều file parquet nhỏ. Càng nhiều file nhỏ, query cảng chậm vì Spark phải mở hàng nghìn file thay vì vài file lướn 
```plantext
Sau 1000 lần MERGE:
  part-00001.parquet  (12 KB)
  part-00002.parquet  (8 KB)
  part-00003.parquet  (15 KB)
  ... × 997 files nữa
→ Query scan 1000 files = rất chậm
```
OPTIMIZE - gộp file nhỏ thành file lướn 
```SQL 
-- Gộp tất cả small files thành files ~1GB
OPTIMIZE finance.silver.transactions;

-- Sau OPTIMIZE:
--   part-00001.parquet  (980 MB)
--   part-00002.parquet  (1.02 GB)
-- → Query chỉ cần scan 2 files thay vì 1000
```
Optimizer chạy không ảnh hưởng đến kết quả query - chỉ tổ chức lại file vật lý
## ZORDER - sắp xếp data bên trong file để query nhanh hơn 
OPTIMIZE gộp file lại, nhưng data bên trong vẫn lộn xộn. ZORDER sắp xếp data theo cột bạn chỉ định — giúp Spark **bỏ qua** các file không liên quan khi query (data skipping).
```sql 
-- OPTIMIZE + ZORDER kết hợp trong 1 lệnh
OPTIMIZE finance.silver.transactions
ZORDER BY (customer_id, transaction_date);
-- Sắp xếp data theo customer_id trước, rồi transaction_date
-- Khi query WHERE customer_id = 123, Spark biết chính xác
-- file nào chứa data của customer đó → bỏ qua file còn lại

-- Sau ZORDER, query này nhanh hơn rất nhiều:
SELECT * FROM finance.silver.transactions
WHERE customer_id = 123
  AND transaction_date >= '2024-01-01';
```
**Chọn cột ZORDER như thế nào?** — Dùng cột thường xuất hiện trong `WHERE` hoặc `JOIN ON`. Không nên ZORDER quá nhiều cột — hiệu quả giảm dần.
## VACCUM - dọn dẹp file cũ để tiết kiệm storage 
Sau OPTIMIZE, các file nhỏ cũ vẫn còn đó (Delta không xóa ngay để Time Travel hoạt động). VACUUM dọn dẹp những file này:
```sql 
-- Xóa file cũ hơn 7 ngày (default retention)
VACUUM finance.silver.transactions;

-- Chỉ định rõ retention
VACUUM finance.silver.transactions RETAIN 168 HOURS;
-- 168 giờ = 7 ngày = minimum cho phép

-- Xem trước sẽ xóa file nào (DRY RUN — không xóa thật)
VACUUM finance.silver.transactions DRY RUN;
```
**Không thể set dưới 168 giờ** (7 ngày) trừ khi tắt safety check — Databricks block để tránh phá Time Travel.
![[OptimizeStorage.png]]
