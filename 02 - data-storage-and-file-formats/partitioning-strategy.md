---
tags:
  - storage
  - performance
  - partitioning
updated: 2026-04-19
related:
  - "[[Indexes and Indexing Strategy]]"
  - "[[File Format]]"
  - "[[Page in DBMS]]"
---

## Partition

**Partition** là kỹ thuật chia **một bảng lớn** thành nhiều **bảng con (partition)** nhỏ hơn, mỗi bảng lưu trữ một phần dữ liệu dựa trên điều kiện phân vùng

Có các loại Parttion sau

|Loại Partition|Mô tả|Ví dụ ứng dụng|
|---|---|---|
|`RANGE`|Chia theo khoảng giá trị|`sale_date` chia theo quý/năm|
|`LIST`|Chia theo danh sách cụ thể|`country IN ('VN', 'US', 'UK')`|
|`HASH`|Chia theo hàm băm của giá trị|`user_id % 4`|
|`COMPOSITE`|Kết hợp nhiều kiểu phân vùng|`RANGE(date) + LIST(region)`|

### **Các điểm cần chú ý:**

- Partition giúp **tối ưu truy vấn SELECT** bằng cách **chỉ đọc các partition liên quan** (gọi là **Partition Pruning**).
- Từng partition hoạt động **gần như một bảng riêng biệt** → cần tạo index, constraint, foreign key… cho từng partition.
- Một số hệ thống (Oracle, SQL Server Enterprise) hỗ trợ **Global Index**, nhưng phần lớn như PostgreSQL, MySQL thì **không**.

### Khi nào nên dùng Partition?

- Bảng có kích thước rất lớn (hàng triệu đến hàng tỷ bản ghi)
- Dữ liệu có tính phân vùng tự nhiên (theo thời gian, khu vực, loại dữ liệu,…)
- Truy vấn thường chỉ tập trung vào **một phần nhỏ dữ liệu** (ví dụ: chỉ lấy dữ liệu trong một tháng hoặc một vùng)
- Cần xóa dữ liệu theo khối lớn (ví dụ: xóa toàn bộ bản ghi của năm cũ → DROP PARTITION nhanh hơn DELETE)

### Những giới hạn của Partition

- Partition **không tự động** giúp tăng tốc nếu **query không đi qua cột phân vùng**
- Nếu sử dụng các hàm trên cột phân vùng trong `WHERE` (như `YEAR(date) = 2024`) → sẽ không được pruning
- Mỗi partition cần tạo **index, ràng buộc** riêng (nếu cần)
- Một số DBMS **có giới hạn số lượng partition** (PostgreSQL nên < 1000 để tránh làm chậm query planner)

### So sánh Partition với các kỹ thuật khác
|Kỹ thuật|Mục tiêu|Khác biệt|
|---|---|---|
|**Partition**|Chia 1 bảng thành nhiều phần nhỏ (trong 1 DB)|Phân chia **logic** nhưng vẫn nằm cùng 1 bảng|
|**Sharding**|Chia dữ liệu ra nhiều **node vật lý**|Scale out, dùng trong hệ thống phân tán|
|**Indexing**|Tăng tốc tìm kiếm|Không thay đổi cách lưu dữ liệu, không phân vùng|

---

## Câu hỏi ôn tập

1. Partition khác Sharding ở điểm nào?
2. **Partition Pruning** là gì? Cho ví dụ query được và không được pruning.
3. Tại sao `WHERE YEAR(date) = 2024` không được partition pruning, nhưng `WHERE date >= '2024-01-01' AND date < '2025-01-01'` lại được?
4. Khi nào nên kết hợp Partition với [[Indexes and Indexing Strategy|Index]]? Cho ví dụ.
5. PostgreSQL có hỗ trợ Global Index không? Tại sao điều này quan trọng?

---

## Related Topics

- [[Indexes and Indexing Strategy]] — Partition + Index kết hợp để tối ưu hiệu năng query trên bảng lớn. Mỗi partition cần tạo index riêng
- [[Page in DBMS]] — Partition giúp giảm số lượng Page cần đọc khi query chỉ liên quan đến một phần dữ liệu
- [[File Format]] — Partition chia dữ liệu thành các file riêng biệt (Parquet/ORC), mỗi partition = một thư mục trên disk
- [[Table Format]] — Delta Lake / Iceberg hỗ trợ Partitioning nhiều cấp và partition evolution
