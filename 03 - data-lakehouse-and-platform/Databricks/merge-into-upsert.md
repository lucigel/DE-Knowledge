Trong thực tế, dữ liệu không chỉ đến theo một chiều. Hệ thống nguồn liên tục gửi các bản ghi mới lẫn bản ghi đã tồn tại nhưng đã bị thay đổi. Ví dụ: bảng customers hôm nay nhận được 1000 records (có 700 khách hàng mới, 300 khách hàng cũ vừa đổi địa chỉ). Nếu dùng INSERT thông thường thì 300 records cũ bị duplicate. Nếu DELETE rồi INSERT lại thì tốn kém và không an toàn. 
MERGE INTO giải quyết cả hai trong 1 lệnh duy nhất - gọi là upsert (update + insert)
Syntax 
```sql 
MERGE INTO target_table AS target        -- bảng đích (Silver/Gold)
USING source_table AS source             -- bảng nguồn (Bronze hoặc staging)
ON target.id = source.id                 -- điều kiện khớp

WHEN MATCHED THEN                        -- khi tìm thấy record trùng
  UPDATE SET
    target.name    = source.name,
    target.email   = source.email,
    target.updated = source.updated

WHEN NOT MATCHED THEN                    -- khi không tìm thấy → record mới
  INSERT (id, name, email, updated)
  VALUES (source.id, source.name, source.email, source.updated);
```
giải thích: Với mỗi record trong source, tìm record tương ứng trong target theo điêu kiện ON. Nếu tìm thấy thì UPDATE, nếu không tìm thấy thì INSERT
### Các biến thể với câu lệnh MERGE INTO 
TH1: Chỉ update một số cột, không phải tất cả: 
```sql 
MERGE INTO finance.silver.customers AS target
USING finance.bronze.customers_raw AS source
ON target.customer_id = source.customer_id

WHEN MATCHED AND source.updated_at > target.updated_at THEN
  -- Thêm điều kiện: chỉ update khi source mới hơn target
  -- Tránh ghi đè dữ liệu mới hơn bằng dữ liệu cũ hơn
  UPDATE SET
    target.email      = source.email,
    target.address    = source.address,
    target.updated_at = source.updated_at

WHEN NOT MATCHED THEN
  INSERT *;
  -- INSERT * = insert tất cả cột, source và target phải cùng schema
```
TH2: trường hợp soft delete 
```sql 
MERGE INTO finance.silver.customers AS target
USING finance.bronze.customers_raw AS source
ON target.customer_id = source.customer_id

WHEN MATCHED AND source.is_deleted = true THEN
  -- Không xóa thật, chỉ đánh dấu is_active = false
  UPDATE SET target.is_active = false

WHEN MATCHED AND source.is_deleted = false THEN
  UPDATE SET *

WHEN NOT MATCHED AND source.is_deleted = false THEN
  INSERT *;
  -- Không insert record đã bị xóa từ đầu
```
TH3: Dùng subquery thay vì bảng trực tiếp làm source 
```sql 
MERGE INTO finance.silver.transactions AS target
USING (
  -- Source là kết quả của một query, không phải bảng cố định
  SELECT *
  FROM finance.bronze.transactions
  WHERE DATE(created_at) = CURRENT_DATE   -- chỉ lấy dữ liệu hôm nay
) AS source
ON target.transaction_id = source.transaction_id

WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;
```
![[MergeInto.png]]
WHEN NOTE MATCHED BY SOURCE, ngoài MATCHED và NOT MATCHED, Delta lake còn hỗ trợ 
```sql 
MERGE INTO target USING source ON target.id = source.id

WHEN MATCHED THEN UPDATE SET *

WHEN NOT MATCHED BY TARGET THEN  -- có trong source, không có trong target → INSERT
  INSERT *

WHEN NOT MATCHED BY SOURCE THEN   -- có trong target, không có trong source thường DELETE
  DELETE;
  -- Dùng khi source là "full snapshot" — muốn target luôn phản ánh đúng source
  -- Nguy hiểm nếu source chỉ là incremental load → sẽ xóa nhầm records cũ
```

---

> **Exam tips cho MERGE INTO:**
> 1. `MERGE INTO` luôn là **atomic** — hoặc thành công toàn bộ, hoặc rollback hoàn toàn
> 2. Một record trong source chỉ được match **tối đa 1 record** trong target — nếu ON condition cho ra nhiều matches thì lỗi
> 3. `INSERT *` chỉ dùng được khi source và target có **cùng tên cột** — khác tên phải liệt kê rõ
> 4. `NOT MATCHED BY SOURCE` chỉ có trong Delta Lake, không có trong SQL chuẩn — exam Databricks hay hỏi cái này

## Other 
source of truth có 2 loại cần chú ý là 
- incremental: bảng ở sourcee là những record thay đổi hoặc mới so với bảng target 
- full snapshot: toàn bộ bảng đang tồn tại