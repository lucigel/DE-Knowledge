# B-Tree & Hash Table Data Structure

## ❓ Vấn đề

Khi database có hàng triệu records, mỗi câu `SELECT * FROM users WHERE id = 123` phải quét toàn bộ bảng (full table scan) — tức đọc từng row một cho đến khi tìm thấy. Với 10 triệu rows trên disk, mỗi query có thể mất hàng chục giây. Scale lên hàng trăm queries/giây thì hệ thống sập.

Câu hỏi đặt ra: làm sao để nhảy thẳng đến row cần tìm mà không phải scan toàn bộ?

## 💡 Giải pháp & Tư duy

Ý tưởng cốt lõi: xây dựng **cấu trúc dữ liệu phụ** (index) giúp tìm kiếm nhanh hơn. Có 2 hướng tiếp cận chính:

1. **Cây cân bằng (B-Tree):** Sắp xếp keys theo thứ tự, cho phép tìm kiếm bằng binary search trên cây. Tối ưu cho disk I/O vì mỗi node = 1 page trên disk → giảm số lần đọc đĩa xuống chỉ 3-4 lần cho hàng triệu records.

2. **Bảng băm (Hash Table):** Dùng hàm toán học biến key thành vị trí trực tiếp trong mảng → truy cập O(1). Nhưng đánh đổi: mất khả năng range query và ordering.

**Trade-off chính:**

| Yếu tố                          | B-Tree Index                   | Hash Index           |
| ------------------------------- | ------------------------------ | -------------------- |
| Truy vấn `=`                 | Tốt O(log n)                  | O(1)                 |
| Truy vấn `<`, `>`, `BETWEEN` | Tốt                            | Không hỗ trợ         |
| Thứ tự dữ liệu               | Có duy trì                     | Không duy trì        |
| Hỗ trợ `ORDER BY`            | Có                             | Không                |
| Collision                    | Không                          | Có thể xảy ra        |
| Disk I/O                     | Tối ưu cho disk                | Tối ưu cho memory    |
| Phổ biến                     | Rất phổ biến (default)         | Hạn chế, ít dùng     |
| Use case chính               | General purpose, range queries | Exact match, caching |

## 🔧 Công cụ / Khái niệm ra đời

### B-Tree (Balanced Tree)

Cấu trúc cây tìm kiếm cân bằng được thiết kế đặc biệt cho hệ thống lưu trữ trên disk. Đây là **default index type** trong hầu hết DBMS (PostgreSQL, MySQL, Oracle).

**Đặc điểm chính:**
- **Balanced (Cân bằng)**: Tất cả leaf nodes đều ở cùng một độ sâu
- **Sorted (Sắp xếp)**: Dữ liệu được sắp xếp theo thứ tự
- **Multi-way tree**: Mỗi node có thể chứa nhiều keys và nhiều con
- **Disk-optimized**: Giảm thiểu số lần đọc/ghi đĩa

**Cấu trúc B-Tree:**

Gồm 3 loại node chính:
1. **Root Node** (Node gốc): Node ở đỉnh cây
2. **Internal Nodes** (Node nội bộ): Các node ở giữa, chứa keys và pointers dẫn đường
3. **Leaf Nodes** (Node lá): Node ở tầng cuối, chứa keys và pointers đến dữ liệu thực tế

![alt text](<image/B-Tree Structure.png>)

Cho B-Tree có **order M** (bậc M):
- Mỗi node có tối đa **M** children (con)
- Mỗi node (trừ root) có tối thiểu **⌈M/2⌉** children
- Root node có ít nhất 2 children (nếu không phải leaf)
- Mỗi node chứa tối đa **M-1** keys
- Mỗi node (trừ root) chứa tối thiểu **⌈M/2⌉ - 1** keys
- Tất cả leaf nodes ở cùng một level (cây cân bằng)

**Height (Độ cao):**
Với n keys → height = O(log_M n). Thực tế: 1 triệu records với fanout 100-200 → height ≈ 3-4.

#### Cách hoạt động của B-Tree

