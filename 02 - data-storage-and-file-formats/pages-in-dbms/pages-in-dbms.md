# Page in DBMS

## ❓ Vấn đề

Disk I/O không đọc từng byte — nếu database đọc từng record riêng lẻ (vài chục bytes mỗi lần), chi phí seek time + rotational latency trên HDD sẽ **lớn hơn** thời gian đọc data thực tế. Cần một cơ chế đọc/ghi theo **khối lớn** để tận dụng bandwidth của disk.

## 💡 Giải pháp & Tư duy

DBMS quy định mỗi lần đọc/ghi một khối cố định (4KB / 8KB / 16KB) gọi là **Page** (hay Block). Bảng mà ta thấy trên database, bản chất ở tầng physical là **1 file trên disk gồm nhiều pages:**

```
TABLE FILE (on disk)
 ├── Page 0
 ├── Page 1
 ├── Page 2
 └── Page N

Table = File = tập các Pages
```

Mỗi lần database cần data → đọc nguyên 1 page vào memory (kể cả chỉ cần 1 record). Trade-off: đọc thừa data nhưng amortize overhead của disk seek.

## 🔧 Công cụ / Khái niệm ra đời

### Cấu trúc bên trong 1 Page

```
+----------------------+
| Page Header          |  ← page_id, page_type, record_count, free_space_offset
+----------------------+
| Slot Directory       |  ← danh sách offset trỏ đến từng record
+----------------------+
| Free Space           |  ← vùng trống chưa sử dụng
+----------------------+
| Records              |  ← dữ liệu thực tế (fixed + variable fields)
+----------------------+
```

**Page Header:** metadata — page ID, loại page (data/index), số record, pointer đến free space.

**Slot Directory:** mảng offset trỏ đến vị trí từng record trong page. Record không cần nằm liên tục — có thể di chuyển trong page mà chỉ cần cập nhật slot.

**Records:** chứa dữ liệu thật. Mỗi record gồm fixed-length fields (INT, CHAR) + variable-length fields (VARCHAR) với offset table để biết vị trí.

## 📌 Key Concepts

- **Page size là fixed:** PostgreSQL default 8KB, MySQL InnoDB default 16KB. Mỗi node trong B-Tree index = 1 page → số lần disk I/O khi search = height of tree.
- **Slot Directory + indirect addressing:** Record có thể di chuyển trong page (do compaction) mà external pointer vẫn valid — chỉ cần cập nhật slot offset.
- **Offset formula:** `absolute_address = base + offset`. Slot offset tính từ đầu page, field offset tính từ đầu record, variable-length offset tính từ đầu variable part.
- **Page size không phải càng lớn càng tốt:** Page lớn → đọc nhiều data thừa nếu chỉ cần 1 record. Page nhỏ → nhiều disk seeks nếu cần nhiều records liên tiếp. Cần balance theo workload.
- **Buffer Pool:** DBMS cache pages trong RAM. Page nào được truy cập thường xuyên → giữ trong buffer pool → tránh disk I/O. Đây là lý do database nhanh dần khi "warm up".

## 💻 Code Example

### Ví dụ: Dữ liệu thực trong 1 Page (page_size = 256 bytes)

```
Table: Student
  student_id  INT       (4 bytes)  -- fixed length
  gender      CHAR(1)   (1 byte)   -- fixed length
  name        VARCHAR              -- variable length
  address     VARCHAR              -- variable length

Page Header (bytes 0-15):
+-----------------------------+
| page_id = 12                |
| page_type = DATA            |
| record_count = 2            |
| free_space_offset = 96      |
+-----------------------------+

Slot Directory (bytes 16-31):
+-----------------------------+
| slot 0 → offset 180         |  → Record 0 starts at byte 180
| slot 1 → offset 120         |  → Record 1 starts at byte 120
+-----------------------------+

Record 1 (at byte 120):
+--------------------------------------------------+
| Record Header (null_bitmap, var_count)            |
| student_id = 2   (4B)                            |
| gender = 'F'     (1B)                            |
| off_name = 12    (2B)  → variable part offset    |
| off_address = 20 (2B)                            |
| name bytes = "An"                                |
| address bytes = "Hanoi"                          |
+--------------------------------------------------+

Record 0 (at byte 180):
+--------------------------------------------------+
| student_id = 1   (4B)                            |
| gender = 'M'     (1B)                            |
| name bytes = "Nguyen Van A"                      |
| address bytes = "Ho Chi Minh City"               |
+--------------------------------------------------+
```

### Cấu trúc tổng thể

```
DISK
 └── Page
      ├── Header (metadata)
      ├── Slot Directory (offset pointers)
      └── Records
            ├── Fixed part (INT, CHAR)
            ├── Offset table (pointer to variable fields)
            └── Variable bytes (VARCHAR data)
```

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"database page structure slot directory records"`
- `"slotted page organization DBMS"`
- `"buffer pool page management database"`
- Nguồn gợi ý: CMU Database Group (Andy Pavlo lectures), Database Internals (Alex Petrov)

## 🔗 Related Notes

- [[B-Tree & Hash Table Data Structure1]] — mỗi node B-Tree = 1 page. Node size = page size tối ưu disk I/O
- [[indexes-and-indexing-strategy]] — mỗi lần tra cứu index = đọc 1 page
- [[file-formats]] — Parquet/ORC cũng tổ chức data theo Page (Row Group → Column Chunk → Page)
- [[partitioning-strategy]] — partition giúp giảm số page cần đọc qua partition pruning

## 🧠 Quiz

**Q1: Có phải page size càng lớn càng tốt không?**

<details>
<summary>👁️ Xem đáp án</summary>

Không. Page lớn (32KB+): đọc nhiều data thừa nếu query chỉ cần 1 record → lãng phí I/O và memory. Page nhỏ (2KB): mỗi query cần nhiều pages → nhiều disk seeks → chậm cho sequential scan. Optimal page size phụ thuộc workload: OLTP (random access, records nhỏ) → page nhỏ hơn. OLAP (sequential scan, batch) → page lớn hơn. Thực tế: 8KB-16KB là balance tốt nhất cho general workload.

</details>

---

**Q2: Giải thích cách index giúp tăng hiệu năng từ tầng logical đến tầng physical.**

<details>
<summary>👁️ Xem đáp án</summary>

**Logical:** Query `WHERE id = 123` → database engine chọn index scan thay vì table scan.
**Index traversal:** B-Tree traverse từ root → leaf, mỗi level = đọc 1 page → 3-4 page reads.
**Physical:** Leaf node chứa pointer (page_id, slot_offset) → seek đến đúng page chứa record → đọc 1 page nữa.

Tổng cộng: 4-5 page reads thay vì scan toàn bộ bảng (có thể hàng nghìn pages). Buffer pool cache root/internal nodes → thực tế chỉ 1-2 disk reads.

</details>

---
**Tags:** #data-engineering #storage #dbms #page #foundation #concept #beginner
