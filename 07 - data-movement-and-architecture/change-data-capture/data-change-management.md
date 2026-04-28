# Data Change Management & CDC Strategy

## ❓ Vấn đề Tool này giải quyết

Hàng ngày có hàng triệu đơn hàng mới được tạo (INSERT), cập nhật trạng thái (UPDATE), hoặc hủy bỏ (DELETE) trong cơ sở dữ liệu hệ thống (như PostgreSQL, MySQL). Làm sao để chuyển dòng chảy dữ liệu khổng lồ này về kho phân tích (Data Warehouse/Lakehouse) để bộ phận kinh doanh xem báo cáo?
- Nếu dùng **Batch Processing (ETL định kỳ mỗi đêm)**: Dữ liệu bị trễ 24h. Quét lại toàn bộ bảng (Full Load) mỗi đêm sẽ làm sập Database.
- Nếu dùng **Polling (Quét dựa trên cột `updated_at`)**: Quét liên tục thì tốn CPU. Và nếu có record bị xóa (DELETE), nó sẽ biến mất vĩnh viễn khỏi Database nguồn trước khi ta kịp quét, gây sai lệch dữ liệu.
- Nếu dùng **Trigger**: Cứ mỗi thao tác cập nhật lại kích hoạt 1 hàm Trigger để ghi log, làm tăng tải (Load) I/O lên Database gốc một cách khủng khiếp.

## 💡 Giải pháp & Tư duy

**CDC (Change Data Capture)** là giải pháp tối thượng để giải quyết bài toán đồng bộ dữ liệu. Tư duy của CDC là: "Thay vì quét toàn bộ bảng dữ liệu, ta chỉ chụp lại BẢN GHI NHỮNG SỰ THAY ĐỔI (Event/Delta)".

CDC đọc dữ liệu bằng cách tàng hình nhất có thể: Đọc trực tiếp vào **Transaction Log** (Ví dụ `binlog` của MySQL, `WAL` của PostgreSQL). Đây là cuốn sổ nhật ký mà Database hệ thống luôn phải ghi ra đĩa cứng trước khi thực thi bất kỳ thao tác nào (Cơ chế bảo vệ dữ liệu lúc cúp điện). CDC đứng bên ngoài, "đọc lén" cuốn sổ nhật ký này, do đó **không tốn một chút CPU/RAM nào của Database chính**.

## ⚙️ Cách hoạt động & Chiến lược lưu trữ

Sau khi thu thập được "Dòng chảy sự thay đổi" (Ví dụ: Dòng ID 1 đổi giá trị từ 100 thành 200, dòng ID 2 bị xóa), ta cần có **Chiến lược áp dụng sự thay đổi đó (SCD - Slowly Changing Dimensions)** vào Data Warehouse:

1. **SCD Type 1 (Ghi đè - Overwrite):** Quan tâm đến thực tại. Cập nhật thẳng giá trị mới 200 vào bảng kho. Không lưu lại dấu vết 100 trong quá khứ. (Tiết kiệm dung lượng, tốc độ nhanh, nhưng mất khả năng xem báo cáo lịch sử).
2. **SCD Type 2 (Lưu lịch sử - Versioning):** Tạo ra 1 dòng mới tinh trong kho cho giá trị 200. Đánh dấu dòng cũ (giá trị 100) là hết hiệu lực (ví dụ set cột `is_active = False` hoặc `valid_to = '2026-04-19'`). Giúp kiểm toán được quá khứ, nhưng tốn nhiều dung lượng.
3. **Event Stream (Lưu thô):** Ném tất cả mọi sự kiện vào Data Lake dưới dạng file Append-only. Rất phổ biến trong kiến trúc Data Lakehouse hiện đại. Sau đó dùng lệnh `MERGE INTO` (Upsert) để tổng hợp lại.

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"cdc change data capture architecture transaction log"`
- `"scd type 1 vs scd type 2 slowly changing dimensions"`
- Nguồn gợi ý: Blog của Databricks, Confluent.

## 🔗 Related Notes

- [[debezium-cdc-platform]] — Debezium là công cụ Open Source mạnh nhất thế giới hiện nay chuyên trị mảng đọc Transaction Log.
- [[merge-into-upsert]] — Lệnh `MERGE INTO` trong Delta Lake sinh ra là để đón dòng chảy sự kiện từ CDC và cập nhật vào bảng đích một cách mượt mà.

## 🧠 Quiz

**Q1: Sự khác biệt cốt lõi giữa việc quét dữ liệu dựa trên cột Timestamp (`updated_at`) và đọc Transaction Log (Log-based CDC) là gì? Tại sao người ta lại ưu tiên Log-based CDC hơn?**

<details>
<summary>👁️ Xem đáp án</summary>

Quét bằng Timestamp yêu cầu Database phải thực hiện truy vấn SQL (tốn CPU/RAM), có độ trễ cao, và KHÔNG THỂ BẮT ĐƯỢC thao tác DELETE (vì dòng dữ liệu đã bốc hơi khỏi DB). 
Log-based CDC đọc thẳng file log vật lý trên ổ đĩa do cơ chế của DB tạo ra, nên hoàn toàn không ảnh hưởng đến hiệu năng DB (Zero-impact), độ trễ dưới 1 giây (Real-time), và nó bắt được trọn vẹn cả thao tác DELETE lẫn các thao tác đổi cấu trúc bảng (DDL).

</details>

---

**Q2: Nếu bộ phận phân tích dữ liệu yêu cầu: "Tôi muốn biết trạng thái khách hàng này vào tháng trước là gì để so sánh với tháng này". Bạn phải áp dụng chiến lược CDC nào khi cập nhật dữ liệu vào Data Warehouse?**

<details>
<summary>👁️ Xem đáp án</summary>

Bắt buộc phải dùng chiến lược **SCD Type 2 (Lưu trữ lịch sử)**. Khi có sự kiện cập nhật trạng thái mới của khách hàng từ hệ thống CDC, ta không được ghi đè (SCD Type 1) mà phải tạo dòng mới và đánh dấu thời gian hiệu lực (valid_from, valid_to). Nếu dùng SCD Type 1, dữ liệu tháng trước sẽ vĩnh viễn bị xóa sổ và không thể thực hiện đối chiếu.

</details>

---
**Tags:** #data-engineering #movement #cdc #scd #concept #intermediate
