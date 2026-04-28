# Advanced Project: Cloud-Native Ad-Tech Platform

> [!CAUTION]
> Dự án này yêu cầu tài khoản Cloud (AWS/GCP). Hãy chú ý thiết lập Budget Alert để tránh mất tiền oan.

## Phase 1: Infrastructure as Code (Terraform)
Thay vì tạo tay, chúng ta quản lý hạ tầng bằng code. 

**File: `main.tf` (Ví dụ)**
```hcl
resource "aws_kinesis_stream" "ad_events" {
  name             = "ad-bidding-stream"
  shard_count      = 2
  retention_period = 24
}

resource "aws_s3_bucket" "datalake" {
  bucket = "my-adtech-datalake-unique-id"
}
```

## Phase 2: Stream Processing với ML Integration
Tại bước này, chúng ta tích hợp Flink với một mô hình AI để phát hiện Fraud.

**Cơ chế:**
1. Flink đọc sự kiện Click quảng cáo.
2. Flink gửi IP và User-Agent sang Lambda Function (chứa model Scikit-learn/XGBoost).
3. Nếu Fraud = True -> Mark flag và lưu vào Iceberg.

## Phase 3: Data Governance với AWS Glue
Sử dụng **Schema Registry** để đảm bảo dữ liệu luôn đúng định dạng.
- **Tại sao?** Trong thực tế, hàng trăm lập trình viên cùng đẩy data vào. Nếu không có "luật", Data Lake sẽ thành "Data Swamp" (vũng lầy dữ liệu).

## Phase 4: Query Performance (Athena + Iceberg)
Triển khai các kỹ thuật tối ưu hóa:
1. **Partitioning:** Chia dữ liệu theo `year/month/day/hour`.
2. **Compaction:** Chạy định kỳ để gom các file nhỏ thành file lớn (Optimize IOPS).
3. **Columnar Projection:** Chỉ query đúng những cột cần thiết.

---

## 5. Danh sách các "Key Skills" bạn sẽ đạt được
- [ ] Thành thạo **Terraform** (IaC).
- [ ] Hiểu về **Serverless Streaming** (Kinesis/PubSub).
- [ ] Biết cách tích hợp **ML vào Data Pipeline**.
- [ ] Làm chủ **Cloud Security & IAM**.
- [ ] Tư duy về **FinOps** (Quản lý chi phí Cloud).