**1. Search Operation (Tìm kiếm)**

**Ví dụ cụ thể:** Tìm người có `age = 8`. Giả sử B-Tree index trên cột age:
1. Bắt đầu đi từ Root Node `[15]`
	- So sánh: `8 < 15` -> Đi sang nhánh trái
2. Internal Node `[7, 12]`
	- So sánh: `7 < 8 < 12` -> Đi sang nhánh giữa (con thứ 2)
3. Leaf Node `[8, 10]`
	- Tìm thấy key `[8]`
	- Lấy pointer từ entry `(8, ptr)` - Truy cập vào bản ghi thực tế  

**Time Complexity:**
- Best case: O(1) - tìm thấy ngay ở root 
- Average & Worst case: O(log n) - phải đi từ root đến leaf 
- Số lần đọc đĩa = height của tree (thường 3-4 lần)

**2. Insert Operation (Thêm mới)**

Khi insert một key mới vào B-Tree:
1. **Tìm leaf node phù hợp** để insert (giống search)
2. **Insert key vào leaf node** theo thứ tự sorted
3. **Nếu node đầy** (số keys = M-1):
    - **Split node** thành 2 nodes
    - Đẩy middle key lên parent node
    - Nếu parent cũng đầy → tiếp tục split lên trên
    - Có thể tạo root mới (tăng height của tree)

**3. Delete Operation (Xóa)**

Khi delete một key:
1. **Tìm và xóa key** từ node
2. **Nếu node thiếu keys** (< minimum):
    - **Borrow** key từ sibling node (node anh em)
    - Hoặc **Merge** với sibling node
    - Cập nhật parent node
    - Có thể giảm height của tree

#### Leaf Node Storage và Pointers

Leaf nodes không lưu trữ toàn bộ dữ liệu của bảng mà chỉ lưu **Keys** (Giá trị của cột được index) và **Pointers** (Con trỏ trỏ đến bản ghi thực tế).
Cấu trúc một leaf node: `[ (key1, ptr1), (key2, ptr2), (key3, ptr3), ... ]`

Khi có nhiều bản ghi có cùng giá trị key (duplicate keys), có 2 cách xử lý:
1. **Danh sách pointers**: Một entry chứa list of pointers `(8, [ptr_to_id2, ptr_to_id3])`
2. **Nhiều entries riêng biệt**: Mỗi bản ghi có một entry riêng cho cùng một key.

Các loại Pointers trong B-Tree index có thể là:
- **ROWID (Postgres, Oracle)**: Con trỏ logic đến địa chỉ vật lý của row (page_number, tuple_index).
- **Primary Key (MySQL InnoDB)**: Secondary index lưu pointer đến primary key, sau đó dùng primary key để tìm row trong clustered index.
- **Page + Offset (Tuple ID)**: Trỏ trực tiếp đến vị trí vật lý trên đĩa (page number, offset).

#### B-Tree Variants

**1. B+ Tree (Phổ biến nhất)**
Đây là biến thể phổ biến nhất của B-Tree, được sử dụng trong hầu hết các DBMS.
- **Tất cả data pointers chỉ ở leaf nodes**
- Internal nodes chỉ chứa keys để định hướng (routing), không chứa pointers đến data
- **Leaf nodes được liên kết với nhau** bằng linked list → dễ dàng scan tuần tự
- Internal nodes chứa nhiều keys hơn → fanout cao hơn → tree thấp hơn

![B+TreeStructure.png](B+TreeStructure.png)

**Tại sao DBMS dùng B+ Tree thay vì B-Tree?**
- Range queries nhanh hơn rất nhiều nhờ linked list ở leaf level.
- Fewer disk I/Os cho sequential scans.
- Internal nodes nhỏ hơn (vì không lưu pointers) nên có thể chứa nhiều keys hơn trên mỗi page disk.

**2. B* Tree**
- Variant của B+ Tree, yêu cầu node phải đầy ít nhất 2/3 thay vì 1/2.
- Trì hoãn việc split operation bằng cách redistribute keys sang node anh em trước khi split. Ít dùng trong thực tế.

