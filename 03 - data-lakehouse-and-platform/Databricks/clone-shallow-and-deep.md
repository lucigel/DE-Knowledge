`CLONE` tạo ra một bản sao của Delta table. Dùng khi cần thử nghiệm transformation mà không muốn ảnh hưởng bảng gốc, hoặc tạo bảng backup nhanh.

Có hai loại với cách hoạt động hoàn toàn khác nhau:
### Deep Clone — sao chép toàn bộ

```sql
-- Deep clone: copy cả metadata lẫn toàn bộ data files
CREATE TABLE finance.dev.transactions_backup
DEEP CLONE finance.silver.transactions;

-- Sau lệnh này:
-- → Toàn bộ file Parquet được copy sang location mới
-- → Schema, properties, constraints đều được copy
-- → Bảng mới HOÀN TOÀN ĐỘC LẬP với bảng gốc
-- → Thay đổi ở bảng gốc KHÔNG ảnh hưởng bản clone
-- → Chiếm storage = bảng gốc (tốn nhiều)
```

Dùng khi: cần backup thật sự, cần môi trường test hoàn toàn tách biệt với production.

---

### Shallow Clone — chỉ sao chép metadata

```sql
-- Shallow clone: chỉ copy metadata, KHÔNG copy data files
CREATE TABLE finance.dev.transactions_test
SHALLOW CLONE finance.silver.transactions;

-- Sau lệnh này:
-- → Chỉ copy transaction log (_delta_log)
-- → Data files vẫn trỏ về location của bảng GỐC
-- → Tạo gần như ngay lập tức, không tốn storage
-- → Ghi vào bản clone → tạo files mới riêng (copy-on-write)
-- → Bảng gốc bị VACUUM → files của shallow clone có thể bị mất!
```

Dùng khi: cần test nhanh, thử nghiệm transformation, không cần giữ lâu dài.
![[CloneObject.png]]
### CLONE cho incremental update

```sql
-- Clone rất hay dùng để sync dữ liệu mới từ gốc vào bản clone
CREATE TABLE dev.transactions_backup
DEEP CLONE silver.transactions;

-- Sau một tuần, bảng gốc có thêm data mới
-- Chạy lại lệnh tương tự để sync thêm phần mới
CREATE OR REPLACE TABLE dev.transactions_backup
DEEP CLONE silver.transactions;
-- Chỉ copy phần THAY ĐỔI — không copy lại toàn bộ
-- Delta tự phát hiện version nào chưa được clone
```

---

> **Exam tips:**
> 
> 1. **Deep clone** = copy cả data, độc lập hoàn toàn, tốn storage gấp đôi
> 2. **Shallow clone** = chỉ copy metadata, trỏ về data gốc, gần như miễn phí storage
> 3. Shallow clone bị ảnh hưởng nếu bảng gốc chạy **VACUUM** — file bị xóa thì shallow clone mất data
> 4. Cả hai loại đều copy **schema, constraints, properties** của bảng gốc
> 5. CLONE hỗ trợ **incremental sync** — chạy lại lệnh chỉ copy phần thay đổi