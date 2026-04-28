# Advanced Data Engineering: The Cloud Path

> [!CAUTION]
> Lên cloud đồng nghĩa bắt đầu tối ưu chi phí nghiêm túc: luôn bật billing alerts và theo dõi cost breakdown theo service/tag.

## 1) Năng lực cốt lõi của Cloud Data Engineer

### Infrastructure as Code
- Terraform hoặc AWS CDK để quản lý hạ tầng có thể tái lập
- Mục tiêu: môi trường được dựng bằng code, không click tay

### Serverless data processing
- Lambda / Cloud Functions cho event-driven workloads
- Hiểu cold start, timeout, concurrency limits

### Cloud-native DW/Lakehouse
- Snowflake / Databricks / BigQuery / Redshift
- Nắm rõ tách biệt compute và storage để tối ưu cost-performance

## 2) Project gợi ý: Global IoT Sensor Analytics

### Scenario
100k sensors gửi events liên tục, cần ingest, lưu trữ, query và visualize.

### AWS stack mẫu
1. IoT Core
2. Kinesis Data Firehose
3. S3 + Glue Catalog
4. Athena hoặc Trino/EMR query layer
5. QuickSight dashboard

## 3) Câu hỏi phỏng vấn cloud thường gặp

- Partitioning/sharding trên cloud để giảm scan cost
- IAM roles và security boundaries cho data access
- Cost management: giảm bill mà vẫn giữ SLA

> [!TIP]
> Có chứng chỉ cloud là điểm cộng, nhưng project thực chiến + giải thích trade-offs vẫn quan trọng hơn.

---
**Tags:** #data-engineering #cloud #career #architecture #intermediate