#### Disk I/O Optimization

Tại sao B-Tree tốt cho disk?
1. **High fanout** (mỗi node nhiều children): Node size thường được cấu hình bằng disk page size (thường 4KB-16KB). Mỗi node đọc lên chứa rất nhiều keys giúp tree thấp.
2. **Minimize disk reads**: Số lần đọc đĩa bằng đúng height của tree. Với 10 triệu records, worst case chỉ cần khoảng 4 disk reads.
3. **Locality of reference**: Sequential access tận dụng disk prefetching, leaf nodes liên kết với nhau bằng linked list.

#### Use Cases của B-Tree Index

B-Tree/B+ Tree là lựa chọn mặc định cho hầu hết các index trong DBMS. Dùng rất tốt cho:
- **Range Queries:** `BETWEEN`, `<`, `>`
- **Sorting:** `ORDER BY`
- **Grouping:** `GROUP BY`
- **Prefix Matching:** `LIKE 'abc%'`
- **Min/Max Queries:** `MAX(salary)`, `MIN(age)`
- **Join Operations:** Foreign key index tăng tốc JOIN.

---

### Hash Table (Hash Index)

**Hash Index** là loại chỉ mục sử dụng **hàm băm (hash function)** để ánh xạ giá trị của cột (key) thành một **vị trí (bucket)** trong bảng băm (hash table), nhằm truy xuất dữ liệu cực nhanh.

```
Key → Hash Function → Hash Value → Bucket → Pointer to Data
```

**Đặc điểm chính:**
- **Fast lookup**: O(1) average case cho equality search
- **No ordering**: Không duy trì thứ tự của keys
- **Memory-optimized**: Thường dùng trong memory (RAM) hơn là disk
- **Collision prone**: Nhiều keys có thể có cùng hash value

**Khi nào dùng Hash Index?**
- Truy vấn chính xác: `WHERE id = 123`
- Cache lookups (Redis, Memcached)
- Unique constraint checking
- In-memory databases

#### Cấu trúc Hash Table

Gồm 2 thành phần chính:
1. **Buckets Array**: Mảng các buckets (slots) chứa dữ liệu
2. **Hash Function**: Hàm để tính bucket index

Mỗi bucket thường chứa:
- Hash value (có thể cache để so sánh nhanh)
- Original key (để verify khi collision)
- Pointer(s) đến bản ghi thực tế

#### Cách hoạt động

**1. Hash Function**
Hàm băm quyết định chất lượng của hash table. Yêu cầu của hash function tốt: Deterministic, phân bố đều (uniform distribution), tính toán nhanh, ít va chạm (minimize collisions).
Các phương pháp phổ biến:
- **Division Method:** `h(key) = key mod m` (m là số buckets).
- **Multiplication Method:** `h(key) = ⌊m × (key × A mod 1)⌋`
- **Universal Hashing:** Dùng các tham số ngẫu nhiên.

**2. Lookup Operation**
Tìm kiếm record với `id = 456`:
1. Hash key: Tính `h(456) = 456 mod 10 = 6`
2. Access bucket 6 trực tiếp.
3. Verify key matches: so sánh stored key với 456.
4. Follow pointer tới bản ghi thực tế.
Time complexity là O(1) ở average case và O(n) ở worst case (nếu bị gom vào 1 bucket).

**3. Collision Handling**
**Collision** xảy ra khi 2 keys khác nhau có cùng hash value `h(key1) = h(key2)`.
Các kỹ thuật xử lý collision:
- **Chaining (Separate Chaining):** Mỗi bucket chứa một **linked list** các entries.
  - *Ưu điểm:* Đơn giản, dễ implement, không bị đầy, dễ delete.
  - *Nhược điểm:* Tốn thêm memory cho pointer, cache unfriendly vì các node nằm rải rác trên memory.
- **Open Addressing (Linear Probing):** Khi collision, tìm bucket tiếp theo còn trống.
  - *Ưu điểm:* Không cần extra memory, cache friendly (nằm liền kề nhau trên memory).
  - *Nhược điểm:* Primary clustering (các keys bị gom cục lại), delete phức tạp (cần tombstone), bảng có thể bị đầy.

