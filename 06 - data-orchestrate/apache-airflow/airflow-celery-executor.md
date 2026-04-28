# Airflow Celery Executor

## ❓ Vấn đề Tool này giải quyết

Mặc định khi bạn cài đặt Airflow bản nhẹ nhất, nó sử dụng **Sequential Executor** (chỉ chạy được đúng 1 Task tại 1 thời điểm vì nó xài SQLite không hỗ trợ ghi đồng thời). Khi đổi lên **Local Executor** (cùng với PostgreSQL), bạn có thể chạy được nhiều Task song song, nhưng vẫn bị giới hạn bởi RAM và CPU của máy chủ duy nhất đó.

Nếu một công ty Data có 500 DAGs chạy mỗi ngày, mỗi DAG gọi các job Spark, xử lý hàng triệu file, một máy chủ Local sẽ nổ tung. Làm sao để phân tán các Task này ra nhiều máy tính khác nhau (Workers) để chạy song song, mà bộ não điều khiển (Scheduler) vẫn kiểm soát được tiến độ?

## ⚙️ Cách hoạt động

**Celery Executor** là kiến trúc triển khai tiêu chuẩn trong môi trường Production để giúp Airflow vươn tới ngưỡng phân tán (Distributed System). Nó chia hệ thống Airflow ra làm 3 cụm vật lý:

1. **Bộ điều khiển (Scheduler & Webserver):** Tạo ra Task và theo dõi trạng thái. Nhưng KHÔNG chạy Task.
2. **Hệ thống hàng đợi - Message Broker (Redis / RabbitMQ):** Đứng ở giữa. Khi Scheduler thấy có Task cần chạy, nó sẽ "đóng gói" Task đó thành một tin nhắn (Message) và ném vào Hàng đợi (Queue) của Redis/RabbitMQ.
3. **Các cỗ máy cày (Celery Workers):** Là các máy tính độc lập. Chúng liên tục "nhìn" vào Hàng đợi. Hễ thấy có tin nhắn Task rớt xuống, Worker nào rảnh sẽ bốc tin nhắn đó ra và thực thi đoạn code Python tương ứng. Chạy xong nó gửi tín hiệu báo cáo về lại cho DB trung tâm.

## 💻 Cú pháp / Code Examples

### Chuyển đổi cấu hình sang Celery

Để bật Celery Executor, bạn phải sửa file cấu hình `airflow.cfg` (hoặc thông qua Environment Variables nếu dùng Docker Compose):

```ini
# Trong file airflow.cfg

[core]
# Thay đổi Executor từ Local sang Celery
executor = CeleryExecutor

[celery]
# Khai báo địa chỉ của Message Broker (Nơi Scheduler sẽ đẩy Task vào)
broker_url = redis://redis:6379/0

# Nơi chứa kết quả trả về của Worker (Thường tái sử dụng luôn DB Metadata Postgres)
result_backend = db+postgresql://airflow:airflow@postgres:5432/airflow
```

### Cách Worker lấy Task

Bản thân các file DAG do bạn code không có thay đổi gì cả. Airflow trừu tượng hóa toàn bộ quá trình này. Bạn chỉ cần bật các máy Worker lên bằng dòng lệnh:

```bash
# Trên các máy Worker (yêu cầu đã cài airflow và các thư viện cần thiết)
# Lệnh này sẽ đánh thức máy tính, kết nối vào Broker và bắt đầu hóng Task
airflow celery worker
```

## ⚠️ Gotchas & Common Mistakes

- **Thất đồng bộ code DAG:** Scheduler ở máy A, Worker 1 ở máy B, Worker 2 ở máy C. Nếu bạn chỉ cập nhật file code Python DAG ở máy A, khi Worker B bốc được Task đó, nó sẽ bị lỗi vì máy B không có đoạn code mới. **Bắt buộc:** Tất cả các máy (Scheduler và Worker) phải dùng chung một thư mục chia sẻ (NFS, EFS) hoặc phải được đồng bộ mã nguồn liên tục (Git Sync / Docker Image).
- **Concurrency Bottlenecks:** Hệ thống có thể bị thắt cổ chai ở 3 nơi: 
  - `worker_concurrency` (Số task 1 Worker có thể chạy cùng lúc).
  - `parallelism` (Tổng số task hệ thống có thể chạy toàn cục).
  - Kết nối Database (Khi 100 worker cùng lúc báo cáo kết quả về 1 DB Postgres, Postgres có thể cạn kiệt Connection Pool). Cần cài đặt `PgBouncer` đứng trước DB để chịu tải kết nối.
- **Tại sao không dùng Kubernetes Executor?** K8s Executor mạnh hơn Celery ở chỗ nó "đẻ" ra một Pod (Container) mới tinh cho mỗi Task, chạy xong là giết Pod đó đi (Isolation cực tốt). Nhưng nhược điểm là tốc độ khởi động Pod mất vài giây. Celery Worker là những máy tính *luôn bật*, lấy Task từ Queue chạy ngay lập tức, độ trễ cực thấp. Rất nhiều công ty lớn hiện nay dùng **CeleryKubernetesExecutor** (Kết hợp cả hai).

## 🔗 Related Notes

- [[airflow-overview]] — Hiểu về thành phần Scheduler và Metadata DB để ráp nối vào kiến trúc Celery.
- [[redis-overview]] — Redis đóng vai trò là xương sống (Message Broker) In-memory cực nhanh để truyền tin nhắn giữa Scheduler và Worker.

## 🧠 Quiz

**Q1: Nếu Message Broker (Redis) bị chết giữa chừng, điều gì sẽ xảy ra với các Task đang chạy trên Celery Worker?**

<details>
<summary>👁️ Xem đáp án</summary>

Các Task đang chạy dở trên Worker VẪN SẼ CHẠY BÌNH THƯỜNG cho đến khi hoàn thành, vì Worker là cỗ máy độc lập đã nhận đủ thông tin để chạy. Tuy nhiên, khi Task chạy xong, Worker không thể gửi thông báo trạng thái "Success" về lại cho hệ thống (do hàng đợi bị sập), và Scheduler cũng không thể đẩy thêm Task mới vào hàng đợi. Pipeline sẽ bị kẹt cứng ở trạng thái đang chạy cho đến khi Redis được phục hồi.

</details>

---

**Q2: Tại sao chúng ta cần một hệ thống Message Broker trung gian mà Scheduler không gọi trực tiếp các Worker để giao việc?**

<details>
<summary>👁️ Xem đáp án</summary>

Để đảm bảo tính **Mở rộng (Scalability)** và **Giảm xóc (Decoupling)**. 
- Nếu không có Broker, Scheduler phải nhớ địa chỉ IP của tất cả Worker, liên tục ping xem thằng nào rảnh. Khi có thêm 1 Worker mới, lại phải sửa cấu hình.
- Với Broker, Scheduler chỉ làm một việc là ném Task vào thùng rác chung (Queue) thật nhanh. Worker mới bật lên cứ việc chọc tay vào Queue lấy việc. Hai bên không cần biết mặt nhau, hệ thống dễ dàng tăng/giảm số lượng Worker (Scale in/out) tùy theo lượng công việc mà không làm sập bộ điều khiển.

</details>

---
**Tags:** #data-engineering #orchestration #airflow #celery #architecture #advanced
