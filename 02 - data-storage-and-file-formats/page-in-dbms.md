---
tags:
  - storage
  - dbms
  - foundation
updated: 2026-04-19
related:
  - "[[B-Tree & Hash Table Data Structure]]"
  - "[[Indexes and Indexing Strategy]]"
  - "[[File Format]]"
---

Page (hay block) là đơn vị dữ liệu cố định mà DBMS đọc / ghi dữ liệu vào memory. Disk I/O không đọc từng record mà đọc theo page. _Nếu không có page disk sẽ đọc từng byte 1 rất chậm khi phải đọc một khối lớn liên tiếp, chính vì thế DBMS quy định mỗi lần đọc 4KB/ 8KB/16KB và khối đó gọi là PAGE_

Một bảng mà chúng ta nhìn thấy trên Database bản chất chúng được lưu trữ dưới tầng physical logic là 1 file trên đĩa gồm các page

```sql
TABLE FILE (on disk)
 ├── Page 0
 ├── Page 1
 ├── Page 2
 └── Page N
```

- Table = File
- File = tập các page

## Bên trong 1 page gồm ?

Cấu trúc của 1 page như sau

```sql
+----------------------+
| Page Header          |
+----------------------+
| Slot Directory       |
+----------------------+
| Free Space           |
+----------------------+
| Records              |
+----------------------+
```

- Page Header
    - Page ID
    - Page type (data/index)
    - số record
    - pointer tới free space
- Slot Directory
    - Danh sách offset của từng record (record không cần nằm liên tục / Chúng có thể di chuyển trong page)
- Records
    - Nơi chứa dữ liệu thật
    - Mỗi record bao gồm fixed + variable fields

## Ví dụ dữ liệu thực trong 1 page

Gỉa định hệ thống ta có các thông tin sau:

- Page size: 256 b (thực tế 8kb/16kb)
- Table `Student`

```sql
student_id INT        (4 bytes) // fixed length
gender     CHAR(1)    (1 byte) // fixed length
name       VARCHAR     // variable length 
address    VARCHAR     // variable length
```

### 1. Page trên DISK (1 Block vật lý thực tế sẽ có nhiều block hơn)

```sql
BYTE OFFSET →
0                                                   255
+-------------------------------------------------------+
| Page Header | Slot Directory | Free Space | Records  |
+-------------------------------------------------------+
```

chú thích: Có thể sẽ offset các page phía trước để đi đến page thực sự của chúng ta gồm 256 kb (như đã quy định phía trên)

offset luôn gắn liên với 1 base theo công thức

```sql
absolute_address = base + offset 
```

Với

|Offset|Base|
|---|---|
|Slot offset|Đầu Page|
|Record field offset|Đầu record|
|Var-len offset|Đầu cùng variablePart|

### 2. Page Header

```sql
0–15
+-----------------------------+
| page_id = 12                |
| page_type = DATA            |
| record_count = 2            |
| free_space_offset = 96      |
+-----------------------------+
```

Byte thứ 0 đến 15 chứa metadata của page

### 3. Slot Directory

```sql
16–31
+-----------------------------+
| slot 0 → offset 180         |
| slot 1 → offset 120         |
+-----------------------------+
```

### 4. Records

Record 1:

```sql
120
+--------------------------------------------------+
| Record Header                                    |
| null_bitmap | var_count                          |
+--------------------------------------------------+
| student_id = 2   (4B)                            |
| gender = 'F'     (1B)                            |
| off_name = 12    (2B)                            |
| off_address = 20 (2B)                            |
+--------------------------------------------------+
| name bytes = "An"                                |
| address bytes = "Hanoi"                          |
+--------------------------------------------------+
```

Record 0:

```sql
180
+--------------------------------------------------+
| Record Header                                    |
| null_bitmap | var_count                          |
+--------------------------------------------------+
| student_id = 1   (4B)                            |
| gender = 'M'     (1B)                            |
| off_name = 12    (2B)                            |
| off_address = 22 (2B)                            |
+--------------------------------------------------+
| name bytes = "Nguyen Van A"                      |
| address bytes = "Ho Chi Minh City"               |
+--------------------------------------------------+

```

Cả mô hình được tóm lược theo cấu trúc sau

```sql
DISK
 └── Page
      ├── Header
      ├── Slot Directory (offsets)
      └── Records
            ├── Fixed part
            ├── Offset table
            └── Variable bytes
```

### Câu hỏi

Có phải Page size càng lớn càng tốt không ? Nếu không thì tại sao ?

Dự trên kiến thức đã biết hãy giải thích cách index giúp tăng hiệu năng từ tầng logical đến tầng physical ?

---

## Related Topics

Kiến thức về Page là nền tảng để hiểu:

- [[B-Tree & Hash Table Data Structure]] — Mỗi node trong B-Tree tương ứng với 1 Page trên disk. Node size = Page size giúp tối ưu Disk I/O
- [[Indexes and Indexing Strategy]] — Mỗi lần tra cứu index = đọc 1 Page. Hiểu Page giúp hiểu chi phí thực sự của index lookup
- [[File Format]] — Parquet/ORC cũng tổ chức dữ liệu theo Page (tuy khái niệm hơi khác: Row Group → Column Chunk → Page)
- [[Partitioning Strategy]] — Partition giúp giảm số lượng Page cần đọc bằng cách Partition Pruning