## 📌 Key Concepts

- **B+ Tree** là biến thể phổ biến nhất: tất cả data pointers chỉ ở leaf nodes, leaf nodes liên kết nhau bằng linked list → range scan cực hiệu quả. Hầu hết DBMS thực tế dùng B+ Tree thay vì B-Tree thuần.
- **Leaf Node Storage:** Leaf nodes không lưu toàn bộ row data, mà chỉ lưu `(key, pointer)`. Pointer có thể là ROWID (Postgres), Primary Key (MySQL InnoDB), hoặc Page+Offset.
- **Disk I/O Optimization:** Node size = disk page size (4KB-16KB) → mỗi node đọc đúng 1 page. Với 10 triệu records, worst case chỉ cần 4 disk reads.
- **Collision trong Hash Table:** Xảy ra khi 2 keys khác nhau có cùng hash value. Xử lý bằng **Chaining** (linked list tại mỗi bucket) hoặc **Open Addressing** (tìm bucket kế tiếp).
- **B-Tree hỗ trợ:** range queries, ORDER BY, GROUP BY, prefix matching (LIKE 'abc%'), MIN/MAX, JOIN operations.
- **Hash Index chỉ hỗ trợ:** exact match (`=`), unique constraint checking, hash join. Không hỗ trợ range, ordering.

## 💻 Code Example

### B-Tree: Search Operation

```python
# Pseudocode: B-Tree search traverses from root to leaf
# Each level = 1 disk read
def btree_search(node, key):
    if node.is_leaf():
        return node.find(key)  # Search within leaf entries
    
    i = 0
    while i < node.num_keys and key > node.keys[i]:
        i += 1
    return btree_search(node.children[i], key)  # Recurse into child
```

### B-Tree: Insert with Split

```
Before (B-Tree order 3):
    [10]
   /    \
[5,8]  [12,15]

Insert 9:
- Find position: leaf node [5,8]
- Node full (max 2 keys) → Split!

After:
      [8, 10]           ← Middle key 8 pushed up
     /   |    \
   [5]  [9]  [12,15]    ← 2 new nodes created
```

### Hash Table: Lookup Operation

```python
def hash_lookup(hash_table, key, num_buckets):
    # Step 1: Compute hash value
    bucket_index = hash(key) % num_buckets
    
    # Step 2: Access bucket directly — O(1)
    bucket = hash_table[bucket_index]
    
    # Step 3: Handle collision — linear search in chain
    for entry in bucket:
        if entry.key == key:
            return entry.pointer  # Found!
    
    return None  # Not found
```

### SQL Use Cases cho B-Tree Index

