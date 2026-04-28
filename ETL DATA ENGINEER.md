![[Pasted image 20260413135807.png]]

[1] Nguồn dữ liệu là streaming 
- Sử dụng **Kafka Consumers, Spark Structured Streaming** để ingestion dữ liệu, 
- **Pydantic** để validate schema 
[2] Nguồn dữ liệu là JDBC 
- Sử dụng **Pandas** hoặc là **SQLALchemy** để load dữ liệu sẽ có các kịch bản sau 
	- Full Load: load full dữ liệu 
	- Incremental Load: chỉ load dữ liệu mới / thay đổi theo watermark hoặc timestamp
	- CDC (Change Data Capture): Bắt sự kiện INSERT / UPDATE / DELETE từ database 
- Pydantic để validate schema 
[3] Nguồn dữ liệu là File-based
- Pyarrow để đọc / ghi các định dạng file Parquet, JSON, CSV  
- Pydantic cho schema enforce 
[4] Nguồn dữ liệu là API 
- concurrent callss để tăng tốc độ thu nhập
- pagination để xử lý dữ liệu phân trnag 
- pydantic parse response

Về bản chất Validate schema và Schema enforce đều đảm bảo dữ liệu đúng cấu trúc và kiểu dữ liệu mong muốn tuyen nhiên chúng thường dùng trong các ngữ cảnh khác nhau 
- Validate schema thường dũng theo nghĩa kiểm tra đầu vào: dữ liệu đến từ bên ngoài (nếu dữ liệu sai thì reject hoặc raise error)
- Schema Enforce thường dùng theo nghĩa ép kiểu áp đặt cấu trúc: dữ liệu đã đi vào hệ thống cần đảm bảo đúng format trước khi ghi xuống 