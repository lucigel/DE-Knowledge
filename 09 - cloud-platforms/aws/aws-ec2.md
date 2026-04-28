# AWS EC2 (Elastic Compute Cloud)

## ❓ Vấn đề Tool này giải quyết

Khi xây dựng Data Pipeline (Ví dụ: Cài đặt Airflow, Kafka hay dbt), bạn cần máy chủ (Server). 
- Nếu mua máy chủ vật lý (On-premise): Phải chờ vài tuần để giao hàng, tốn tiền điện, máy lạnh, và tự thuê kỹ sư mạng cấu hình. Nếu dự án thất bại, đống máy chủ đó biến thành sắt vụn vô dụng.
- Nếu lượng truy cập vào dịp Black Friday tăng gấp 10 lần, máy chủ vật lý sẽ sập vì không thể nâng cấp RAM ngay lập tức.

## 💡 Giải pháp & Tư duy

**AWS EC2 (Elastic Compute Cloud)** giải quyết bài toán trên bằng khái niệm **IaaS (Infrastructure as a Service)**. 
Tư duy của EC2 là: "Thuê máy tính ảo theo giờ".
Chỉ với vài click chuột, bạn có ngay một máy chủ (Instance) chạy Linux hoặc Windows trong vòng 1 phút, cắm mạng Internet sẵn sàng. Bạn có toàn quyền truy cập (Root access) để cài bất cứ phần mềm Data nào bạn thích. Khi không dùng nữa, bạn ấn nút "Terminate" và ngừng trả tiền. 

Chữ "Elastic" (Đàn hồi) có nghĩa là: Bạn có thể chọn máy chủ 1GB RAM hôm nay, và ngày mai nâng cấp nó lên 256GB RAM chỉ bằng một cú restart máy, không cần tháo ốc vít hay đi mua linh kiện.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

### 1. Phân loại máy chủ (Instance Types)
EC2 không có một loại máy duy nhất, nó chia thành các "Dòng máy" (Families) tối ưu cho từng mục đích của Data Engineer:
- **Dòng T (Ví dụ: `t3.micro`):** Rẻ nhất, dùng để chạy thử nghiệm hoặc chạy các tool nhẹ như Airflow Webserver.
- **Dòng R (Memory Optimized - Ví dụ: `r5.2xlarge`):** Rất nhiều RAM. Chuyên dùng để chạy In-memory database (Redis) hoặc Apache Spark (Cần rất nhiều RAM để Cache dữ liệu).
- **Dòng C (Compute Optimized - Ví dụ: `c5.xlarge`):** CPU cực mạnh. Chuyên dùng để chạy các Job nén/giải nén dữ liệu Parquet, biến đổi dữ liệu nặng (dbt transformations).

### 2. Các tùy chọn thanh toán (Purchasing Options)
Đây là kiến thức quan trọng nhất để cứu công ty khỏi hóa đơn tiền tỷ:
- **On-Demand (Xài bao nhiêu trả bấy nhiêu):** Đắt nhất. Phù hợp cho việc thử nghiệm ngắn hạn.
- **Reserved Instances (Trả trước 1-3 năm):** Giảm đến 72% giá. Dành cho các máy chủ luôn phải chạy 24/7 (Ví dụ: Kafka Cluster, Airflow Scheduler).
- **Spot Instances (Đấu giá máy bay ế):** Giảm đến 90% giá. AWS bán rẻ những máy chủ đang rảnh rỗi. NHƯNG AWS có quyền "giật" lại máy và tắt máy của bạn bất cứ lúc nào với vỏn vẹn 2 phút báo trước. Phù hợp cực kỳ để chạy các Spark Job (Vì Spark có khả năng Fault Tolerance, chết máy này nó tự chạy lại ở máy khác).

## 💻 Cú pháp / Code Examples

Khi bạn thuê EC2, bạn không tương tác bằng chuột mà thường dùng SSH (Terminal) hoặc Code (Terraform) để tự động hóa:

```bash
# Lệnh kết nối SSH vào máy chủ EC2 (sử dụng file chìa khóa bảo mật .pem)
ssh -i "my-key-pair.pem" ec2-user@ec2-198-51-100-1.compute-1.amazonaws.com

# Sau khi vào máy, bạn cài đặt phần mềm Data như 1 máy tính bình thường
sudo yum install docker
sudo systemctl start docker
```

## ⚠️ Gotchas & Common Mistakes

- **Quên tắt máy (Zombie Instances):** Sai lầm kinh điển của người mới học AWS. Bật con máy `r5.24xlarge` (768GB RAM) lên để test Spark, rồi đi ngủ quên tắt. Sáng hôm sau tỉnh dậy hóa đơn thẻ tín dụng bị trừ $1000. Hãy nhớ: "Stop" máy vẫn tốn tiền ổ cứng (EBS), phải "Terminate" máy mới hoàn toàn ngưng tính phí.
- **Bảo mật Security Group lỏng lẻo:** Mở cổng `0.0.0.0/0` (Cho phép cả thế giới truy cập) vào cổng 5432 (PostgreSQL) hoặc 6379 (Redis) trên EC2. Chỉ sau 5 phút, Hacker sẽ quét thấy máy của bạn, cài mã độc tống tiền (Ransomware) hoặc dùng máy của bạn để đào Bitcoin. Hãy chỉ mở cổng IP cho duy nhất máy tính của bạn (My IP) hoặc các máy chủ nội bộ.

## 🔗 Related Notes

- [[aws-emr]] — EMR thực chất là một dàn máy EC2 được AWS cài đặt sẵn Hadoop và Spark.
- [[aws-redshift]] — Nếu bạn tự cài Data Warehouse lên EC2, bạn phải tự bảo trì. Redshift là dịch vụ lo trọn gói việc đó.

## 🧠 Quiz

**Q1: Đội Data Engineering của bạn cần chạy một Job Apache Spark tính toán Báo cáo Doanh Thu hàng đêm, Job này chạy khoảng 2 tiếng là xong. Bạn nên chọn hình thức thuê EC2 nào (On-Demand, Reserved, hay Spot) để tiết kiệm chi phí nhất mà vẫn đảm bảo an toàn?**

<details>
<summary>👁️ Xem đáp án</summary>

Chắc chắn là **Spot Instances**. 
Vì Job Spark chỉ chạy 2 tiếng (Không cần chạy 24/7 nên không mua Reserved). Nếu dùng On-Demand thì quá đắt. Mặc dù Spot Instances có rủi ro bị AWS tắt đột ngột, nhưng Apache Spark được thiết kế với cơ chế Fault Tolerance cực tốt, nếu một Node (EC2) bị tắt, Spark sẽ tự động cấp lại Task đó cho Node khác chạy lại, đảm bảo Job vẫn hoàn thành mà lại tiết kiệm được đến 90% chi phí.

</details>

---

**Q2: Tại sao người ta nói EC2 là dịch vụ Unmanaged (Không được quản lý), và điều đó gây áp lực gì cho Data Engineer?**

<details>
<summary>👁️ Xem đáp án</summary>

Vì EC2 chỉ giao cho bạn "Cái xác máy tính" (IaaS). Bắt đầu từ hệ điều hành trở lên, BẠN phải tự chịu trách nhiệm. Nếu ổ cứng bị đầy (100% Disk), BẠN phải tự vào xóa. Nếu phần mềm PostgreSQL bị lỗi bộ nhớ, BẠN phải tự fix. Nếu máy tính bị lỗi hệ điều hành và sập, BẠN phải tự khởi động lại.
Trong khi đó, với các dịch vụ Managed (Như Amazon RDS, hay Athena), AWS sẽ bao thầu luôn việc cài đặt, update vá lỗi, và tự động nâng cấp ổ cứng khi đầy.

</details>

---
**Tags:** #data-engineering #cloud #aws #ec2 #compute #concept #beginner