```sql
-- Range query: B-Tree traverses leaf linked list
SELECT * FROM users WHERE age BETWEEN 18 AND 25;

-- Sorting: B-Tree already sorted → no extra sort needed
SELECT * FROM posts ORDER BY created_at DESC LIMIT 10;

-- Composite index: (user_id, created_at)
CREATE INDEX idx_user_posts ON posts(user_id, created_at);

-- This query fully utilizes the composite index
SELECT * FROM posts 
WHERE user_id = 123 
  AND created_at > '2024-01-01'
ORDER BY created_at DESC;
```

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"B-Tree vs B+ Tree structure comparison"`
- `"hash table chaining vs open addressing diagram"`
- `"B+ Tree leaf node linked list range scan"`
- Nguồn gợi ý: Use The Index, Luke (use-the-index-luke.com), CMU Database Group slides

## 🔗 Related Notes

- [[Indexes and Indexing Strategy]] — B-Tree và Hash là hai cấu trúc dữ liệu chính để xây dựng Index trong DBMS.
- [[Page in DBMS]] — Mỗi node trong B-Tree tương ứng với một Page trên disk, hiểu Page giúp hiểu tại sao B-Tree tối ưu cho Disk I/O.
- [[File Format]] — ORC sử dụng built-in index (B-Tree style) ngay trong file format.
- [[Advanced SQL Technique]] — Hiểu index giúp tối ưu hóa các truy vấn phức tạp (CTE, Window Function).

## 🧠 Quiz

**Q1: B-Tree và Hash Index khác nhau cơ bản ở điểm nào? Khi nào nên dùng loại nào?**

<details>
<summary>👁️ Xem đáp án</summary>

B-Tree tổ chức dữ liệu theo dạng cây cân bằng, hỗ trợ truy vấn phạm vi (Range queries), tìm kiếm prefix, sắp xếp và lấy Min/Max với độ phức tạp `O(log n)`. 
Hash Index dùng hàm băm ánh xạ khóa tới các bucket, chỉ hỗ trợ tìm kiếm chính xác (Exact match) với độ phức tạp `O(1)`.
- **Dùng B-Tree:** Hầu hết các trường hợp thông thường (General purpose), khi cần sort, group, hoặc tìm kiếm theo khoảng giá trị.
- **Dùng Hash:** Khi cần cache lookups trên RAM (như Redis) hoặc các tình huống chỉ query theo một ID cụ thể.

</details>

**Q2: Tại sao B+ Tree được ưa chuộng hơn B-Tree thuần trong hầu hết DBMS?**

<details>
<summary>👁️ Xem đáp án</summary>

B+ Tree có 3 ưu điểm chính so với B-Tree thuần:
1. Tất cả data pointers chỉ ở leaf nodes → internal nodes nhỏ hơn → chứa nhiều keys hơn → fanout cao → tree thấp hơn → ít disk reads hơn.
2. Leaf nodes liên kết nhau bằng linked list → range scan chỉ cần duyệt linked list thay vì traverse lên xuống tree nhiều lần.
3. Delete logic đơn giản hơn vì data chỉ ở leaf level.

</details>

**Q3: Hash Index có hỗ trợ ORDER BY không? Tại sao?**

<details>
<summary>👁️ Xem đáp án</summary>

Không. Hash function biến key thành hash value — mất hoàn toàn thông tin về thứ tự. Ví dụ: `h(1)=7`, `h(2)=3`, `h(3)=9` — dù keys là 1,2,3 nhưng hash values không theo thứ tự nào. Muốn ORDER BY phải full scan rồi sort lại → mất toàn bộ lợi thế của index.

</details>

**Q4: Giải thích mối quan hệ giữa height của B-Tree và số lần Disk I/O khi tìm kiếm.**

<details>
<summary>👁️ Xem đáp án</summary>

Mỗi node trong B-Tree tương ứng với 1 page trên disk. Khi search, hệ thống phải đọc 1 node ở mỗi level (root → internal → leaf). Do đó, số lần disk I/O chính bằng height (độ cao) của tree. 
Với fanout 200 và 10 triệu records: height ≈ 4 → chỉ cần khoảng 4 lần đọc đĩa (worst case). Thực tế root node thường được cache trong RAM → chỉ tốn 2-3 disk reads.

</details>

**Q5: So sánh Chaining và Open Addressing để xử lý collision trong Hash Table.**

<details>
<summary>👁️ Xem đáp án</summary>

**Chaining (Separate Chaining):** Mỗi bucket chứa linked list. 
- *Ưu điểm:* đơn giản, không bao giờ đầy, delete dễ. 
- *Nhược điểm:* tốn memory cho pointers, cache unfriendly (dữ liệu nằm rải rác trên RAM).

**Open Addressing (Linear Probing):** Khi collision, tìm slot trống kế tiếp. 
- *Ưu điểm:* không tốn extra memory, cache friendly (contiguous memory). 
- *Nhược điểm:* bị clustering (keys tập trung), delete cần tombstone, bảng có thể bị đầy.

Trong DBMS: Chaining phổ biến hơn vì dataset có thể lớn lên không giới hạn. Trong in-memory systems (Redis): Open Addressing phổ biến hơn vì tận dụng tốt cache efficiency.

</details>

---
**Tags:** #data-engineering #data-structure #b-tree #hash-table #index #foundation #concept #intermediate
