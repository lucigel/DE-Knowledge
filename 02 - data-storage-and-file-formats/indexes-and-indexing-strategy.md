---
tags:
  - index
  - storage
  - performance
updated: 2026-04-19
prerequisite:
  - "[[B-Tree & Hash Table Data Structure]]"
related:
  - "[[Page in DBMS]]"
  - "[[Partitioning Strategy]]"
  - "[[Advanced SQL Technique]]"
  - "[[File Format]]"
---

## Prerequisite
- [[B-Tree & Hash Table Data Structure]] — Cần hiểu B-Tree và Hash Table trước khi học Indexing Strategy

## 1. Index là gì?

Index (chỉ mục) trong Database là một cấu trúc dữ liệu được sử dụng để tăng tốc độ truy vấn và cải thiện hiệu suất của các thao tác tìm kiếm dữ liệu. Index là một công cụ cực kỳ hữu ích để cải thiện hiệu suất truy vấn. Một index được thiết kế đúng cách có thể giúp truy vấn nhanh hơn đáng kể, nhưng nếu không hiểu rõ nó cũng có thể dẫn đến những vấn đề như tăng dung lượng lưu trữ hoặc làm chậm các thao tác ghi dữ liệu.

Index hoạt động tương tự như mục lục của một cuốn sách, giúp hệ thống tìm kiếm nhanh hơn thay vì đọc toàn bộ bảng![[Index.png|697]]

### 1.1 Cấu trúc dữ liệu của Index

Index thường được xây dựng dựa trên các cấu trúc dữ liệu tối ưu cho việc tìm kiếm. Hai cấu trúc phổ biến nhất là:

- **B-Tree (Balanced Tree)**: là cấu trúc phổ biến nhất trong các hệ quản trị cơ sở dữ liệu như MySQL, PostgresSQL và SQL Server.
    - Các giá trị trong index được sắp xếp theo thứ tự, giúp việc tìm kiếm, chèn, hoặc xóa dữ liệu diễn ra hiệu quả.
    - Mỗi node trong cây lưu trữ một khoảng giá trị, cho phép truy vấn dữ liệu trong thời gian log(n) thay vì n
- **Hash table**: sử dụng hàm băm để ánh xạ giá trị vào các ô nhớ
    - Tối ưu cho truy vấn bằng toán tử so sánh `=` nhưng không phù hợp với tìm kiếm phạm vi (range query, `BETWEEN`, `<`, `>`)

> Chi tiết về cấu trúc và cách hoạt động: [[B-Tree & Hash Table Data Structure]]

### 1.2 Cách Index hoạt động

Khi thực hiện một truy vấn có sử dụng index, cơ sở dữ liệu hoạt động theo các bước sau:

1. **Kiểm tra index**: Hệ thống kiểm tra xem cột được truy vấn có index hay không. Nếu có, hệ thống sẽ sử dụng index để giảm phạm vi tìm kiếm
2. **Tra cứu index**: Index hoạt động như một bản đồ, xác định vị trí vật lý của record trong bảng dữ liệu. Thay vì duyệt qua toàn bộ bảng, hệ thống chỉ cần quét qua cấu trúc index
3. **Truy cập dữ liệu gốc**: Sau khi xác định vị trí bản ghi thông qua index, hệ thống truy cập vào bảng dữ liệu để lấy thông tin chi tiết

> Mỗi lần truy cập index là một lần đọc [[Page in DBMS|Page]] trên disk → hiểu Page giúp hiểu tại sao index nhanh.

## 2. Các loại Index

### 2.1 Clustered Index vs Non-Clustered Index

| Tiêu chí | Clustered Index | Non-Clustered Index |
|---|---|---|
| Sắp xếp dữ liệu vật lý | Có — dữ liệu bảng được sắp xếp theo index | Không — chỉ sắp xếp cấu trúc index |
| Số lượng trên mỗi bảng | Chỉ có **1** | Có thể có **nhiều** |
| Tốc độ đọc | Nhanh hơn cho range queries | Cần thêm bước tra cứu (bookmark lookup) |
| Ví dụ | Primary Key (InnoDB) | Secondary Index |
| Lưu trữ | Leaf node chứa **dữ liệu thực** | Leaf node chứa **pointer** đến dữ liệu |

**Ví dụ:**
```sql
-- Clustered Index (tự động tạo với PRIMARY KEY trong InnoDB)
CREATE TABLE users (
    id INT PRIMARY KEY,      -- Clustered Index
    email VARCHAR(255),
    name VARCHAR(100)
);

-- Non-Clustered Index
CREATE INDEX idx_email ON users(email);
```

### 2.2 Composite Index (Multi-column Index)

Composite Index là index trên **nhiều cột**. Thứ tự cột trong index rất quan trọng (Leftmost Prefix Rule).

```sql
-- Composite index trên (city, age, name)
CREATE INDEX idx_city_age_name ON users(city, age, name);

-- ✅ Sử dụng được index (tuân theo leftmost prefix)
SELECT * FROM users WHERE city = 'HCM';
SELECT * FROM users WHERE city = 'HCM' AND age > 25;
SELECT * FROM users WHERE city = 'HCM' AND age = 25 AND name = 'An';

-- ❌ KHÔNG sử dụng được index (skip cột đầu tiên)
SELECT * FROM users WHERE age > 25;
SELECT * FROM users WHERE name = 'An';
```

### 2.3 Covering Index

Covering Index là khi index chứa **tất cả các cột** mà query cần → không cần truy cập bảng gốc (index-only scan).

