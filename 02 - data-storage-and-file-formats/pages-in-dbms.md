# Page in DBMS

## ❓ Vấn đề

Database không đọc từng byte hay từng row một cách tùy ý. Nếu mỗi lần truy vấn phải thực hiện disk I/O cho từng record nhỏ, chi phí seek và latency sẽ lớn hơn rất nhiều so với chính lượng dữ liệu được đọc.

Vì vậy câu hỏi cốt lõi là: làm sao tổ chức dữ liệu trên disk để mỗi lần đọc/ghi vừa đủ lớn, vừa đủ hiệu quả, và vẫn dễ quản lý khi record thay đổi kích thước?

## 💡 Giải pháp & Tư duy

DBMS giải bài toán này bằng cách chia dữ liệu thành các khối cố định gọi là **Page** hoặc **Block**. Thay vì làm việc trực tiếp với row trên disk, engine làm việc với page:

- bảng trên disk thực chất là tập các pages
- index trên disk cũng là tập các pages
- buffer pool trong RAM cũng cache theo page, không cache theo row

Tư duy quan trọng là: ở tầng physical, tối ưu query thường đồng nghĩa với **giảm số page phải đọc** chứ không chỉ giảm số row logic.

## 🔧 Công cụ / Khái niệm ra đời

### Bảng trên disk được tổ chức theo page

```text
TABLE FILE (on disk)
├── Page 0
├── Page 1
├── Page 2
└── Page N
```

Mỗi page thường có kích thước cố định như `4KB`, `8KB`, `16KB`.

### Cấu trúc thường gặp của một page

```text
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

- **Page Header**: metadata như `page_id`, `page_type`, `record_count`, con trỏ đến free space.
- **Slot Directory**: danh sách offset trỏ đến từng record.
- **Free Space**: vùng còn trống để chèn hoặc update.
- **Records**: dữ liệu thực tế, có thể gồm fixed-length fields và variable-length fields.

### Tại sao cần Slot Directory?

Nếu record dài ngắn khác nhau, DBMS không thể giả định row nào cũng nằm ở offset cố định. Slot directory giúp record có thể di chuyển bên trong page mà các con trỏ logic vẫn ổn định: chỉ cần cập nhật lại offset trong slot.

## 📌 Key Concepts

- **Page là đơn vị I/O cơ bản**: engine đọc/ghi page vào RAM, không thao tác trực tiếp trên từng row từ disk.
- **Page size ảnh hưởng trực tiếp đến hiệu năng**: page lớn giảm số lần I/O nhưng dễ đọc thừa dữ liệu; page nhỏ giảm over-read nhưng tăng số lần seek.
- **Một node trong B-Tree thường map với một page**: vì vậy chiều cao của cây gần như chính là số page reads cần để tra cứu index.
- **Buffer pool cache theo page**: nếu page đã nằm trong RAM, query có thể tránh được disk I/O hoàn toàn.
- **Page compaction**: khi update/delete làm page bị phân mảnh, DBMS có thể dồn lại records và chỉ sửa slot offsets.

## 💻 Code Example

### Ví dụ cấu trúc slotted page

```sql
-- Example table
CREATE TABLE student (
    student_id INT,
    gender CHAR(1),
    name VARCHAR(50),
    address VARCHAR(255)
);
```

```text
Page Header
  page_id = 12
  page_type = DATA
  record_count = 2
  free_space_offset = 96

Slot Directory
  slot 0 -> offset 180
  slot 1 -> offset 120

Record at offset 120
  student_id = 2
  gender = 'F'
  off_name = 12
  off_address = 20
  variable bytes = "An", "Hanoi"

Record at offset 180
  student_id = 1
  gender = 'M'
  off_name = 12
  off_address = 22
  variable bytes = "Nguyen Van A", "Ho Chi Minh City"
```

```python
# Pseudo code: page lookup through slot directory
page = read_page(page_id=12)
slot = page.slot_directory[1]
record = page.read_record_at(slot.offset)
print(record["student_id"])
```

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"database page structure slot directory records"`
- `"slotted page organization DBMS"`
- `"buffer pool page management database"`
- Nguồn gợi ý: CMU Database Group, Database Internals

## 🔗 Related Notes

- [[b-tree-hash-table-data-structure]] — mỗi node B-Tree thường tương ứng với một page trên disk.
- [[indexes-and-indexing-strategy]] — index nhanh vì giảm số page phải đọc.
- [[partitioning-strategy]] — partition pruning giúp giảm số page cần scan.
- [[file-formats]] — Parquet và ORC cũng có tư duy chia data thành đơn vị đọc/ghi, dù cấu trúc khác DBMS page.

## 🧠 Quiz

**Q1: Tại sao database không đọc từng row trực tiếp từ disk?**
<details>
<summary>👁️ Xem đáp án</summary>
Disk I/O có overhead lớn. Nếu đọc từng row nhỏ lẻ thì chi phí seek và latency áp đảo hoàn toàn lượng dữ liệu thực tế. Đọc theo page giúp amortize chi phí I/O và tận dụng bandwidth tốt hơn.
</details>

**Q2: Slot directory giải quyết vấn đề gì?**
<details>
<summary>👁️ Xem đáp án</summary>
Nó cho phép record di chuyển bên trong page mà không làm hỏng cách tham chiếu logic. Chỉ cần cập nhật offset trong slot thay vì phải sửa mọi con trỏ đang tham chiếu tới record.
</details>

**Q3: Vì sao hiểu page lại quan trọng khi học index?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì hiệu năng của index ở tầng physical được đo bằng số page reads. Một B-Tree thấp hơn nghĩa là cần ít lần đọc page hơn để đi từ root đến leaf.
</details>

---
**Tags:** #data-engineering #storage #dbms #page #concept #beginner
