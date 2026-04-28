
| Term             | Meaning                                                      | Detail Meaning                                                                                                                  |
| ---------------- | ------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------- |
| Validate schema  | đảm bảo dữ liệu đúng cấu trúc và kiểu dữ liệu mong muốn      | Validate schema thường dũng theo nghĩa kiểm tra đầu vào: dữ liệu đến từ bên ngoài (nếu dữ liệu sai thì reject hoặc raise error) |
| Schema Enforce   | đảm bảo dữ liệu đúng cấu trúc và kiểu dữ liệu mong muốn      | Dùng theo nghĩa ép kiểu áp đặt cấu trúc: dữ liệu đã đi vào hệ thống cần đảm bảo đúng format trước khi ghi xuống                 |
| Schema Evolution | Sự linh hoạt của shema                                       | dễ dàng thêm, sửa, xóa các trường dữ liệu theon thười gian mà không làm lỗi hệ thống cũ                                         |
| Deserialize      | Chuyển dữ liệu thô thành object Python                       | PythonRaw data (JSON string, bytes, dict) → Python object để xử lý trong pipeline                                               |
| Serialize        | Chuyển Python object thành dữ liệu thô để lưu hoặc truyền đi | Python object → JSON, bytes, Parquet row... để ghi xuống storage hoặc gửi qua network                                           |
| Bloom filter     | Bộ lọc xác suất kiểm tra sự tồn tại                          | Trả lời "chắc chắn không có" hoặc "có thể có" — dùng để skip block/stripe không liên quan mà không cần đọc data thật            |
| Data Skew        |                                                              |                                                                                                                                 |
|                  |                                                              |                                                                                                                                 |
|                  |                                                              |                                                                                                                                 |
|                  |                                                              |                                                                                                                                 |
