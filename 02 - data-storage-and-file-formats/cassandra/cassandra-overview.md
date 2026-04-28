# Apache Cassandra — Overview

## ❓ Vấn đề Tool này giải quyết

Relational databases như PostgreSQL hay MySQL rất mạnh khi cần transaction chặt chẽ, join linh hoạt, và mô hình dữ liệu normalized. Nhưng khi hệ thống cần các đặc tính sau cùng lúc, chúng bắt đầu gặp giới hạn:

- write throughput cực cao
- scale ngang trên nhiều máy
- không có single point of failure
- replicate qua nhiều data centers
- chấp nhận hy sinh một phần query flexibility để lấy availability

Ví dụ điển hình là telemetry, time-series events, user activity logs, recommendation signals, hoặc các ứng dụng global cần luôn ghi được ngay cả khi một node hay một DC gặp lỗi.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

### 1. Peer-to-peer architecture

Cassandra không dùng mô hình master-slave truyền thống. Mọi node gần như ngang hàng. Bất kỳ node nào nhận request cũng có thể đóng vai trò **coordinator** để xử lý request đó.

Điều này giúp:

- tránh single point of failure
- thêm node dễ hơn
- traffic có thể phân tán đều hơn

### 2. Partitioning bằng consistent hashing

Mỗi row được xác định node lưu trữ thông qua **partition key**:

1. lấy partition key
2. hash thành token
3. token map vào vị trí trong ring
4. node chịu trách nhiệm token range đó sẽ lưu dữ liệu

Khi thêm hoặc bớt node, chỉ một phần token ranges cần rebalance, thay vì phải redistribute toàn bộ data.

### 3. Replication và tunable consistency

Cassandra replicate dữ liệu ra nhiều nodes theo **Replication Factor (RF)**. Ví dụ `RF = 3` nghĩa là mỗi partition có 3 bản sao.

Consistency được chọn tại thời điểm query thông qua **Consistency Level (CL)**:

- `ONE`: nhanh, availability cao
- `QUORUM`: cân bằng giữa latency và correctness
- `ALL`: mạnh hơn nhưng dễ fail hơn nếu thiếu replica

Nguyên tắc quen thuộc:

- nếu `R + W > RF` thì có cơ hội đọc được dữ liệu mới nhất cao hơn
- đổi lại latency và failure sensitivity cũng tăng

### 4. Write path

Write path của Cassandra được thiết kế cực kỳ tối ưu cho throughput:

1. coordinator nhận write
2. forward tới các replica liên quan
3. mỗi replica append vào **commit log**
4. đồng thời ghi vào **memtable** trong RAM
5. khi memtable đủ lớn, flush xuống disk thành **SSTable** immutable

Điểm mạnh ở đây là write chủ yếu là **sequential append + in-memory update**, tránh random B-Tree updates như nhiều RDBMS.

### 5. Read path

Read path phức tạp hơn write path vì data có thể nằm rải ở nhiều SSTables:

1. xác định replicas theo partition key
2. kiểm tra memtable trước
3. kiểm tra Bloom filter để biết SSTable nào có thể chứa key
4. đọc index/summary để tìm offset trong SSTable
5. merge kết quả từ nhiều SSTables nếu cần
6. reconcile theo timestamp/version

Vì vậy Cassandra thường nổi tiếng là **write-optimized**, còn read performance tốt nhất khi data model được thiết kế đúng access pattern.

### 6. Data model: partition key và clustering key

Đây là phần quan trọng nhất khi dùng Cassandra.

- **Partition key** quyết định dữ liệu nằm ở node nào.
- **Clustering columns** quyết định thứ tự sắp xếp dữ liệu bên trong partition.

Một bảng Cassandra được thiết kế theo query pattern chứ không theo normalization. Bạn thường phải hỏi trước:

- query sẽ filter theo khóa nào?
- một partition có thể phình to tới mức nào?
- cần sort theo chiều nào?
- có query cross-partition không?

### 7. Compaction, tombstones, repair

Do dữ liệu được ghi thành nhiều SSTables immutable, Cassandra cần background maintenance:

- **Compaction**: gộp SSTables, loại bỏ dữ liệu cũ và tombstones
- **Tombstones**: marker cho delete/update, chưa xóa vật lý ngay lập tức
- **Repair**: đồng bộ replica để các bản sao hội tụ về cùng trạng thái

