# SQL Fundamentals

## ❓ Vấn đề

Dữ liệu nằm rải rác trong các file, spreadsheet, hay application logs. Mỗi team dùng format khác nhau, mỗi tool đọc theo cách khác nhau. Khi cần trả lời câu hỏi kinh doanh như "Top 10 khách hàng có doanh thu cao nhất quý vừa rồi?" — phải mở nhiều file, lọc thủ công, join dữ liệu bằng tay. Scale lên hàng triệu records thì bất khả thi.

Cần một ngôn ngữ chuẩn để **khai báo** (declarative) cái mình muốn, thay vì phải viết code chỉ dẫn từng bước cách lấy dữ liệu.

## 💡 Giải pháp & Tư duy

Relational model (E.F. Codd, 1970) đề xuất tổ chức dữ liệu thành **bảng (relations)** với **hàng (tuples)** và **cột (attributes)**. Trên nền tảng đó, SQL (Structured Query Language) ra đời cho phép người dùng **mô tả kết quả muốn nhận** mà không cần quan tâm database engine lấy dữ liệu như thế nào.

Triết lý: **What, not How.**

```sql
-- Declarative: nói "cái gì" muốn lấy
SELECT name, SUM(amount) FROM orders GROUP BY name ORDER BY SUM(amount) DESC LIMIT 10;

-- Imperative (pseudocode): phải chỉ dẫn "làm thế nào"
-- open file → loop rows → if condition → add to hashmap → sort → take top 10
```

## 🔧 Công cụ / Khái niệm ra đời

**SQL (Structured Query Language)** — ngôn ngữ chuẩn ISO để tương tác với relational databases. Gần như mọi data system đều hỗ trợ SQL hoặc SQL-like dialect (Spark SQL, Presto, BigQuery, Hive).

SQL chia thành nhiều sub-languages:

| Sub-language | Mục đích | Ví dụ |
|---|---|---|
| **DDL** (Data Definition Language) | Định nghĩa cấu trúc | `CREATE`, `ALTER`, `DROP` |
| **DML** (Data Manipulation Language) | Thao tác dữ liệu | `SELECT`, `INSERT`, `UPDATE`, `DELETE` |
| **DCL** (Data Control Language) | Phân quyền | `GRANT`, `REVOKE` |
| **TCL** (Transaction Control Language) | Quản lý transaction | `COMMIT`, `ROLLBACK`, `SAVEPOINT` |

## 📌 Key Concepts

- **Logical execution order** là nền tảng để debug SQL: `FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT`. Vì `WHERE` chạy trước `SELECT`, alias tạo trong `SELECT` không thể dùng trực tiếp trong `WHERE`.
- **JOIN không chỉ là syntax, mà là execution strategy.** Database thường chọn một trong ba thuật toán: `Nested Loop Join`, `Hash Join`, `Merge Join` tùy theo index, data size, và chi phí ước tính.
- **GROUP BY + Aggregate Functions** (`SUM`, `COUNT`, `AVG`, `MIN`, `MAX`) biến raw data thành insights. `WHERE` lọc row trước khi group, `HAVING` lọc nhóm sau khi aggregate.
- **Subquery vs CTE:** Subquery nằm inline trong query chính, CTE (`WITH ... AS`) đặt tên cho subquery → dễ đọc, dễ reuse, dễ debug.
- **NULL semantics** là nguồn bug phổ biến: `NULL` không bằng gì cả, kể cả chính nó (`NULL = NULL` trả về `NULL`). Luôn dùng `IS NULL` / `IS NOT NULL` để kiểm tra.
- **Index** tăng tốc WHERE/JOIN nhưng làm chậm INSERT/UPDATE (phải cập nhật index). Index có thể bị bypass khi dùng function trên cột hoặc `LIKE '%keyword'`.
- **Transaction (ACID):** Atomicity (all-or-nothing), Consistency (valid state), Isolation (concurrent safety), Durability (persist after commit). Nền tảng cho data integrity.

## 💻 Code Example

### DDL — Tạo bảng

```sql
-- Create table with constraints
CREATE TABLE orders (
    order_id    SERIAL PRIMARY KEY,
    customer_id INT NOT NULL REFERENCES customers(id),
    product     VARCHAR(255) NOT NULL,
    amount      DECIMAL(10, 2) NOT NULL,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Add index for frequent queries
CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_orders_date ON orders(created_at);
```

### DML — Query cơ bản

```sql
-- Basic SELECT with filter and sort
SELECT product, amount
FROM orders
WHERE amount > 100
ORDER BY amount DESC
LIMIT 10;

-- Aggregate: total revenue per customer
SELECT 
    c.name,
    COUNT(o.order_id) AS total_orders,
    SUM(o.amount) AS total_revenue,
    AVG(o.amount) AS avg_order_value
FROM customers c
JOIN orders o ON c.id = o.customer_id
GROUP BY c.name
HAVING SUM(o.amount) > 1000
ORDER BY total_revenue DESC;

-- Alias from SELECT cannot be used in WHERE
SELECT amount * 1.1 AS adjusted_amount
FROM orders
WHERE amount * 1.1 > 100;
```

### JOIN patterns

