# Redis Performance & Anti-patterns Deep Dive

## ❓ Vấn đề Tool này giải quyết

Redis nhanh trên benchmark không có nghĩa production sẽ luôn nhanh. Nhiều hệ thống gặp latency spikes do:

- hot keys
- key/value quá lớn
- scan keys sai cách
- memory fragmentation/eviction không kiểm soát

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

### 1. Hot key bottleneck

Một key bị truy cập quá nhiều có thể thành điểm nghẽn dù cluster lớn.

### 2. Memory pressure & eviction

Khi memory chạm ngưỡng, eviction policy quyết định key nào bị loại, ảnh hưởng trực tiếp correctness của cache semantics.

### 3. Command complexity matters

Một số commands có độ phức tạp cao trên datasets lớn, gây tăng latency đột biến.

### 4. Network + serialization overhead

Payload quá lớn và object encoding không hợp lý có thể làm mất lợi thế latency của Redis.

## 💻 Cú pháp / Code Examples

```bash
# Monitor latency-related stats
redis-cli INFO stats
redis-cli INFO memory
```

```bash
# Safer key iteration (avoid KEYS * in production)
redis-cli SCAN 0 MATCH session:* COUNT 1000
```

```conf
# Example maxmemory policy
maxmemory 8gb
maxmemory-policy allkeys-lru
```

## ⚠️ Gotchas & Common Mistakes

- dùng `KEYS *` trên production datasets lớn
- không đặt TTL cho cache keys
- dùng key/value rất lớn, tăng network + memory costs
- bỏ qua hot key detection và sharding strategy
- eviction policy không phù hợp với business semantics

## 🔗 Related Notes

- [[redis-overview]] — foundation về Redis architecture.
- [[redis-data-structures-patterns]] — chọn data structure đúng để giảm command complexity.
- [[redis-durability-ha]] — độ bền và failover khi production scale.

## 🧠 Quiz

**Q1: Vì sao `KEYS *` là anti-pattern trong production?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì nó có thể block và gây latency spikes khi keyspace lớn. `SCAN` là lựa chọn an toàn hơn cho iteration incremental.
</details>

**Q2: Eviction policy ảnh hưởng gì ngoài performance?**
<details>
<summary>👁️ Xem đáp án</summary>
Nó ảnh hưởng correctness ở tầng ứng dụng cache. Nếu policy không khớp semantics, bạn có thể mất các keys quan trọng và gây hành vi khó đoán.
</details>

---
**Tags:** #data-engineering #redis #performance #cache #operations #tool #advanced
