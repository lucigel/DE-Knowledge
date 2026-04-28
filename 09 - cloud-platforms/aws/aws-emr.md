# AWS EMR (Elastic MapReduce)

## ❓ Vấn đề Tool này giải quyết

Nếu bạn muốn chạy Big Data (Apache Hadoop, Apache Spark, Presto), bạn phải tự thực hiện chuỗi công việc ác mộng sau:
1. Thuê 50 máy chủ EC2 trắng tinh.
2. Đăng nhập vào từng máy, cài đặt Java, cài đặt Hadoop, cấu hình mạng để 50 máy này nói chuyện được với nhau thành một Cụm (Cluster).
3. Đau đầu cấu hình bảo mật, phân chia RAM/CPU cho từng máy.
Việc "Set up" này tốn của đội Data Engineer mất 3 tuần, trong khi cái sếp cần là kết quả của đoạn code Spark ngay hôm nay!

## 💡 Giải pháp & Tư duy

**AWS EMR (Elastic MapReduce)** sinh ra để giải quyết nỗi đau đó. EMR là một dịch vụ **PaaS (Platform as a Service)**.
Tư duy cốt lõi: Bạn không cần cấu hình bằng tay nữa. Bạn chỉ cần nói với EMR: "Tôi cần 1 cụm Spark gồm 1 máy Chủ (Master) và 10 máy Cày (Worker), RAM 32GB". 
Chỉ sau 5-10 phút, EMR sẽ tự động gọi 11 máy EC2 lên, tự động cài Java, Hadoop, Spark, tự động cấu hình mạng kết nối chúng lại thành 1 Cluster sẵn sàng chạy code. Bạn chỉ việc vứt file code Python (PySpark) vào và tận hưởng.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

### 1. Kiến trúc của một EMR Cluster
EMR chia các máy (Node) thành 3 loại vai trò rạch ròi:
- **Master Node:** Bộ não. Nơi chứa trình quản lý YARN Resource Manager. Nó KHÔNG chạy code, nó chỉ lên lịch và phân chia công việc cho các máy khác.
- **Core Node:** Vừa chạy Task (chạy code), vừa lưu trữ dữ liệu trên ổ cứng nội bộ của nó (HDFS). 
- **Task Node:** Chỉ chạy Task, không lưu dữ liệu. Phù hợp nhất để cấu hình dùng **Spot Instances** (Vì nếu máy có bị AWS giật lại tắt đột ngột thì cũng không bị mất dữ liệu, tính toán lại là xong).

### 2. Tách biệt Compute và Storage (Quyền năng của Cloud)
Trong tư duy Big Data đời cũ (Hadoop On-premise), dữ liệu phải được lưu TRONG các Core Node (HDFS). Nếu ổ cứng đầy, bạn phải mua thêm máy chủ vật lý mới (Kéo theo dư thừa CPU/RAM).
Với AWS EMR, Best Practice hiện đại là: **Không lưu dữ liệu trong EMR (HDFS), mà lưu toàn bộ dữ liệu ở Amazon S3**. EMR chỉ đóng vai trò **Cỗ máy tính toán (Compute Engine)**.
Lợi ích: Bạn có thể bật EMR lên, chạy code Spark kéo dữ liệu từ S3 vào tính toán. Tính xong lưu kết quả ngược về S3, rồi TẮT EMR đi để không tốn tiền. Dữ liệu trên S3 vẫn sống vĩnh viễn.

## 💻 Cú pháp / Code Examples

Bạn không dùng chuột trên giao diện AWS để chạy lệnh (Rất thủ công). Bạn thường dùng Boto3 (Python SDK) hoặc AWS CLI để tạo cụm EMR tự động.

```bash
# Khởi tạo một cụm EMR với 1 Master và 2 Core Nodes, cài sẵn Spark và Hadoop
aws emr create-cluster \
    --name "Spark-Daily-Job" \
    --release-label emr-6.5.0 \
    --applications Name=Spark Name=Hadoop \
    --instance-groups \
      InstanceGroupType=MASTER,InstanceCount=1,InstanceType=m5.xlarge \
      InstanceGroupType=CORE,InstanceCount=2,InstanceType=m5.xlarge \
    --use-default-roles
```

