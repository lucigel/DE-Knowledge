# Redis Durability & High Availability Deep Dive

## ❓ Vấn đề Tool này giải quyết

Redis rất nhanh, nhưng production systems cần trả lời rõ:

- mất node thì sao?
- restart có mất dữ liệu không?
- failover tự động thế nào?
- scale ngang bằng cách nào?

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

### 1. Persistence

- **RDB**: snapshot theo thời điểm
- **AOF**: append write log để replay
- có thể kết hợp cả hai

### 2. Replication

Primary-replica để tăng HA/read scale (tùy pattern).

### 3. Sentinel

Giám sát nodes, phát hiện primary failure và trigger failover tự động.

### 4. Redis Cluster

Chia key space theo 16384 hash slots để scale ngang và giảm single-node bottleneck.

## 💻 Cú pháp / Code Examples

```conf
# Example redis.conf snippets
save 900 1
appendonly yes
appendfsync everysec
```

```bash
# Check replication role/state
redis-cli INFO replication
```

```bash
# Cluster slots overview
redis-cli CLUSTER SLOTS
```

## ⚠️ Gotchas & Common Mistakes

- tưởng replication = strong consistency (thực tế có replication lag)
- chỉ bật snapshot thưa khiến data loss window lớn
- dùng cluster mà key design không tính slot behavior
- không test failover trong staging trước khi production

## 🔗 Related Notes

- [[redis-overview]] — bản đồ tổng quan Redis.
- [[redis-data-structures-patterns]] — cấu trúc dữ liệu cho use cases cụ thể.
- [[redis-performance-anti-patterns]] — tối ưu latency/memory/network ở production.

## 🧠 Quiz

**Q1: RDB và AOF khác nhau ra sao về durability và overhead?**
<details>
<summary>👁️ Xem đáp án</summary>
RDB nhẹ hơn runtime nhưng có risk mất dữ liệu giữa snapshots; AOF durable hơn nhưng tốn I/O hơn. Nhiều hệ thống kết hợp cả hai để cân bằng.
</details>

**Q2: Sentinel và Cluster giải bài toán khác nhau thế nào?**
<details>
<summary>👁️ Xem đáp án</summary>
Sentinel tập trung HA/failover cho primary-replica setup; Cluster tập trung scale-out bằng hash slots kèm HA theo topology cluster.
</details>

---
**Tags:** #data-engineering #redis #durability #replication #ha #tool #intermediate
