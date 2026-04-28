# SQL Fundamentals

## ❓ Vấn đề

Dữ liệu nằm rải rác trong nhiều hệ thống và định dạng. Nếu xử lý thủ công bằng scripts từng bước, khi dữ liệu lớn lên sẽ rất khó maintain và khó tối ưu.

Cần một ngôn ngữ khai báo để nói "muốn kết quả gì" thay vì mô tả chi tiết từng bước xử lý.

## 💡 Giải pháp & Tư duy

SQL ra đời trên nền relational model để truy vấn dữ liệu theo tư duy declarative:

- mô tả kết quả mong muốn
- để query planner chọn cách thực thi tối ưu

Triết lý cốt lõi: **What, not How**.

## 🔧 Công cụ / Khái niệm ra đời

SQL gồm các nhóm lệnh chính:

- **DDL**: `CREATE`, `ALTER`, `DROP`
- **DML**: `SELECT`, `INSERT`, `UPDATE`, `DELETE`
- **DCL**: `GRANT`, `REVOKE`
- **TCL**: `COMMIT`, `ROLLBACK`, `SAVEPOINT`

## 📌 Key Concepts

- **Logical execution order**: `FROM -> WHERE -> GROUP BY -> HAVING -> SELECT -> ORDER BY -> LIMIT`
- **JOIN là execution strategy**: nested loop/hash/merge tùy data và indexes
- **WHERE vs HAVING**: filter trước aggregate vs filter sau aggregate
- **NULL semantics**: `NULL` không so sánh như value thường; dùng `IS NULL` / `IS NOT NULL`
- **Index trade-off**: tăng tốc read/filter/join nhưng làm write đắt hơn
- **ACID**: nền tảng cho data integrity trong transactional systems

## 💻 Code Example

```sql
CREATE TABLE orders (
    order_id    SERIAL PRIMARY KEY,
    customer_id INT NOT NULL REFERENCES customers(id),
    product     VARCHAR(255) NOT NULL,
    amount      DECIMAL(10, 2) NOT NULL,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_orders_customer ON orders(customer_id);
```

```sql
SELECT c.name, SUM(o.amount) AS total_revenue
FROM customers c
JOIN orders o ON c.id = o.customer_id
GROUP BY c.name
HAVING SUM(o.amount) > 1000
ORDER BY total_revenue DESC;
```

```sql
EXPLAIN
SELECT *
FROM orders
WHERE customer_id = 42;
```

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"sql logical query execution order"`
- `"nested loop hash merge join comparison"`
- `"postgres explain analyze plan nodes"`

## 🔗 Related Notes

- [[b-tree-hash-table-data-structure]] — nền tảng index lookup.
- [[indexes-and-indexing-strategy]] — cách chọn index theo workload.
- [[pages-in-dbms]] — page I/O và ảnh hưởng tới query performance.
- [[advanced-sql-technique]] — CTE/window functions và pattern nâng cao.

## 🧠 Quiz

**Q1: Vì sao thứ tự thực thi SQL khác thứ tự viết câu lệnh?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì engine cần xác định nguồn dữ liệu và filter sớm trước khi tính expressions trong SELECT. Do đó `WHERE` chạy trước `SELECT`, và alias từ SELECT thường không dùng trực tiếp trong WHERE.
</details>

**Q2: Khi nào dùng HAVING thay vì WHERE?**
<details>
<summary>👁️ Xem đáp án</summary>
Dùng HAVING khi điều kiện filter phụ thuộc kết quả aggregate (ví dụ `SUM`, `COUNT`) sau `GROUP BY`.
</details>

---
**Tags:** #data-engineering #sql #foundation #concept #intermediate
