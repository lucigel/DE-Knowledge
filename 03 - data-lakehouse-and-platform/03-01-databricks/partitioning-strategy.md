# Partitioning Strategy (Delta Lake)

## ❓ Vấn đề Tool này giải quyết

Delta table có hàng tỷ records. Query `WHERE date = '2024-01-01'` phải scan toàn bộ table — kể cả data của 364 ngày khác. Cần cách để Spark chỉ đọc đúng phần data liên quan.

## ⚙️ Cách hoạt động

Partitioning chia bảng thành **thư mục con** trên storage theo giá trị cột. Query có filter trên partition column → Spark chỉ đọc đúng thư mục đó (**partition pruning**).

```
finance/silver/transactions/
  ├── date=2024-01-01/    ← Spark chỉ đọc folder này
  │     part-0001.parquet
  ├── date=2024-01-02/    ← bỏ qua
  └── date=2024-01-03/    ← bỏ qua
```

## 💻 Cú pháp / Code Examples

```sql
-- Tạo partitioned table
CREATE TABLE finance.silver.transactions (
  transaction_id BIGINT, customer_id BIGINT,
  amount DOUBLE, status STRING, date DATE
) PARTITIONED BY (date);

-- ✅ Partition pruning hoạt động
SELECT * FROM transactions WHERE date = '2024-01-01' AND amount > 1000;

-- ❌ Không có pruning — scan toàn bộ
SELECT * FROM transactions WHERE amount > 1000;
```

### Chọn cột partition

```
Cột TỐT (cardinality thấp):       Cột XẤU (cardinality cao):
✓ date, year, month                ✗ customer_id (triệu giá trị)
✓ region (VN, SG, US)              ✗ transaction_id (unique)
✓ status (active/inactive)         ✗ amount (continuous)
```

### Over-partitioning — cái bẫy hay gặp

```sql
-- BAD: 1 triệu customer = 1 triệu thư mục = small file problem
CREATE TABLE transactions PARTITIONED BY (customer_id);

-- GOOD: partition theo date, ZORDER theo customer_id
CREATE TABLE transactions PARTITIONED BY (date);
OPTIMIZE transactions ZORDER BY (customer_id);
```

## ⚠️ Gotchas & Common Mistakes

- **Cardinality thấp:** Partition column nên có vài chục đến vài trăm unique values.
- **Over-partitioning tệ hơn không partition:** Quá nhiều folders nhỏ → small file problem.
- **Không thể đổi partition column** sau khi tạo bảng → phải tạo lại bảng mới.
- **Partition + ZORDER:** Partition cho coarse filter (ngày/tháng), ZORDER cho fine filter (customer_id).

## 🔗 Related Notes

- [[optimize-zorder-vacuum]] — ZORDER bổ sung cho partition
- [[partitioning-strategy]] — Partitioning concepts chung trong DBMS
- [[file-formats]] — Mỗi partition = thư mục chứa Parquet files

## 🧠 Quiz

**Q1: Tại sao over-partitioning tệ hơn không partition?**

<details>
<summary>👁️ Xem đáp án</summary>

Over-partitioning tạo hàng triệu thư mục nhỏ, mỗi thư mục vài KB. Query phải liệt kê metadata của triệu thư mục (chậm trên S3). Spark phải mở triệu files nhỏ thay vì vài files lớn. Small file problem nghiêm trọng hơn full table scan trên vài files lớn.

</details>

---
**Tags:** #data-engineering #lakehouse #databricks #delta-lake #partitioning #tool #intermediate
