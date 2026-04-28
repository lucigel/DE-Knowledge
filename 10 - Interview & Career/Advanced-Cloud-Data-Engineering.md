# Advanced Data Engineering: The Cloud Path

> [!CAUTION]
> Lên Cloud nghĩa là bạn bắt đầu tiêu tiền thật. Hãy luôn kiểm tra "Free Tier" và thiết lập "Billing Alert".

## 1. Kỹ năng cần có của một Cloud DE (Senior Level)

### Infrastructure as Code (IaC)
- Thay vì cài đặt bằng tay, bạn dùng **Terraform** hoặc **AWS CDK**.
- Mục tiêu: "Tái cấu trúc toàn bộ hệ thống chỉ bằng 1 dòng lệnh `terraform apply`".

### Serverless Processing
- Học cách dùng **AWS Lambda** hoặc **Google Cloud Functions** để xử lý dữ liệu dạng event-driven.
- Hiểu về **Cold Start** và **Execution Limits**.

### Data Warehouse & Lakehouse Cloud-Native
- **Snowflake** hoặc **Databricks**: Đây là hai gã khổng lồ trên Cloud. 
- Hiểu cách họ tách biệt giữa **Storage** và **Compute** để tối ưu chi phí.

---

## 2. Dự án đề xuất: "Global IoT Sensor Analytics"

### Scenario:
Bạn có 100,000 cảm biến nhiệt độ trên toàn cầu gửi dữ liệu về mỗi giây.

### Cloud Stack (AWS):
1. **IoT Core:** Nhận dữ liệu từ thiết bị.
2. **Kinesis Data Firehose:** Đẩy dữ liệu trực tiếp từ stream vào S3.
3. **AWS Glue:** Tự động phát hiện Schema (Crawler) và catalog dữ liệu vào Iceberg.
4. **Athena:** Cho phép phòng ban phân tích truy vấn trực tiếp bằng SQL trên S3.
5. **QuickSight:** Vẽ Dashboard báo cáo.

---

## 3. Lời khuyên để có Job Cloud DE
Nhà tuyển dụng sẽ hỏi bạn về:
- **Partitioning & Sharding:** Làm sao để query không bị chậm trên Cloud?
- **IAM Roles:** Làm sao để bảo mật dữ liệu trên S3?
- **Cost Management:** Em đã làm gì để giảm hóa đơn AWS từ $1000 xuống $200?

> [!TIP]
> Hãy thi một chứng chỉ Cloud (như **AWS Certified Data Engineer - Associate**) để "đóng dấu" năng lực của mình trên thị trường quốc tế.