```sql
-- Index covering cho query dưới đây
CREATE INDEX idx_covering ON orders(customer_id, order_date, total);

-- Query này chỉ cần đọc index, không cần đọc bảng
SELECT order_date, total 
FROM orders 
WHERE customer_id = 123;
```

### 2.4 Partial Index (Filtered Index)

Chỉ index một phần dữ liệu thỏa điều kiện → tiết kiệm không gian lưu trữ.

```sql
-- Chỉ index orders chưa hoàn thành
CREATE INDEX idx_pending ON orders(status) 
WHERE status = 'pending';
```

### 2.5 Unique Index

Đảm bảo giá trị trong cột (hoặc tổ hợp cột) là duy nhất.

```sql
CREATE UNIQUE INDEX idx_unique_email ON users(email);
```

## 3. Indexing Strategy — Khi nào nên/không nên tạo Index?

### 3.1 Nên tạo Index khi:

- Cột thường xuyên xuất hiện trong `WHERE`, `JOIN`, `ORDER BY`, `GROUP BY`
- Cột có **selectivity cao** (nhiều giá trị khác nhau) — ví dụ: `email`, `user_id`
- Bảng có kích thước lớn (hàng triệu records)
- Truy vấn đọc nhiều hơn ghi (read-heavy workload)

### 3.2 Không nên tạo Index khi:

- Bảng nhỏ (< vài nghìn records) — full table scan có thể nhanh hơn
- Cột có **selectivity thấp** (ít giá trị khác nhau) — ví dụ: `gender` (chỉ M/F)
- Bảng có write-heavy workload — mỗi INSERT/UPDATE/DELETE phải cập nhật index
- Cột ít khi dùng trong WHERE/JOIN

### 3.3 Index Selectivity

**Selectivity** = Số giá trị distinct / Tổng số rows

```sql
-- Kiểm tra selectivity
SELECT 
    COUNT(DISTINCT email) * 1.0 / COUNT(*) AS email_selectivity,
    COUNT(DISTINCT gender) * 1.0 / COUNT(*) AS gender_selectivity
FROM users;

-- email_selectivity ≈ 1.0  → RẤT TỐT, nên index
-- gender_selectivity ≈ 0.5 → KÉM, không nên index
```

### 3.4 Trade-offs của Index

| Ưu điểm | Nhược điểm |
|---|---|
| Tăng tốc SELECT | Chậm INSERT/UPDATE/DELETE |
| Tối ưu ORDER BY, GROUP BY | Tốn thêm dung lượng disk |
| Hỗ trợ UNIQUE constraint | Cần maintain khi data thay đổi |
| Giảm I/O reads | Quá nhiều index → overhead lớn |

## 4. Ví dụ thực tế

### Scenario: E-commerce Database

```sql
-- Bảng orders với 10 triệu records
CREATE TABLE orders (
    id BIGINT PRIMARY KEY,
    customer_id INT,
    product_id INT,
    order_date TIMESTAMP,
    status VARCHAR(20),
    total DECIMAL(10,2)
);

-- Index Strategy:

-- 1. Composite index cho query lọc theo customer + thời gian
CREATE INDEX idx_customer_date ON orders(customer_id, order_date DESC);
-- → Tối ưu: SELECT * FROM orders WHERE customer_id = 123 ORDER BY order_date DESC

-- 2. Partial index cho orders đang xử lý
CREATE INDEX idx_processing ON orders(status, order_date) 
WHERE status IN ('pending', 'processing');
-- → Tối ưu: SELECT * FROM orders WHERE status = 'pending'

-- 3. Covering index cho báo cáo doanh thu
CREATE INDEX idx_revenue ON orders(order_date, total);
-- → Tối ưu: SELECT SUM(total) FROM orders WHERE order_date BETWEEN '2024-01-01' AND '2024-03-31'
```

## 5. Câu hỏi ôn tập

1. Sự khác biệt giữa Clustered Index và Non-Clustered Index là gì? Mỗi bảng có tối đa bao nhiêu Clustered Index?
2. Giải thích **Leftmost Prefix Rule** trong Composite Index. Cho ví dụ query sử dụng được và không sử dụng được index.
3. Covering Index là gì? Tại sao nó nhanh hơn index thông thường?
4. **Index Selectivity** là gì? Tại sao cột `gender` (M/F) không nên tạo index?
5. Nếu một bảng có write-heavy workload, bạn nên cân nhắc gì khi quyết định tạo index?
6. Dựa trên kiến thức về [[Page in DBMS]] và [[B-Tree & Hash Table Data Structure]], giải thích cách index giúp tăng hiệu năng từ tầng logical đến tầng physical.

---

## 6. Related Topics

Prerequisite:
- [[B-Tree & Hash Table Data Structure]] — Cấu trúc dữ liệu nền tảng để xây dựng Index

Liên quan:
- [[Page in DBMS]] — Index được lưu trữ trên disk theo cấu trúc Page, mỗi lần tra cứu index = đọc 1 page
- [[Partitioning Strategy]] — Partition kết hợp với Index để tối ưu query trên bảng lớn
- [[Advanced SQL Technique]] — Index ảnh hưởng trực tiếp đến hiệu năng CTE, Window Function, Sub-query
- [[File Format]] — Một số file format (ORC) có built-in index ngay trong file
- [[Table Format]] — Delta Lake / Iceberg hỗ trợ Z-ORDER và data skipping dựa trên index statistics
