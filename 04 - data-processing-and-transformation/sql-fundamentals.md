---
tags:
  - sql
  - fundamentals
  - query
updated: 2026-04-19
prerequisite: []
related:
  - "[[Advanced SQL Technique]]"
  - "[[Indexes and Indexing Strategy]]"
  - "[[B-Tree & Hash Table Data Structure]]"
  - "[[Page in DBMS]]"
---

## 1. SQL không chạy theo thứ tự bạn viết

Đây là điều quan trọng nhất cần hiểu về SQL. Khi bạn viết:

```sql
SELECT department, AVG(salary)
FROM employees
WHERE salary > 50000
GROUP BY department
HAVING AVG(salary) > 80000
ORDER BY AVG(salary) DESC
LIMIT 10;
```

Database **không** đọc từ trên xuống. Thứ tự thực thi thực tế là:

```
1. FROM        → xác định bảng nguồn, thực hiện JOIN
2. WHERE       → lọc từng row trước khi group
3. GROUP BY    → gom các row thành nhóm
4. HAVING      → lọc nhóm sau khi đã group
5. SELECT      → tính toán các cột cần lấy
6. ORDER BY    → sắp xếp kết quả
7. LIMIT       → cắt số lượng row trả về
```

**Tại sao điều này quan trọng?** Vì nó giải thích tại sao bạn **không thể dùng alias trong WHERE**:

```sql
-- SAI: WHERE chạy trước SELECT, alias chưa tồn tại lúc WHERE chạy
SELECT salary * 1.1 AS bonus_salary
FROM employees
WHERE bonus_salary > 60000;  -- Error!

-- ĐÚNG: dùng biểu thức trực tiếp
WHERE salary * 1.1 > 60000;

-- Hoặc dùng subquery để WHERE chạy sau SELECT
SELECT * FROM (
    SELECT salary * 1.1 AS bonus_salary FROM employees
) t
WHERE bonus_salary > 60000;
```

---

## 2. JOIN — Ba thuật toán database dùng bên dưới

Khi bạn viết `JOIN`, database chọn một trong ba thuật toán tùy theo dữ liệu và index:

### 2.1 Nested Loop Join

```
FOR each row r1 in table1:
    FOR each row r2 in table2:
        IF r1.key = r2.key:
            output (r1, r2)
```

**Complexity:** O(n × m) — với n và m là số rows của hai bảng.

Khi nào dùng: bảng nhỏ, hoặc có index trên cột JOIN của bảng lớn. Nếu bảng bên phải có B-Tree index, vòng lặp trong thay vì scan toàn bộ — chỉ tốn O(log m) mỗi bước.

### 2.2 Hash Join

```
Phase 1 - Build: Đọc bảng nhỏ hơn, tạo hash table: {key → row}
Phase 2 - Probe: Đọc bảng lớn hơn, với mỗi row tra hash table
```

**Complexity:** O(n + m) — nhanh hơn Nested Loop khi không có index.

Khi nào dùng: JOIN lớn, không có index, bảng nhỏ fit vào memory. PostgreSQL và nhiều OLAP engine ưu tiên thuật toán này.

### 2.3 Merge Join (Sort-Merge Join)

```
Bước 1: Sort cả hai bảng theo cột JOIN
Bước 2: Dùng two-pointer để merge hai danh sách đã sort
```

**Complexity:** O(n log n + m log m) — chậm hơn Hash Join nếu phải sort, nhưng nếu cả hai bảng đã có B-Tree index (tức đã sorted), chi phí sort = 0, merge chỉ O(n + m).

**Practical insight:** Khi bạn JOIN hai cột đều có index, database thường chọn Merge Join vì data đã được sorted sẵn trong B-Tree.

---

## 3. Các loại JOIN — Ý nghĩa thực sự

```sql
-- INNER JOIN: chỉ lấy rows match ở CẢ HAI bảng
SELECT * FROM orders o INNER JOIN customers c ON o.customer_id = c.id;

-- LEFT JOIN: lấy TẤT CẢ rows bảng trái, NULL nếu không match bên phải
SELECT * FROM orders o LEFT JOIN customers c ON o.customer_id = c.id;
-- → Dùng để tìm orders không có customer (c.id IS NULL)

-- RIGHT JOIN: ngược lại LEFT JOIN (ít dùng, LEFT JOIN thường đủ)

-- FULL OUTER JOIN: lấy tất cả rows từ cả hai phía, NULL nếu không match
SELECT * FROM orders o FULL OUTER JOIN customers c ON o.customer_id = c.id;

-- CROSS JOIN: tích Cartesian — mỗi row bảng A × mỗi row bảng B
-- n × m rows — cực kỳ thận trọng!
SELECT * FROM sizes CROSS JOIN colors;
```

**Pattern hay dùng — Anti-join (tìm rows không tồn tại ở bảng kia):**

```sql
-- Tìm customers chưa có order nào
SELECT c.*
FROM customers c
LEFT JOIN orders o ON c.id = o.customer_id
WHERE o.id IS NULL;   -- NULL = không match = chưa có order
```

---

## 4. GROUP BY và Aggregation

GROUP BY gom các rows có cùng giá trị cột thành một nhóm, rồi áp dụng aggregate function:

