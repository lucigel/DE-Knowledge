## Partitioning là gì và tại sao quan trọng?

Partitioning chia bảng thành các **thư mục con** trên storage theo giá trị của một cột. Khi query có filter trên cột đó, Spark chỉ đọc đúng partition cần thiết — bỏ qua hoàn toàn phần còn lại.

```
finance/silver/transactions/
  ├── date=2024-01-01/
  │     part-0001.parquet
  │     part-0002.parquet
  ├── date=2024-01-02/
  │     part-0001.parquet
  └── date=2024-01-03/
        part-0001.parquet

-- Query này chỉ đọc 1 thư mục, bỏ qua 2 thư mục còn lại
SELECT * FROM transactions WHERE date = '2024-01-01';
```

---

### Cách tạo partitioned table

````sql
-- Tạo bảng với partition theo date
CREATE TABLE finance.silver.transactions (
  transaction_id  BIGINT,
  customer_id     BIGINT,
  amount          DOUBLE,
  status          STRING,
  date            DATE          -- cột dùng để partition
)
PARTITIONED BY (date);          -- khai báo partition column

-- Ghi data vào — tự động tạo thư mục theo date
INSERT INTO finance.silver.transactions
VALUES (1, 101, 500.0, 'completed', '2024-01-01');
```

---

### Chọn cột partition như thế nào?

Đây là quyết định quan trọng nhất khi thiết kế bảng — chọn sai thì tệ hơn không partition:
```
Cột tốt để partition:          Cột không nên partition:
✓ date, year, month            ✗ customer_id (quá nhiều giá trị)
✓ region (vd: VN, SG, US)     ✗ transaction_id (unique → mỗi record 1 folder)
✓ status (vd: active/inactive) ✗ amount (continuous value)
✓ event_type (vd: click/buy)   ✗ name (free text)
````

Nguyên tắc: cột partition nên có **cardinality thấp** (ít giá trị unique) và **thường xuất hiện trong WHERE**.

---

### Partition Pruning — cơ chế bỏ qua partition

sql

```sql
-- Spark đọc TẤT CẢ partitions — không có pruning
SELECT * FROM transactions
WHERE amount > 1000;             -- amount không phải partition column

-- Spark chỉ đọc partition date=2024-01-01 — pruning hoạt động
SELECT * FROM transactions
WHERE date = '2024-01-01'        -- đúng partition column
  AND amount > 1000;
```

---

### Over-partitioning — cái bẫy hay gặp nhất

```sql
-- BAD: partition theo customer_id — 1 triệu customer = 1 triệu thư mục
CREATE TABLE transactions
PARTITIONED BY (customer_id);
-- → 1 triệu thư mục, mỗi thư mục vài KB
-- → Small file problem nghiêm trọng hơn không partition
-- → Query liệt metadata của 1 triệu thư mục rất chậm

-- GOOD: partition theo date, ZORDER theo customer_id
CREATE TABLE transactions
PARTITIONED BY (date);

OPTIMIZE transactions ZORDER BY (customer_id);
-- → Vài chục partition theo ngày
-- → Trong mỗi partition, data sắp xếp theo customer_id
-- → Query WHERE date AND customer_id đều nhanh
```

> **Exam tips:**
> 
> 1. Partition column nên có **cardinality thấp** — vài chục đến vài trăm giá trị unique là lý tưởng
> 2. Over-partitioning (quá nhiều partition nhỏ) còn tệ hơn không partition
> 3. Kết hợp partition + ZORDER: partition cho **filter coarse-grained** (ngày, tháng), ZORDER cho **filter fine-grained** (customer_id)
> 4. **Không thể thay đổi partition column** sau khi tạo bảng — phải tạo lại bảng mới