*Trong thực tế, bạn sẽ dùng Airflow (với `EmrCreateJobFlowOperator`) để tạo EMR, ném file code PySpark vào, và `EmrTerminateJobFlowOperator` để tắt EMR đi sau khi tính xong.*

## ⚠️ Gotchas & Common Mistakes

- **Nuôi EMR Cluster chạy 24/7 không làm gì cả:** Rất nhiều công ty tạo 1 cụm EMR khổng lồ và để nó chạy 24/7 như một máy chủ vật lý đời cũ (Transient vs Persistent Cluster). Nếu đội Data chỉ có lịch chạy Job vào 8h tối, thì từ 0h sáng đến 7h tối cụm EMR đó nằm ngáp ruồi nhưng vẫn cắn hàng ngàn đô la của công ty. Hãy dùng tư duy **Transient Cluster** (Cụm dùng một lần): Airflow kích hoạt EMR lúc 8h tối, chạy xong là TẮT (Terminate).
- **Lưu dữ liệu cục bộ vào HDFS:** Nếu bạn lưu dữ liệu quan trọng vào ổ cứng (HDFS) của cụm EMR Transient, khi bạn Terminate cụm EMR, toàn bộ ổ cứng sẽ bốc hơi và bạn mất sạch dữ liệu. Luôn dùng `s3a://...` thay vì `hdfs://...` để đọc/ghi dữ liệu.

## 🔗 Related Notes

- [[aws-ec2]] — Bản chất phần cứng bên dưới EMR chính là các máy EC2 được AWS "buộc" lại với nhau bằng code tự động.
- [[flink-overview]] — EMR không chỉ cài Spark, nó cài được cả Flink để xử lý Streaming Data.
- [[aws-glue]] — Một dịch vụ chạy Spark khác của AWS. Khác biệt là EMR vẫn bắt bạn quản lý Cụm máy, còn Glue ẩn luôn máy tính đi (Serverless).

## 🧠 Quiz

**Q1: Đội DE đang cần chạy một Job Spark khổng lồ tốn rất nhiều CPU. Bạn đề xuất tạo 1 cụm EMR với 1 Master, 2 Core Nodes, và 20 Task Nodes. Để tiết kiệm chi phí, bạn dùng Spot Instances cho toàn bộ 20 máy Task Nodes. Quyết định này có hợp lý không?**

<details>
<summary>👁️ Xem đáp án</summary>

Cực kỳ hợp lý! 
Đây là Best Practice (Thực hành tốt nhất) của AWS EMR. 
1. **Master và Core Node:** Phải dùng máy On-Demand (Bật liên tục) vì Master giữ não bộ (YARN) và Core giữ dữ liệu (HDFS). Nếu chúng bị tắt đột ngột, toàn bộ cụm sẽ sập.
2. **Task Node:** Nó KHÔNG lưu dữ liệu. Nó chỉ nhận lệnh tính toán RAM/CPU. Nếu AWS thu hồi máy Spot (tắt máy), Spark trên Master Node sẽ tự động nhận ra và giao lại việc (Task) cho máy Task Node khác. Bạn tận dụng được sức mạnh 20 máy với giá siêu rẻ mà không sợ sập Cụm.

</details>

---

**Q2: Tại sao kiến trúc Tách biệt Lưu trữ và Tính toán (Decoupled Storage and Compute) lại biến EMR thành một cỗ máy kiếm tiền rẻ nhất trên Cloud?**

<details>
<summary>👁️ Xem đáp án</summary>

Vì trên Cloud, giá thuê máy chủ CPU/RAM đắt hơn hàng chục lần so với giá thuê lưu trữ S3.
Nếu Tách biệt: Bạn dùng S3 làm Lưu trữ (Rẻ bèo). Cỗ máy tính toán đắt đỏ (EMR) CHỈ ĐƯỢC BẬT LÊN KHI CẦN. Khi không chạy code, tắt EMR đi (Bill tiền về $0), nhưng dữ liệu S3 vẫn an toàn.
Nếu Không tách biệt (Kiểu truyền thống): Bạn bắt buộc phải bật máy chủ EMR chạy 24/7 chỉ vì không muốn mất dữ liệu nằm trong ổ cứng (HDFS) của nó, dẫn đến lãng phí 90% công suất CPU.

</details>

---
**Tags:** #data-engineering #cloud #aws #emr #spark #hadoop #tool #advanced