```sql
-- INNER JOIN: only matched rows
SELECT c.name, o.product
FROM customers c
INNER JOIN orders o ON c.id = o.customer_id;

-- LEFT JOIN: keep all customers, even those with no orders
SELECT c.name, COALESCE(COUNT(o.order_id), 0) AS order_count
FROM customers c
LEFT JOIN orders o ON c.id = o.customer_id
GROUP BY c.name;

-- Anti-join: find customers with zero orders
SELECT c.*
FROM customers c
LEFT JOIN orders o ON c.id = o.customer_id
WHERE o.order_id IS NULL;
```

### CTE (Common Table Expression)

```sql
-- CTE makes complex queries readable
WITH monthly_revenue AS (
    SELECT 
        DATE_TRUNC('month', created_at) AS month,
        SUM(amount) AS revenue
    FROM orders
    GROUP BY DATE_TRUNC('month', created_at)
),
revenue_growth AS (
    SELECT 
        month,
        revenue,
        LAG(revenue) OVER (ORDER BY month) AS prev_month_revenue,
        revenue - LAG(revenue) OVER (ORDER BY month) AS growth
    FROM monthly_revenue
)
SELECT * FROM revenue_growth
WHERE growth > 0
ORDER BY month;
```

### NULL and aggregation pitfalls

```sql
-- NULL checks must use IS NULL
SELECT * FROM customers WHERE email IS NULL;

-- Aggregation difference with NULL
SELECT
    COUNT(*) AS total_rows,            -- count all rows
    COUNT(discount_code) AS non_null_discount_code
FROM orders;
```

### Read query plan with EXPLAIN

```sql
EXPLAIN
SELECT *
FROM orders
WHERE customer_id = 42;

-- Typical nodes you should recognize in plans:
-- Seq Scan, Index Scan, Hash Join, Nested Loop, Merge Join, Sort
```

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"SQL query execution order diagram"`
- `"SQL JOIN types Venn diagram"`
- `"nested loop hash join merge join comparison"`
- `"postgresql explain analyze plan nodes"`
- `"relational database normalization levels"`
- Nguồn gợi ý: SQL Performance Explained (Markus Winand), ByteByteGo

## 🔗 Related Notes

- [[b-tree-hash-table-data-structure]] — cấu trúc dữ liệu đằng sau index và join lookup
- [[indexes-and-indexing-strategy]] — khi nào index giúp nhanh hơn, khi nào bị bypass
- [[pages-in-dbms]] — hiểu page/IO giúp đọc EXPLAIN và tối ưu query thực tế
- [[advanced-sql-technique]] — Window Functions, CTEs nâng cao, query optimization

## 🧠 Quiz

**Q1: Tại sao thứ tự thực thi của SQL khác với thứ tự viết?**

<details>
<summary>👁️ Xem đáp án</summary>

SQL viết: `SELECT → FROM → WHERE → GROUP BY → HAVING → ORDER BY`
SQL thực thi: `FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT`

Lý do: database engine cần biết data source (FROM) trước, rồi lọc (WHERE), rồi group, rồi mới tính toán expressions trong SELECT. ORDER BY cuối cùng vì chỉ sắp xếp kết quả cuối.
Hệ quả thực tế: không thể dùng alias từ SELECT trong WHERE vì WHERE chạy trước SELECT.

</details>

---

**Q2: HAVING khác WHERE ở điểm nào? Khi nào dùng cái nào?**

<details>
<summary>👁️ Xem đáp án</summary>

WHERE lọc **từng row** trước khi GROUP BY chạy → giảm lượng data phải aggregate.
HAVING lọc **kết quả đã aggregate** sau GROUP BY.

Ví dụ: "Tìm customers có tổng orders > 1000" → phải dùng HAVING vì SUM chưa tồn tại ở bước WHERE.
Rule: Nếu filter không liên quan đến aggregate function → dùng WHERE (hiệu quả hơn vì lọc sớm).

</details>

---

**Q3: Database thường chọn JOIN algorithm nào trong thực tế?**

<details>
<summary>👁️ Xem đáp án</summary>

Không có câu trả lời cố định; query planner chọn theo cost estimate:
- `Nested Loop Join`: hợp với bảng nhỏ hoặc có index tốt ở bảng probe.
- `Hash Join`: hợp với join lớn, không có index hữu ích, bảng build đủ nhỏ để fit memory.
- `Merge Join`: hợp khi hai bên đã sorted (hoặc có index hỗ trợ sort order), đặc biệt hiệu quả cho range/ordered joins.

Điểm quan trọng: cùng một câu SQL, plan có thể đổi theo dữ liệu thống kê và index hiện có.

</details>

---
**Q4: Tại sao `WHERE manager_id != 5` có thể bỏ sót dữ liệu?**

<details>
<summary>👁️ Xem đáp án</summary>

Vì `NULL` không so sánh như giá trị bình thường. Khi `manager_id` là `NULL`, biểu thức `manager_id != 5` trả về `NULL` (không phải `TRUE`), nên row bị loại khỏi kết quả.

Cách viết an toàn:
`WHERE manager_id != 5 OR manager_id IS NULL`

</details>

---
**Tags:** #data-engineering #sql #foundation #concept #intermediate
