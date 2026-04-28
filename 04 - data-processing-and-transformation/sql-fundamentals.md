# SQL Fundamentals

## ❓ Vấn đề

SQL trông rất đơn giản: `SELECT`, `FROM`, `WHERE`, `GROUP BY`, `ORDER BY`. Nhưng nhiều lỗi hiệu năng và logic xuất hiện chỉ vì người học hiểu SQL theo thứ tự mình viết ra, thay vì theo cách database engine thực sự thực thi.

Nếu không hiểu execution model, join mechanics và aggregate behavior, bạn rất dễ viết query đúng cú pháp nhưng chậm, sai logic hoặc khó tối ưu.

## 💡 Giải pháp & Tư duy

Học SQL fundamentals không chỉ là nhớ cú pháp, mà là hiểu 3 lớp:

- **logical execution order**: query được xử lý theo thứ tự nào
- **data movement**: rows được join, filter, group ra sao
- **performance implications**: index, sort, group, subquery ảnh hưởng đến chi phí thực thi thế nào

Tư duy quan trọng là: SQL là ngôn ngữ khai báo, còn engine mới quyết định kế hoạch thực thi thật sự.

## 🔧 Công cụ / Khái niệm ra đời

### 1. Logical execution order

Một query như sau:

```sql
SELECT department, AVG(salary)
FROM employees
WHERE salary > 50000
GROUP BY department
HAVING AVG(salary) > 80000
ORDER BY AVG(salary) DESC
LIMIT 10;
```

Thường được thực thi theo logic:

```text
FROM
→ WHERE
→ GROUP BY
→ HAVING
→ SELECT
→ ORDER BY
→ LIMIT
```

Điều này giải thích tại sao alias trong `SELECT` thường chưa dùng được ở `WHERE`.

### 2. JOIN mechanics

JOIN không phải là "phép màu". Database thường chọn giữa vài chiến lược chính:

- **Nested Loop Join** — hợp khi một bên nhỏ hoặc bên kia có index tốt
- **Hash Join** — hợp khi join equality trên bảng lớn
- **Merge Join** — hợp khi hai bên đã sort hoặc có access path ordered

### 3. GROUP BY và aggregation

`GROUP BY` gom nhiều rows thành nhóm rồi áp dụng aggregate như `COUNT`, `SUM`, `AVG`, `MIN`, `MAX`. Nếu không hiểu grouping key, bạn rất dễ tạo kết quả sai hoặc cardinality nổ mạnh.

## 📌 Key Concepts

- **WHERE** filter trước grouping, còn **HAVING** filter sau grouping.
- **JOIN cardinality** quyết định query có phình dữ liệu hay không.
- **Execution plan** mới là nơi thấy database thật sự join/filter/sort thế nào.
- **Index không phải lúc nào cũng được dùng**: với bảng nhỏ hoặc selectivity thấp, full scan có thể rẻ hơn.
- **SQL fundamentals là nền cho mọi phần sau**: dbt, Hive, Trino, Spark SQL hay Flink SQL đều dựa trên logic này.

## 💻 Code Example

```sql
-- Alias cannot be used in WHERE because WHERE runs before SELECT
SELECT salary * 1.1 AS bonus_salary
FROM employees
WHERE salary * 1.1 > 60000;
```

```sql
-- GROUP BY example
SELECT department_id, COUNT(*) AS employee_count, AVG(salary) AS avg_salary
FROM employees
GROUP BY department_id
HAVING AVG(salary) > 80000;
```

```sql
-- Join with explicit intent
SELECT o.order_id, c.customer_name
FROM orders o
JOIN customers c
  ON o.customer_id = c.customer_id;
```

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"sql logical query processing order"`
- `"nested loop hash join merge join comparison"`
- `"group by having execution order"`
- Nguồn gợi ý: Use The Index, Luke; PostgreSQL docs

## 🔗 Related Notes

- [[advanced-sql-technique]] — mở rộng từ nền tảng SQL sang window functions, CTE và subquery.
- [[indexes-and-indexing-strategy]] — hiểu khi nào SQL engine chọn index access path.
- [[pages-in-dbms]] — query chậm thường quay về câu chuyện số page phải đọc.
- [[hiveql]] — HiveQL kế thừa phần lớn tư duy SQL cơ bản.

## 🧠 Quiz

**Q1: Vì sao alias trong `SELECT` thường không dùng được ngay trong `WHERE`?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì `WHERE` được xử lý logic trước `SELECT`, nên alias chưa tồn tại ở thời điểm filter chạy.
</details>

**Q2: Khác nhau giữa `WHERE` và `HAVING` là gì?**
<details>
<summary>👁️ Xem đáp án</summary>
`WHERE` lọc rows trước khi group, còn `HAVING` lọc các nhóm sau khi `GROUP BY` đã chạy xong.
</details>

**Q3: Vì sao hiểu join algorithm lại quan trọng?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì cùng một câu `JOIN`, engine có thể chọn nested loop, hash join hoặc merge join. Mỗi lựa chọn có chi phí rất khác nhau tùy kích thước bảng, sort order và index.
</details>

---
**Tags:** #data-engineering #sql #query #concept #intermediate