```sql
SELECT
    department,
    COUNT(*)           AS headcount,
    AVG(salary)        AS avg_salary,
    MAX(salary)        AS top_salary,
    SUM(salary)        AS total_payroll
FROM employees
GROUP BY department;
```

**Quy tắc quan trọng:** Mọi cột trong SELECT **phải** là:
- Nằm trong GROUP BY clause, HOẶC
- Wrapped trong aggregate function

```sql
-- SAI: name không trong GROUP BY và không phải aggregate
SELECT department, name, COUNT(*) FROM employees GROUP BY department;

-- ĐÚNG
SELECT department, COUNT(*), MAX(name) FROM employees GROUP BY department;
```

**HAVING vs WHERE:**

```sql
-- WHERE lọc rows TRƯỚC khi group (không dùng được aggregate)
SELECT department, AVG(salary)
FROM employees
WHERE hire_date >= '2020-01-01'   -- lọc employee mới
GROUP BY department
HAVING AVG(salary) > 80000;       -- lọc nhóm có avg cao
```

---

## 5. NULL — Cạm bẫy thường gặp

NULL là "không biết" — không phải 0, không phải empty string. Mọi so sánh với NULL đều trả về NULL (falsy):

```sql
SELECT NULL = NULL;    -- NULL (không phải TRUE!)
SELECT NULL IS NULL;   -- TRUE
SELECT NULL IS NOT NULL; -- FALSE

-- Cạm bẫy: WHERE không bắt được NULL
SELECT * FROM employees WHERE manager_id != 5;
-- → Employees có manager_id = NULL sẽ KHÔNG xuất hiện!

-- Fix:
SELECT * FROM employees WHERE manager_id != 5 OR manager_id IS NULL;
```

**Aggregate functions bỏ qua NULL:**

```sql
-- Nếu có 10 employees, 3 người có salary = NULL
COUNT(*)        -- 10 (đếm tất cả rows)
COUNT(salary)   -- 7  (bỏ qua NULL)
AVG(salary)     -- tính trên 7 người, bỏ qua 3 NULL
SUM(salary)     -- tính trên 7 người
```

---

## 6. Index ảnh hưởng đến Query như thế nào

Database đọc dữ liệu theo đơn vị **Page** (thường 8KB hoặc 16KB). Một lần đọc disk = một page.

**Không có index — Full Table Scan:**
```sql
SELECT * FROM employees WHERE last_name = 'Nguyen';
-- → Đọc TẤT CẢ pages của bảng, lọc từng row
-- → O(n) pages đọc
```

**Có B-Tree index trên `last_name`:**
```sql
-- → Traverse B-Tree: O(log n) bước
-- → Tìm đúng page chứa 'Nguyen'
-- → Đọc vài pages thay vì toàn bộ
```

**Index không giúp được khi:**
```sql
-- Dùng function trên cột indexed
WHERE UPPER(last_name) = 'NGUYEN'   -- index bị bypass

-- Leading wildcard
WHERE last_name LIKE '%nguyen'      -- index bị bypass

-- Low selectivity (index trên cột boolean)
WHERE is_active = TRUE              -- 80% rows TRUE → index kém hơn scan
```

---

## 7. EXPLAIN — Đọc query plan

```sql
EXPLAIN SELECT * FROM employees WHERE department = 'Engineering';
```

Output (PostgreSQL):
```
Seq Scan on employees  (cost=0.00..45.00 rows=500 width=48)
  Filter: (department = 'Engineering')
```

```sql
-- Sau khi tạo index
CREATE INDEX idx_dept ON employees(department);
EXPLAIN SELECT * FROM employees WHERE department = 'Engineering';
```

```
Index Scan using idx_dept on employees  (cost=0.42..12.00 rows=50 width=48)
  Index Cond: (department = 'Engineering')
```

**Các node quan trọng cần nhận biết:**
- `Seq Scan` → Full table scan, không có index hoặc ít selective
- `Index Scan` → Dùng index, seek đến đúng row
- `Index Only Scan` → Chỉ đọc index (covering index), không cần đọc table
- `Hash Join` / `Nested Loop` / `Merge Join` → thuật toán JOIN được chọn
- `Sort` → Cần sort trước ORDER BY hoặc Merge Join — tốn kém nếu không có index

---

## Câu hỏi ôn tập

1. SQL thực thi theo thứ tự nào? Tại sao không thể dùng alias trong WHERE?
2. Giải thích sự khác nhau giữa Nested Loop Join, Hash Join, và Merge Join. Database chọn thuật toán nào trong trường hợp nào?
3. Tại sao `WHERE column != 5` lại bỏ sót các rows có `column = NULL`?
4. Sự khác nhau giữa `WHERE` và `HAVING`? Khi nào dùng cái nào?
5. Tại sao `WHERE UPPER(name) = 'NGUYEN'` không dùng được index dù `name` có index? Cách fix?

---

## Related Topics

Liên quan:
- [[Advanced SQL Technique]] — CTE, Window Functions, Subqueries — xây dựng trên nền SQL Fundamentals
- [[Indexes and Indexing Strategy]] — Chi tiết B-Tree / Hash index, khi nào tạo index, composite index
- [[B-Tree & Hash Table Data Structure]] — Cấu trúc dữ liệu bên dưới B-Tree index
- [[Page in DBMS]] — Đơn vị đọc/ghi của database, liên quan đến hiệu năng query