Nếu tombstones tích tụ quá nhiều hoặc partition quá lớn, hiệu năng read có thể giảm mạnh.

## 💻 Cú pháp / Code Examples

```sql
-- Keyspace with multi-DC replication
CREATE KEYSPACE ecommerce
WITH replication = {
  'class': 'NetworkTopologyStrategy',
  'dc1': 3,
  'dc2': 2
};
```

```sql
-- Query-first table design
CREATE TABLE ecommerce.orders_by_customer (
    customer_id UUID,
    order_date TIMESTAMP,
    order_id UUID,
    amount DECIMAL,
    status TEXT,
    PRIMARY KEY ((customer_id), order_date, order_id)
) WITH CLUSTERING ORDER BY (order_date DESC, order_id ASC);
```

```sql
-- Fast: full partition lookup
SELECT *
FROM ecommerce.orders_by_customer
WHERE customer_id = 3d9f4b5c-1111-2222-3333-444455556666;
```

```sql
-- Fast: partition lookup + clustering range
SELECT *
FROM ecommerce.orders_by_customer
WHERE customer_id = 3d9f4b5c-1111-2222-3333-444455556666
  AND order_date >= '2026-01-01';
```

```sql
-- Anti-pattern: missing partition key
-- This would require scanning across the cluster
SELECT *
FROM ecommerce.orders_by_customer
WHERE status = 'pending';
```

## ⚠️ Gotchas & Common Mistakes

- **Thiết kế như RDBMS**: normalize rồi kỳ vọng join linh hoạt là sai tư duy với Cassandra.
- **Partition quá lớn**: một customer có hàng chục triệu rows trong cùng partition sẽ làm read, compaction và repair rất nặng.
- **Dùng query không theo partition key**: Cassandra không sinh ra cho ad-hoc analytics kiểu SQL warehouse.
- **Xóa quá nhiều tạo tombstones**: hệ thống vẫn phải xử lý chúng trong read path và compaction.
- **Lạm dụng consistency level thấp**: `ONE` rất nhanh, nhưng nếu không hiểu trade-off thì dễ gặp stale reads.
- **Không tính tới repair/operational cost**: cluster lớn nhưng không repair tốt sẽ drift giữa replicas.

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"cassandra ring topology consistent hashing"`
- `"cassandra write path commit log memtable sstable"`
- `"cassandra read path bloom filter sstable"`
- Nguồn gợi ý: DataStax docs, Cassandra docs, The Last Pickle blog

## 🔗 Related Notes

- [[partitioning-strategy]] — Cassandra partitioning là một dạng tư duy chia dữ liệu để scale ngang.
- [[redis-overview]] — Redis in-memory và low-latency, Cassandra on-disk và distributed-write optimized.
- [[kafka-internals]] — write path append-heavy có tinh thần gần với log-structured design.
- [[b-tree-hash-table-data-structure]] — Cassandra không dùng B-Tree làm access path chính như RDBMS truyền thống.

## 🧠 Quiz

**Q1: Vì sao Cassandra ghi rất nhanh so với nhiều RDBMS?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì write path chủ yếu là append vào commit log và ghi vào memtable trong RAM, sau đó flush thành SSTables immutable. Nó tránh phần lớn random updates lên B-Tree và giảm lock/contention ở write path.
</details>

**Q2: Partition key và clustering key khác nhau thế nào?**
<details>
<summary>👁️ Xem đáp án</summary>
Partition key quyết định data nằm ở node nào trong cluster. Clustering key quyết định thứ tự sắp xếp dữ liệu bên trong partition đó. Muốn query Cassandra hiệu quả, gần như luôn phải đi qua partition key trước.
</details>

**Q3: Vì sao Cassandra được gọi là query-first database?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì schema nên được thiết kế từ access pattern thực tế. Bạn thường tạo bảng dựa trên query cần chạy, thay vì tạo mô hình normalized rồi mong database tự tối ưu cho mọi loại truy vấn.
</details>

**Q4: Tombstones nguy hiểm ở điểm nào?**
<details>
<summary>👁️ Xem đáp án</summary>
Chúng không biến mất ngay mà tồn tại cho tới khi compaction xử lý. Nếu tombstones tích tụ nhiều, read path và compaction trở nên nặng, gây latency cao và thậm chí timeout.
</details>

---
**Tags:** #data-engineering #storage #cassandra #nosql #distributed #tool #intermediate
