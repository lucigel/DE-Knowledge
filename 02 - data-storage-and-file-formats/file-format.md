---
tags:
  - storage
  - file-format
updated: 2026-04-19
related:
  - "[[Table Format]]"
  - "[[Page in DBMS]]"
  - "[[Indexes and Indexing Strategy]]"
---

 > ***Khi mở một file bất kỳ, nó chỉ là một chuỗi các bytes. Một chuỗi bytes không tuân theo một quy tắc nào — các định dạng file chính là các quy tắc để đọc chuỗi bytes đó theo một quy luật có ý nghĩa.*** 
## 1. Avro
Avro là định dạng lưu trữ dữ liệu theo hàng (row-based), được thiết kế bởi Hadoop. Điểm đặc biệt là schema (cấu trúc dữ liệu) được lưu kèm luôn trong file, dưới dạng JSON.
**Ưu điểm:** 
- Ghi và đọc toàn bộ record rất nhanh -> phù hợp streaming (Kafka, Flink)
- Schema evolution linh hoạt: thêm/xóa cột mà không phá vỡ file cũ 
- Serialize / deserialize tốt qua mạng 
File ==.Avro== gồm 2 thành phần chính: Header và Data Block!

![[AvroArchitecture.png]]
### 1.1 Header 
Header gồm 3 thành phần chính 
**Magic bytes** là 4 bytes cố định `4F 62 6A 01` (tức là chữ `Obj` + `1`). Bất kỳ tool nào khi đọc file đều kiểm tra 4 bytes này trước — nếu không khớp thì biết ngay file bị lỗi hoặc không phải Avro.

**Metadata** được lưu dưới dạng `map<string, bytes>`. Key quan trọng nhất là `avro.schema` — đây là toàn bộ JSON schema mô tả cấu trúc dữ liệu. Key `avro.codec` cho biết thuật toán nén: `null` (không nén), `deflate`, `snappy`, hoặc `zstandard`. Nén áp dụng trên từng block, không phải toàn file.

**Sync marker** là 16 byte ngẫu nhiên, sinh ra một lần khi tạo file và lưu vào header. Nó được sao chép lại ở cuối mỗi Data Block. Mục đích: khi đọc song song (MapReduce chia file thành nhiều split), worker có thể scan byte-by-byte để tìm chuỗi 16 byte này. Khi khớp, byte tiếp theo chính là đầu block mới — không cần đọc lại từ đầu file.
### 1.2 DATA BLOCK 
Mỗi block gồm: `count` (số row, encode bằng zigzag varint) → `size` (byte size phần data đã nén) → `serialized rows` (binary rows) → `sync marker` (16 byte copy từ header).
Các rows bên trong được gom lại rồi nén cả cụm — đây là lý do nén Avro hiệu quả hơn nén từng row riêng lẻ.. 
### 1.3 Cơ chế đọc file
**Quy tắc đọc bytes của avro như sau:** 
1. Đọc Magic bytes - 4 bytes đầu tiên: nếu khớp thì file được coi là Avro hợp lệ.
2. Các bytes tiếp theo được đọc theo cấu trúc map:
```
[số lượng cặp key-value] [độ dài key] [bytes của key] [độ dài value] [bytes của value] ...
```
	- Đọc 1 số (varint) → biết có bao nhiêu key-value
	- Đọc 1 số → độ dài của key
	- Đọc N bytes → tên key
	- Đọc 1 số → độ dài của value
	- Đọc N bytes → value (JSON schema dưới dạng bytes)
	- Lặp lại cho đến hết
**Cơ chế worker tìm ranh giới block:**
1. Lấy sync marker từ Header → giữ trong RAM
2. Nhảy vào offset được giao
3. Scan bytes, so khớp với 16 bytes đó (sliding window — có thể dùng Boyer-Moore / KMP)
4. Khớp hết 16 bytes → byte tiếp theo = đầu block mới → bắt đầu đọc
### 1.4 Câu hỏi thêm: Tại sao không lưu offset vào Header?

Avro được thiết kế cho streaming write — tại thời điểm ghi, chưa biết sẽ có bao nhiêu block:
```
Thời gian →

t=0   Ghi Header xuống đĩa  ← lúc này chưa có block nào
t=1   Ghi Block 1
t=2   Ghi Block 2
t=3   Ghi Block 3
...
t=?   Không biết khi nào dừng (Kafka stream vô tận)
```
Nếu muốn lưu offset vào Header, bạn phải **quay ngược lại sửa Header** sau khi ghi xong data. Điều này:

- **Không thể làm với stream** — stream chỉ ghi tiến về phía trước, không seek ngược lại được (nghĩ như nước chảy — không chảy ngược)
- **Nguy hiểm khi crash** — đang ghi block 5, máy chết, Header vẫn ghi offset của block 1-4, nhưng block 4 chưa xong → file corrupt hoàn toàn, không đọc được gì

Sync marker giải quyết cả 2: không cần sửa Header, và nếu crash giữa chừng thì chỉ mất block đang ghi, các block trước vẫn đọc được bình thường.
## 2. Parquet 
Parquet lưu dữ liệu theo **cột (columnar)** — tức là tất cả giá trị của cột A nằm cạnh nhau, rồi mới đến cột B. Đây là định dạng cực phổ biến trong data warehouse.
```
Avro:                          Parquet:
                               
row1: [id=1, name=An, sal=10]  cột id:   [1, 2, 3, 4]
row2: [id=2, name=Bình,sal=12] cột name: [An, Bình, Chi, Dũng]
row3: [id=3, name=Chi, sal=9 ] cột sal:  [10, 12, 9, 15]
row4: [id=4, name=Dũng,sal=15]

→ Đọc 1 row = 1 lần đọc      → Đọc 1 cột = 1 lần đọc
→ Tốt cho ghi/stream          → Tốt cho analytics
```

**Ưu điểm:**
- Query chọn vài cột trên bảng triệu dòng → chỉ đọc đúng cột cần, **rất nhanh**
- Nén tốt vì dữ liệu cùng cột thường có pattern giống nhau
- Tương thích tốt với Spark, Hive, BigQuery, Athena, Snowflake...

**Ví dụ thực tế:** Bạn có bảng 1 tỷ dòng với 50 cột. Query `SELECT SUM(revenue) WHERE country='VN'` chỉ cần đọc 2 cột thay vì toàn bộ file.
### 2.1 Cấu trúc file 
![[ParquetArchitecture.png]]
Parquet tổ chức data theo 3 tầng lồng nhau: 
- Tầng 1: Row Group (~128MB): Parquet chia toàn bộ data thành từng cục hàng ngang. Row group 1 chứa hàng 1-1000000, row -group 2 chưa hàng tiếp theo . Mỗi row group độc lập đọc song song được 
- Tầng 2: Column Chunk: trong mỗi row group dữ liệu được tách ra theo cột. Column chunk `salary` của row group 1 chứa toàn bộ giá trị salary của 1 triệu hàng đó - nằm liền nhau trên đĩa. Đây là lý do query `SUM(salary)` chỉ caaqnf đọc đúng column chunk đó bỏ qua hết các cột khác
- Tầng 3 (Page ~ 1MB): Mỗi column chunk lại chia nhỏ thành pages. Page là đơn vị nhỏ nhất để đọc và nén — mỗi page được nén độc lập.
### 2.2 Cơ chế đọc file
Parquet không có Header như Avro. Thay vào đó có **Footer ở cuối file** chứa toàn bộ metadata — schema, offset của từng row group, statistics từng cột.
Reader đọc Parquet:
1. Đọc 8 bytes CUỐI file → lấy `footer_length` + verify "PAR1"
2. Seek ngược lên: `file_size - 8 - footer_length`
3. Đọc toàn bộ Footer → biết schema, biết offset từng row group
4. Seek đến đúng row group / column chunk cần đọc
5. Đọc data — không cần đọc gì thừa
Do đó Parquet rất nhanh cho analytics — trước khi đọc 1 byte data, nó đã biết chính xác cần đọc ở đâu trong file.
### 2.3 Tại sao Parquet đặt footer ở cuối thay vì Header ở đầu ? 
## 3. ORC
ORC cũng là **columnar** như Parquet, nhưng được tối ưu đặc biệt cho hệ sinh thái **Hive/Hadoop**. ORC có thêm built-in index và bloom filter ngay trong file.

**Ưu điểm:**

- Built-in statistics (min/max/count) và bloom filter → query engine có thể **skip cả file** nếu biết chắc không có dữ liệu cần tìm
- Nén tốt hơn Parquet một chút trong một số workload Hive
- ACID transactions hỗ trợ tốt hơn trong Hive

