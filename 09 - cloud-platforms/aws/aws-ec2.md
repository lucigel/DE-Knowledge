# AWS EC2

## ❓ Vấn đề Tool này giải quyết

Nhiều bài toán Data Engineering cần môi trường compute linh hoạt mà managed services chưa cover hết:

- tự host Airflow/Kafka/Trino
- chạy workers tùy biến theo workload nội bộ
- triển khai service phụ trợ có dependency đặc thù

Nếu dùng hạ tầng vật lý hoặc quy trình cấp máy thủ công, provisioning chậm và scale khó theo nhu cầu biến động.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

### 1. Compute-as-a-Service

EC2 cung cấp máy ảo theo model IaaS. Bạn kiểm soát gần như toàn bộ stack từ OS lên ứng dụng:

- chọn AMI
- chọn instance type
- gắn EBS/network/security groups
- cấu hình autoscaling và lifecycle

### 2. Instance families và workload fit

- `t*`: burstable, lab/dev/light workloads
- `c*`: compute-optimized (ETL CPU-heavy)
- `r*`: memory-optimized (in-memory processing, cache-heavy)
- `i*` / storage-focused: local NVMe IOPS cao cho use case đặc thù

### 3. Pricing models

- **On-Demand**: linh hoạt nhất, giá cao nhất
- **Savings Plans/Reserved**: rẻ hơn cho workload ổn định dài hạn
- **Spot**: rất rẻ, nhưng có interruption risk

### 4. EC2 trong data platform

EC2 mạnh khi bạn cần:

- runtime custom
- network topology phức tạp
- tuning sâu ở OS/JVM/service-level

Đổi lại, team phải tự gánh vận hành: patching, hardening, monitoring, backup, capacity planning.

## 💻 Cú pháp / Code Examples

```bash
# SSH vào EC2
ssh -i "my-key-pair.pem" ec2-user@ec2-198-51-100-1.compute-1.amazonaws.com
```

```bash
# Cài docker trên Amazon Linux
sudo yum install -y docker
sudo systemctl enable docker
sudo systemctl start docker
```

```bash
# Ví dụ nhanh tạo EC2 bằng AWS CLI (rút gọn)
aws ec2 run-instances \
  --image-id ami-xxxxxxxx \
  --instance-type m6i.large \
  --count 1 \
  --key-name my-key \
  --security-group-ids sg-xxxxxxxx \
  --subnet-id subnet-xxxxxxxx
```

## ⚠️ Gotchas & Common Mistakes

- quên terminate instances sau test load -> chi phí tăng mạnh
- mở security groups quá rộng (`0.0.0.0/0`) cho DB/Redis/Kafka ports
- không bake AMI hoặc IaC -> môi trường drift và khó tái lập
- đặt stateful workloads trên instance store mà không backup strategy
- dùng Spot cho thành phần control-plane quan trọng (scheduler/metadata DB)

## 🔗 Related Notes

- [[aws-emr]] — EMR dùng EC2 làm compute layer đã được managed phần lớn.
- [[aws-glue]] — hướng serverless ETL khi không muốn quản cluster.
- [[airflow-overview]] — self-managed Airflow thường triển khai trên EC2.
- [[performance-scalability]] — scale-up/scale-out decisions ở hạ tầng.

## 🧠 Quiz

**Q1: Khi nào EC2 hợp hơn managed service?**
<details>
<summary>👁️ Xem đáp án</summary>
Khi cần kiểm soát runtime sâu, dependency đặc thù, hoặc kiến trúc không khớp abstraction của managed service.
</details>

**Q2: Vì sao Spot không nên dùng cho mọi thành phần?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì Spot có thể bị reclaim bất kỳ lúc nào. Nó hợp cho workload chịu gián đoạn, không hợp cho control-plane/stateful critical components.
</details>

---
**Tags:** #data-engineering #aws #ec2 #cloud #tool #intermediate
