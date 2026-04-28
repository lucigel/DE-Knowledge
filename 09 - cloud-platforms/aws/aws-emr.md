# AWS EMR

## ❓ Vấn đề Tool này giải quyết

Khi cần Spark/Hadoop/Flink ở quy mô lớn, tự dựng cluster từ đầu rất tốn công:

- provisioning nhiều nodes
- cài đặt/tuning ecosystem
- quản lý lifecycle + fault handling

Team cần một managed layer cho distributed data processing nhưng vẫn đủ quyền kiểm soát.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

### 1. Managed big-data cluster

EMR dựng cluster dựa trên EC2, cài sẵn stack phổ biến (Spark, Hadoop, Hive, Trino/Presto, Flink) và quản lý phần lớn bootstrap/lifecycle.

### 2. Node roles

- **Primary (Master)**: control-plane
- **Core nodes**: compute + lưu HDFS (nếu dùng)
- **Task nodes**: compute-only, thường phù hợp Spot

### 3. Storage strategy: decoupled compute/storage

Best practice hiện đại:

- data chính trên S3
- EMR cluster làm compute layer

Lợi ích: tắt cluster vẫn giữ data, tối ưu cost tốt hơn persistent HDFS-heavy designs.

### 4. EMR vs Glue

- EMR: nhiều quyền tuning/ops hơn, hợp workload nặng/phức tạp
- Glue: serverless, vận hành nhẹ hơn, ít kiểm soát hơn

## 💻 Cú pháp / Code Examples

```bash
aws emr create-cluster \
  --name "Spark-Daily-Job" \
  --release-label emr-6.15.0 \
  --applications Name=Spark Name=Hadoop \
  --instance-groups \
    InstanceGroupType=MASTER,InstanceCount=1,InstanceType=m6i.xlarge \
    InstanceGroupType=CORE,InstanceCount=3,InstanceType=r6i.xlarge \
  --use-default-roles
```

```bash
# Submit Spark step (ý tưởng)
aws emr add-steps --cluster-id j-XXXXXXXX \
  --steps Type=Spark,Name="daily-etl",ActionOnFailure=CONTINUE,Args=[--deploy-mode,cluster,--class,com.acme.Job,s3://.../job.jar]
```

```text
Airflow pattern thường dùng:
create cluster -> submit steps -> monitor -> terminate cluster
```

## ⚠️ Gotchas & Common Mistakes

- giữ cluster chạy 24/7 dù chỉ chạy jobs vài giờ mỗi ngày
- để critical data trên HDFS local rồi terminate cluster
- không phân tách workload profiles (small/medium/large jobs) -> resource contention
- bỏ qua autoscaling policies và executor-level tuning
- không theo dõi shuffle spill / skew metrics -> job chậm và tốn chi phí

## 🔗 Related Notes

- [[aws-ec2]] — lớp hạ tầng mà EMR quản lý phía dưới.
- [[aws-glue]] — so sánh managed cluster vs serverless ETL.
- [[flink-overview]] — stream workloads có thể chạy trên EMR trong một số setups.
- [[orchestration-moc]] — orchestration lifecycle cho compute clusters.

## 🧠 Quiz

**Q1: Vì sao decoupled storage/compute là best practice với EMR?**
<details>
<summary>👁️ Xem đáp án</summary>
Vì data nằm bền vững trên S3, cluster có thể bật/tắt theo nhu cầu compute, giảm chi phí và tăng linh hoạt vận hành.
</details>

**Q2: Khi nào EMR hợp hơn Glue?**
<details>
<summary>👁️ Xem đáp án</summary>
Khi workload cần tuning sâu, custom runtime, hoặc cluster-level control mà serverless abstraction của Glue không đáp ứng tốt.
</details>

---
**Tags:** #data-engineering #aws #emr #spark #cloud #tool #intermediate
