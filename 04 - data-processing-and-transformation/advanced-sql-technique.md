---
tags:
  - sql
  - query
  - performance
updated: 2026-04-19
prerequisite:
  - "[[SQL Fundamentals]]"
related:
  - "[[Indexes and Indexing Strategy]]"
  - "[[Page in DBMS]]"
---

_(Tài liệu này không chỉ nói qua khái niệm cách dùng mà còn bao gồm cả cách hoạt động chi tiết, thuật toán có trong các kiến thức này)_

## 1. CTE

CTE hay Common Table Expression là một phần tạm của truy vấn SQL, định nghĩa với cú pháp `WITH tên_cte AS (...)` và dùng như 1 bảng tạm. Có 2 loại CTE thường gặp:

- CTE thông thường
- CTE đệ quy

CTE đệ quy gồm 2 phần :

1. Anchor member — base case
2. Recursive member — gọi lại chính nó đến khi điều kiện dùng

```sql
WITH RECURSIVE org_chart(id, name, manager_id) AS (
    SELECT id, name, manager_id FROM employees WHERE manager_id IS NULL
    UNION ALL
    SELECT e.id, e.name, e.manager_id
    FROM employees e
    JOIN org_chart o ON e.manager_id = o.id
)
SELECT * FROM org_chart;
```

Cơ chế đệ quy này giống trong các thuật toán DFS/BFS trong cây → engine sẽ chạy vòng lặp để xử lý từng lớp kết quả

## 2. Window Function

window function cho phép thực hiện các phép tính như SUM, AVG, RANK,… trên các nhóm dòng có liên quan, nhưng không làm giảm số dòng nhu GROUP BY

```sql
<function>() OVER (
    PARTITION BY ... 
    ORDER BY ...
    ROWS BETWEEN ...
)
```

Ví dụ

```sql
SELECT 
    employee_id,
    department_id,
    salary,
    RANK() OVER (PARTITION BY department_id ORDER BY salary DESC) AS rank_in_dept
FROM employees;
```

- PARTITION BY : chia nhóm (như trong GROUP BY)
- ORDER BY: xác định thứ tự nhóm
- ROWS BETWEEN: xác định khung cửa sổ (frame)

## 3. Sub-query

Có 3 loại subquery thường gặp:

- Scalar Subquery: trả về 1 giá trị duy nhất → dùng trong SELECT HOẶC WHERE
- Correlated Subquery: phụ thuộc vào row bên ngoài → chạy lại mỗi dòng
- Inline View (Derived Table): subquery trong FROM

Ví dụ — Crrelated Subquery

```sql
SELECT e.name
FROM employees e
WHERE salary > (
    SELECT AVG(salary)
    FROM employees e2
    WHERE e2.department_id = e.department_id
);
```

---

## 4. Câu hỏi ôn tập

1. CTE đệ quy (Recursive CTE) hoạt động như thế nào? Liên hệ với thuật toán DFS/BFS ra sao?
2. Window Function khác GROUP BY ở điểm nào cơ bản?
3. Cho ví dụ về **ROWS BETWEEN** trong Window Function và giải thích kết quả.
4. Correlated Subquery chạy lại mỗi dòng. Tại sao điều này ảnh hưởng hiệu năng? Có cách nào tối ưu không? (Gợi ý: [[Indexes and Indexing Strategy|Index]] trên cột JOIN)
5. Khi nào nên dùng CTE thay vì Subquery? Khi nào nên dùng Subquery?

---

## 5. Related Topics

Prerequisite:
- [[SQL Fundamentals]] — Cần nắm vững SQL cơ bản trước khi học Advanced techniques

Liên quan:
- [[Indexes and Indexing Strategy]] — Index ảnh hưởng trực tiếp đến hiệu năng của CTE, Window Function, và Sub-query. Ví dụ: Correlated Subquery cần index trên cột JOIN để không bị full table scan
- [[Page in DBMS]] — Hiểu Page giúp hiểu tại sao query phức tạp có thể chậm: mỗi lần đọc dữ liệu = đọc page từ disk
- [[B-Tree & Hash Table Data Structure]] — CTE đệ quy liên hệ với các thuật toán duyệt cây (DFS/BFS)
