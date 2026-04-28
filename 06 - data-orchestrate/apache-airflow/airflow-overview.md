# Apache Airflow Overview

## ❓ Vấn đề Tool này giải quyết

Trong một hệ thống Data Engineering, bạn có hàng tá các công việc (Jobs) cần chạy mỗi ngày: Crawl dữ liệu từ API lúc 1h sáng, chạy dbt model lúc 2h sáng, và gửi báo cáo Email lúc 3h sáng. Nếu chỉ dùng `cron` (trình lập lịch mặc định của Linux), bạn sẽ gặp các vấn đề:
- Nếu Job 1 bị lỗi, Job 2 vẫn cứ chạy (dù nó cần dữ liệu từ Job 1).
- Không có giao diện để xem Job nào đang chạy, Job nào bị chết, chết ở dòng code nào.
- Việc thử lại (retry) khi mạng chập chờn phải tự code bằng tay cực kỳ vất vả.

## 💡 Giải pháp & Tư duy

**Apache Airflow** là một nền tảng mã nguồn mở sinh ra để Lập lịch (Scheduling), Điều phối (Orchestration) và Giám sát các luồng công việc.
Tư duy cốt lõi của Airflow là **"Configuration as Code"**: Toàn bộ luồng công việc (Workflow) được định nghĩa bằng mã Python dưới dạng các biểu đồ có hướng không tuần hoàn (**DAG** - Directed Acyclic Graph). Điều này giúp các Data Engineer có thể version control, test và quản lý pipeline như những phần mềm thực thụ.

## 🔧 Công cụ / Khái niệm ra đời

**Kiến trúc cốt lõi của Airflow gồm 5 thành phần:**
1. **Scheduler (Bộ lập lịch):** Trái tim của Airflow. Liên tục quét thư mục chứa code DAG, kiểm tra thời gian và quyết định xem Task nào đã đến lúc cần chạy, sau đó đẩy Task đó cho Executor.
2. **Executor (Bộ thực thi):** Cấu hình quyết định "Cách thức" và "Nơi" Task được chạy. Có thể là LocalExecutor (chạy trên cùng một máy) hoặc CeleryExecutor/KubernetesExecutor (phân tán ra nhiều máy Worker).
3. **Webserver (Giao diện):** Cung cấp Dashboard cực kỳ trực quan để theo dõi DAG, xem Log, tắt/bật hoặc chạy lại (trigger) DAG bằng tay.
4. **Metadata Database:** Nơi lưu trữ trạng thái của mọi thứ (Task đang chạy hay lỗi, cấu hình hệ thống, lịch sử chạy). Thường dùng PostgreSQL hoặc MySQL.
5. **DAG Files:** Thư mục chứa các file mã nguồn Python do Data Engineer viết.

**Khái niệm bên trong DAG:**
- **Operator:** Khuôn mẫu định nghĩa 1 công việc. (VD: `BashOperator` để chạy lệnh Terminal, `PythonOperator` để chạy hàm Python, `PostgresOperator` để chạy SQL). Khi Operator được nạp vào DAG, nó trở thành một **Task**.
- **Sensor:** Một dạng Operator đặc biệt chỉ dùng để "Chờ đợi". (VD: Chờ đến khi có 1 file Parquet rớt vào bucket S3 thì mới chạy Task tiếp theo).
- **Hook:** Giao diện kết nối tới hệ thống bên ngoài (AWS, Snowflake, Postgres) giúp che giấu đi sự phức tạp của việc lấy thông tin xác thực (Credentials).
- **XComs (Cross-Communications):** Cơ chế chia sẻ một lượng nhỏ dữ liệu (Metadata/String) giữa các Task với nhau. (Lưu ý: Không dùng XCom để truyền cả 1 DataFrame nặng hàng GB).

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"apache airflow architecture diagram scheduler webserver worker"`
- `"airflow dag directed acyclic graph"`
- Nguồn gợi ý: Apache Airflow documentation, Astronomer.io.

## 🔗 Related Notes

- [[airflow-dag-architecture]] — Cách viết code định nghĩa một DAG thực tế bằng Python.
- [[airflow-celery-executor]] — Cách Airflow mở rộng (Scale out) để chạy hàng ngàn Task cùng lúc trên nhiều máy tính bằng Celery.

## 🧠 Quiz

**Q1: Tại sao XComs không được dùng để truyền một Dataframe dữ liệu lớn (VD: 10GB) từ Task A sang Task B? Vậy giải pháp thực tế là gì?**

<details>
<summary>👁️ Xem đáp án</summary>

Vì XComs lưu trữ dữ liệu trực tiếp vào **Metadata Database** (PostgreSQL/MySQL) của Airflow. Việc đẩy 10GB dữ liệu vào Database điều khiển sẽ ngay lập tức làm sập toàn bộ hệ thống Airflow. 
Giải pháp thực tế: Task A xử lý dữ liệu xong sẽ ghi cục Dataframe đó thành file Parquet lên Amazon S3/HDFS. Sau đó, Task A dùng XComs chỉ để truyền **đường dẫn (URL)** của file đó cho Task B. Task B đọc URL từ XComs và tự kéo dữ liệu từ S3 về để xử lý tiếp.

</details>

---

**Q2: Sensor trong Airflow khác gì so với Operator thông thường?**

<details>
<summary>👁️ Xem đáp án</summary>

Operator thông thường thực thi một hành động cụ thể và kết thúc (VD: Chạy file SQL, tải dữ liệu). Sensor là một Operator đặc biệt chuyên dùng để ĐỢI (Polling). Nó sẽ liên tục kiểm tra một điều kiện (VD: File có tồn tại không? API có trả về mã 200 không?) sau mỗi `poke_interval` giây. Nếu điều kiện đúng, nó mới đánh dấu là Success và cho phép các Task phía sau chạy.

</details>

---
**Tags:** #data-engineering #orchestration #airflow #concept #beginner
