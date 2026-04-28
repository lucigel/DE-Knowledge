Hai chế độ hoàn toán đối lập 
Delta lake cho phép kiểm soát chặt chẽ việc schema của bảng có thể thay đổi hay không. Mặc định Delta không cho phép thêm cột mới -- đây gọi là schema enforecement. Nếu muốn linh hoạt hơn, bật schema evolution. 
## Schema Enforcement - bảo vệ bảng khỏi dữ liệu sai 
Khi enforcement bật (mặc định). Delta Lake so sánh schema của data đang ghi vào với schema của bảng. Nếu không khớp -> báo lỗi, không ghi gì cả 
```python 
# Giả sử bảng silver.customers có schema:
# id BIGINT, name STRING, email STRING

# Source mới gửi thêm cột phone_number
new_data = spark.createDataFrame([
    (1, "Minh", "minh@co.com", "0901234567")
], ["id", "name", "email", "phone_number"])

# Ghi vào Delta table → LỖI NGAY
new_data.write.format("delta") \
    .mode("append") \
    .saveAsTable("silver.customers")

# AnalysisException: A schema mismatch detected when writing to the Delta table
# Table schema: id, name, email
# Data schema:  id, name, email, phone_number  ← cột thừa
```
Đây là tính năng bảo vệ -- tránh việc pipeline upstream tự nhiên thêm cột mà downstream không biết gây lỗi im lặng. 
## Schema Evolution - Tự động cập nhật schema 
khi muốn bảng tự động thêm cột mới từ source, bật ==***mergeSchema***==
```python 
# Ghi với mergeSchema=True → Delta tự thêm cột phone_number vào schema bảng
new_data.write.format("delta") \
    .mode("append") \
    .option("mergeSchema", "true") \     # ← bật evolution
    .saveAsTable("silver.customers")

# Kết quả: bảng giờ có schema mới
# id BIGINT, name STRING, email STRING, phone_number STRING
# Các record cũ không có phone_number → tự động điền NULL
```
Trong SQL dùng ==SET TBLPROPERTIES==
Chú ý: không phải mọi thay đổi đều được chấp nhận dù có bật evolution 
```python 
# ✓ ĐƯỢC PHÉP với mergeSchema=true
# - Thêm cột mới
# - Thay đổi nullable: NOT NULL → nullable
# - overWriteSchema = True nguye hiểm, xóa toàn bộ data cũ 

# ✗ KHÔNG ĐƯỢC PHÉP dù bật evolution — phải dùng OVERWRITE
# - Đổi kiểu dữ liệu: STRING → INT
# - Xóa cột
# - Đổi tên cột (trừ khi bật column mapping)

# Muốn đổi kiểu dữ liệu → phải overwrite toàn bộ
new_data.write.format("delta") \
    .mode("overwrite") \
    .option("overwriteSchema", "true") \ # ← ghi đè cả schema
    .saveAsTable("silver.customers")
# NGUY HIỂM: xóa hết data cũ và thay schema mới hoàn toàn
```

