# Apache Cassandra — Overview

## ❓ Vấn đề

Relational databases (MySQL, PostgreSQL) được thiết kế cho consistency và strong ACID — nhưng khi scale lên hàng tỷ records với hàng nghìn writes/giây trên nhiều data centers, chúng gặp giới hạn:

- **Vertical scaling** đắt đỏ và có giới hạn vật lý
- **Single point of failure:** master node chết → toàn bộ hệ thống down
- **Write bottleneck:** tất cả writes đi qua master node duy nhất
- **Cross-datacenter replication** phức tạp và chậm

Cần database có thể: scale horizontally, chịu lỗi cao (no single point of failure), write throughput cực cao, và hoạt động across multiple data centers.

## 💡 Giải pháp & Tư duy

Thay vì master-slave architecture, dùng **peer-to-peer ring topology** — mọi node đều ngang hàng, không có master. Data được partition bằng **consistent hashing** và replicate trên nhiều nodes. Hy sinh strong consistency để đạt **high availability** (CAP theorem: chọn AP thay vì CP).

| Yếu tố | Cassandra | RDBMS (PostgreSQL) |
|---|---|---|
| Scaling | Horizontal (thêm nodes) | Vertical (thêm RAM/CPU) |
| Availability | Cực cao (no SPOF) | Medium (master failure) |
| Consistency | Tunable (eventual → strong) | Strong (ACID) |
| Write speed | Cực nhanh (append-only) | Medium (B-Tree update) |
| Query flexibility | Hạn chế (query by partition key) | SQL đầy đủ |

## 🔧 Công cụ / Khái niệm ra đời

**Apache Cassandra** — distributed NoSQL database, được Facebook tạo ra năm 2008, open-sourced qua Apache. Kết hợp Amazon Dynamo (partitioning) và Google BigTable (column-family model).

## 📌 Key Concepts

- **Ring topology:** Nodes tổ chức thành vòng tròn. Mỗi node chịu trách nhiệm một range of tokens. Data distribute đều trên các nodes.
- **Consistent hashing:** Partition key → hash → xác định node. Thêm/xóa node chỉ ảnh hưởng neighbors.
- **Replication Factor (RF):** Số copies của data. RF=3 → chịu được 2 nodes fail.
- **Consistency Level (CL):** Tunable per query. ONE (nhanh), QUORUM (balance), ALL (strong).
- **Partition key vs Clustering key:** Partition key → node nào. Clustering key → thứ tự bên trong partition.
- **Write path:** Client → Coordinator → Commit log (append-only) → Memtable (memory) → SSTable (disk, immutable). Writes nhanh vì chỉ append.
- **Compaction:** Gom SSTables, xóa tombstones. Tương tự log compaction trong Kafka.
- **Query-first design:** Thiết kế table theo query patterns, KHÔNG theo normalization.

## 💻 Code Example

```sql
-- Create keyspace with multi-datacenter replication
CREATE KEYSPACE ecommerce
WITH replication = {
    'class': 'NetworkTopologyStrategy',
    'dc1': 3, 'dc2': 2
};

-- Partition key = customer_id, Clustering key = order_date DESC
CREATE TABLE ecommerce.orders (
    customer_id UUID,
    order_date TIMESTAMP,
    order_id UUID,
    amount DECIMAL,
    status TEXT,
    PRIMARY KEY (customer_id, order_date)
) WITH CLUSTERING ORDER BY (order_date DESC);

-- Insert
INSERT INTO ecommerce.orders (customer_id, order_date, order_id, amount, status)
VALUES (uuid(), toTimestamp(now()), uuid(), 99.99, 'completed');

-- Query by partition key (FAST)
SELECT * FROM ecommerce.orders WHERE customer_id = ?;

-- Range query on clustering key (FAST — sorted within partition)
SELECT * FROM ecommerce.orders
WHERE customer_id = ? AND order_date >= '2024-01-01';

-- AVOID: full cluster scan without partition key
-- SELECT * FROM ecommerce.orders WHERE status = 'pending';
```

## 🖼️ Diagram Suggestion

Tìm diagram với keywords:
- `"cassandra ring topology consistent hashing"`
- `"cassandra write path commit log memtable sstable"`
- Nguồn: DataStax docs, Cassandra: The Definitive Guide

## 🔗 Related Notes

- [[B-Tree & Hash Table Data Structure1]] — Cassandra dùng consistent hashing thay vì B-Tree
- [[redis-overview]] — Redis là in-memory, Cassandra là on-disk wide-column
- [[kafka-internals]] — Write path tương tự: append-only + compaction
- [[partitioning-strategy]] — Cassandra partitioning dựa trên consistent hashing

## 🧠 Quiz

**Q1: Tại sao Cassandra writes nhanh hơn RDBMS?**

<details>
<summary>👁️ Xem đáp án</summary>

Writes chỉ cần: append vào commit log (sequential I/O) → ghi vào memtable (in-memory). Không cần update B-Tree, không lock rows, không check constraints. Sequential write nhanh hơn random write (B-Tree update) gấp ~100x.

</details>

---

**Q2: Partition key và Clustering key khác nhau thế nào?**

<details>
<summary>👁️ Xem đáp án</summary>

Partition key quyết định **node nào** lưu data (qua consistent hashing). Clustering key quyết định **thứ tự sắp xếp** data bên trong partition. Query hiệu quả nhất khi specify partition key (đi thẳng đến node) + range trên clustering key (data đã sorted).

</details>

---
**Tags:** #data-engineering #storage #cassandra #nosql #distributed #tool #intermediate
