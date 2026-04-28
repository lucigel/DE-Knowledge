# Chiến lược tiếp cận để có job Data Engineer

> [!TIP]
> Đừng nói "Em biết dùng Kafka". Hãy nói "Em hiểu cách thiết kế pipeline chịu lỗi với Kafka và xử lý idempotency/retries trong production".

## 1) Thu hẹp khoảng cách Tutorial vs Production

| Chủ đề | Ở tutorial | Ở production cần thêm |
| :--- | :--- | :--- |
| SQL | Viết JOIN/Aggregation cơ bản | Tối ưu scan cost, partition pruning, tránh skew |
| Kafka | Producer gửi, consumer nhận | Reliability (`acks=all`, retries, lag monitoring, idempotent producer) |
| Storage | Lưu file vào S3/HDFS | Format + compression + small files management |
| Airflow | DAG chạy hằng ngày | Backfill, retry strategy, rerun không duplicate |

## 2) Xây portfolio có sức nặng

README project nên có tối thiểu:

1. **Problem**: bài toán thật là gì (volume, latency, SLA)
2. **Architecture**: sơ đồ và luồng dữ liệu end-to-end
3. **Trade-offs**: vì sao chọn tool A thay vì B
4. **Incidents & Fixes**: bug thật đã gặp và cách xử lý

## 3) Lộ trình apply

### Giai đoạn 1: Chuẩn bị (2-4 tuần)
- Hoàn thiện một capstone chạy được end-to-end
- Viết 1-2 bài chia sẻ kỹ thuật (LinkedIn/Medium)

### Giai đoạn 2: Tiếp cận (networking)
- Không chỉ nộp CV thụ động
- Chủ động nhờ review kiến trúc từ DE senior/lead

### Giai đoạn 3: Phỏng vấn
- Tập trung data modeling + system design
- Luôn trả lời theo cơ chế (under the hood), không chỉ nêu tên tool

## 4) Checklist sẵn sàng

- [ ] Có 1 project end-to-end trên GitHub với README rõ ràng
- [ ] SQL nền tảng vững (join, window, aggregation, optimization basics)
- [ ] Hiểu file/table formats và trade-offs
- [ ] Biết dựng môi trường lab bằng Docker

---
**Tags:** #data-engineering #career #interview #strategy #intermediate