**Ví dụ thực tế:** Hive data warehouse lọc log theo ngày, ORC tự động bỏ qua các stripe không chứa ngày cần tìm nhờ min/max index.
### 3.1 Cấu trúc file
ORC tổ chức data thành các **Stripe**, mỗi Stripe gồm:

- **Index data:** statistics (min/max/count) và bloom filter của chính Stripe đó
- **Row data:** dữ liệu thực tế, lưu theo cột (column streams)
- **Stripe footer:** metadata của Stripe

Cuối file là **File Footer** (danh sách stripe, schema, statistics tổng) và **Postscript**.
![[ORCArchitecture.png]]
### 3.2 Index nằm trong Stripe, không phải footer 
- Parquet: statistics nằm ở Footer → reader phải load Footer trước, rồi mới biết skip row group nào.	
- ORC: mỗi Stripe tự chứa index của chính nó → đọc đến Stripe nào, có index của Stripe đó luôn. Hive đặc biệt tối ưu cho pattern này.
###  3.3 Bloom filter tích hợp sẵn 
```
Query: WHERE name = 'Nguyễn Văn A'

Stripe 1 bloom filter: "Nguyễn Văn A" có trong này không?
  → Không  → skip toàn bộ Stripe 1, không đọc 1 byte data nào

Stripe 2 bloom filter: có không?
  → Có (có thể) → đọc Stripe 2
```
Bloom filter trả lời "chắc chắn không có" hoặc "có thể có" — không bao giờ bỏ sót row cần tìm, nhưng đôi khi đọc thêm stripe thật ra không có (false positive chấp nhận được).
### 3.3 Cơ chế đọc file 
ORC thêm một tầng nữa ở cuối cùng gọi là **Postscript**, chứa:
- Codec nén (zlib, snappy, lz4...)
- Version ORC
- Độ dài của File Footer

> ***Lưu ý quan trọng: Postscript không bao giờ bị nén — vì reader cần đọc nó đầu tiên để biết dùng thuật toán gì để giải nén Footer. Nếu Postscript cũng bị nén thì không biết dùng gì để giải nén nó — chicken-and-egg problem.***

Flow đọc ORC:

```
1. Đọc byte CUỐI CÙNG → postscript_length
2. Seek ngược lên đọc Postscript → biết codec + footer_length
3. Seek ngược tiếp đọc File Footer → biết danh sách stripe + offset
4. Với mỗi stripe cần đọc: đọc Index trước → skip hay đọc tiếp
5. Đọc đúng column stream cần thiết
```
## 4. Summary 

|                  | Avro             | Parquet          | ORC                        |
| ---------------- | ---------------- | ---------------- | -------------------------- |
| Lưu trữ          | Row-based        | Columnar         | Columnar                   |
| Metadata         | Header (đầu)     | Footer (cuối)    | Footer + Postscript (cuối) |
| Index/statistics | Không có         | Footer           | Trong từng Stripe          |
| Bloom filter     | Không            | Có (optional)    | Có (mặc định)              |
| Phừ hợp          | Streaming write  | Analytics rộng   | Hive/analytics             |
| Read Parralle    | Sync marker scan | Offset từ Footer | Offset từ Footer           |

---

## 5. Câu hỏi ôn tập

1. So sánh Avro và Parquet: khi nào dùng Avro, khi nào dùng Parquet? Tại sao?
2. Tại sao Parquet đặt metadata ở Footer (cuối file) thay vì Header (đầu file)?
3. Sync marker trong Avro giải quyết vấn đề gì? Tại sao không lưu offset vào Header?
4. ORC có gì mà Parquet không có? (Gợi ý: Bloom filter, Index trong Stripe)
5. Giải thích **Postscript** trong ORC và tại sao nó không bao giờ được nén.
6. Query `SELECT SUM(revenue) WHERE country='VN'` trên bảng 1 tỉ dòng 50 cột: Parquet cần đọc bao nhiêu cột? Tại sao columnar format nhanh hơn row-based cho analytics?

---

## 6. Related Topics

- [[Table Format]] — Table Format (Delta Lake, Iceberg, Hudi) được xây dựng **trên** các File Format này (thường là Parquet)
- [[Page in DBMS]] — Khái niệm "Page" trong Parquet tương tự Page trong DBMS: đơn vị nhỏ nhất để đọc và nén
- [[Indexes and Indexing Strategy]] — ORC có built-in index và Bloom filter ngay trong file, giúp skip data không cần thiết
- [[Data Change Management]] — CDC events thường được serialize dưới dạng Avro qua Kafka
