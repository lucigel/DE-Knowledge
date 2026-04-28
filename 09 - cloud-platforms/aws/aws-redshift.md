# AWS Redshift

## ❓ Vấn đề Tool này giải quyết

Khi công ty muốn phân tích dữ liệu, Data Engineer thường cài đặt cơ sở dữ liệu truyền thống (OLTP) như PostgreSQL hoặc MySQL lên một máy chủ EC2. 
Tuy nhiên, PostgreSQL sinh ra để xử lý các giao dịch nhỏ lẻ từng dòng (Ví dụ: Khách hàng A thêm 1 sản phẩm vào giỏ hàng). 
Khi Sếp yêu cầu: "Tính TỔNG DOANH THU của 5 tỷ đơn hàng trong vòng 5 năm qua, chia theo Tỉnh và Tháng". Câu lệnh SQL `SUM` kết hợp `GROUP BY` này sẽ bắt PostgreSQL đọc cả bảng 5 tỷ dòng, quét qua ổ cứng đến mức cạn kiệt CPU và RAM, treo máy hàng tiếng đồng hồ.

## 💡 Giải pháp & Tư duy

**Amazon Redshift** ra đời để giải quyết vấn đề Data Warehousing (Kho dữ liệu) cấp độ Petabyte. Nó là một hệ quản trị cơ sở dữ liệu **OLAP (Online Analytical Processing)**.

Redshift chiến thắng bài toán quét 5 tỷ dòng bằng 2 tư duy thiết kế cốt lõi:
1. **Lưu trữ dạng Cột (Columnar Storage):** Thay vì lưu theo dòng như PostgreSQL, Redshift cắt nhỏ dữ liệu thành các cột. Nếu câu SQL chỉ đòi đếm cột "Doanh Thu", Redshift chỉ bốc đúng cái cột đó trên ổ đĩa để đọc, phớt lờ cột "Tên", "Tuổi", tiết kiệm I/O ổ cứng gấp 10 lần.
2. **Kiến trúc Xử lý Song song hàng loạt (MPP - Massively Parallel Processing):** Redshift không chạy trên 1 máy tính. Nó chạy trên một cụm (Cluster) gồm hàng chục máy (Compute Nodes). Khi bạn gõ câu SQL, Leader Node sẽ chia nhỏ 5 tỷ dòng ra thành 50 gói nhỏ, ném cho 50 máy chạy tính toán đồng thời, trả về kết quả trong vòng vài giây.

## ⚙️ Cách hoạt động (cơ chế cốt lõi)

### 1. Kiến trúc Cụm (Cluster Architecture)
- **Leader Node:** "Bộ não" tiếp nhận câu SQL từ người dùng (hoặc từ phần mềm BI như Superset), lên kế hoạch thực thi (Query Plan) và phân phát việc.
- **Compute Nodes:** "Tay chân" chứa dữ liệu thực tế và thực hiện tính toán.
- Băng thông mạng cực lớn của AWS cho phép các Compute Nodes trao đổi dữ liệu với nhau cực nhanh trong quá trình `JOIN` bảng.

### 2. Sắp xếp và Phân mảnh (Sort Key & Dist Key)
Đây là "linh hồn" quyết định Redshift của bạn chạy như tên lửa hay chạy như rùa bò:
- **Distribution Key (Khóa phân mảnh):** Quyết định xem dòng dữ liệu thứ 1 tỷ sẽ được lưu vật lý ở máy Compute Node số mấy. Có 3 kiểu:
  - *KEY:* Ném dữ liệu cùng Key vào chung một máy (VD: Chia theo `user_id`). Rất tốt nếu bạn thường xuyên JOIN các bảng có chung `user_id`.
  - *ALL:* Copy nguyên cái bảng sang tất cả các máy. Tuyệt vời cho các bảng nhỏ (Dimension table) để tránh việc các máy phải trao đổi dữ liệu qua mạng khi JOIN (Tránh Broadcast).
  - *EVEN:* Phát bài đều như chia bài tây vòng tròn. Tốt cho các bảng không bao giờ đem đi JOIN.
- **Sort Key (Khóa sắp xếp):** Sắp xếp dữ liệu vật lý trên ổ cứng. Nếu thường xuyên truy vấn theo `created_at`, chọn cột này làm Sort Key sẽ giúp Redshift bỏ qua (Skip) toàn bộ các khối dữ liệu cũ mà không cần đọc.

### 3. Redshift Spectrum
Nếu dữ liệu cũ của 5 năm trước chiếm quá nhiều dung lượng, lưu trên ổ SSD đắt đỏ của Redshift thì quá lãng phí.
**Redshift Spectrum** cho phép bạn để nguyên đống dữ liệu lịch sử đó ở ngoài kho lạnh (Amazon S3 dưới định dạng Parquet). Bạn gõ SQL trên Redshift, nó sẽ "với tay" ra ngoài S3 đọc thẳng dữ liệu đó đem vào tính toán. Nghĩa là: Tận dụng sức mạnh Query của Redshift trên kho lưu trữ siêu rẻ của S3 (Data Lakehouse architecture).

## 💻 Cú pháp / Code Examples

Bề ngoài, Redshift nói ngôn ngữ PostgreSQL chuẩn (Nó dựa trên core của PostgreSQL 8.0.2 cũ). Bạn dùng các Tool SQL bình thường như DBeaver để kết nối và viết lệnh tạo bảng.
Tuy nhiên, có sự khác biệt ở cú pháp Tạo Bảng để áp dụng Dist/Sort Key:

```sql
-- Tạo bảng thiết kế tối ưu cho Redshift
CREATE TABLE analytics.sales_fact (
    sale_id BIGINT,
    seller_id BIGINT,
    product_id BIGINT,
    quantity INT,
    price DECIMAL(10,2),
    sale_date DATE
)
DISTSTYLE KEY            -- Chia bảng vật lý dựa vào khóa
DISTKEY (seller_id)      -- Khóa là seller_id (Các sale của cùng 1 người bán sẽ nằm chung 1 máy tính)
SORTKEY (sale_date);     -- Sắp xếp dữ liệu ổ cứng theo ngày bán để quét nhanh

-- Lệnh COPY (Cách nhanh nhất để bơm hàng tỷ dòng từ S3 vào Redshift)
COPY analytics.sales_fact
FROM 's3://my-bucket/sales_data/'
IAM_ROLE 'arn:aws:iam::123456789:role/RedshiftS3Access'
FORMAT AS PARQUET;
```

## ⚠️ Gotchas & Common Mistakes

- **Thực hiện UPDATE / DELETE thường xuyên:** Redshift thiết kế để APPEND (Thêm mới) và ĐỌC khối lượng khổng lồ. Việc bạn viết các vòng lặp UPDATE từng dòng dữ liệu trong Redshift là hành vi "tự sát". (Redshift không thực sự xóa dòng, nó đánh dấu xóa, và tạo dòng mới, khiến bảng bị rác phình to). Nếu cần Update, hãy lưu dữ liệu thay đổi ở S3 bằng Apache Iceberg, hoặc dùng lệnh TRUNCATE nguyên bảng rồi chèn lại.
- **Vacuum và Analyze:** Căn bệnh kinh niên. Sau khi thêm/xóa quá nhiều dữ liệu, dữ liệu vật lý bị lộn xộn. Bạn PHẢI chạy lệnh `VACUUM` để dọn rác và sắp xếp lại, và `ANALYZE` để Leader Node biết bảng nào to/bảng nào nhỏ mà lên kế hoạch tính toán. (Hiện nay AWS đã ra mắt Auto-Vacuum để đỡ cực cho Engineer).
- **Chọn sai Distribution Key gây "Nghẽn mạng":** Nếu bạn JOIN 2 bảng siêu to mà không có chung Dist Key. Redshift bắt buộc phải copy hàng tỷ dòng ném qua mạng nội bộ cho các máy trao đổi với nhau (Data Redistribution). Điều này làm Cụm Redshift của bạn "đơ" vì băng thông mạng cạn kiệt.

## 🔗 Related Notes

- [[pages-in-dbms]] — Hiểu về Columnar Format (Lưu trữ dạng cột) sẽ giải thích sự bá đạo của Redshift.
- [[trino-overview]] — Trino cũng là MPP giống Redshift, nhưng Trino chuyên trị mảng "Truy vấn từ S3 không cần copy dữ liệu vào kho".
- [[superset-overview]] — BI Tools luôn được cắm đầu ra (Target) thẳng vào Redshift để render Dashboard.

## 🧠 Quiz

**Q1: Đội Data cần load (tải) file CSV 500GB từ S3 vào bảng Redshift. Bạn được chọn giữa: (1) Viết 1 script Python tải file xuống, đọc từng dòng và gọi lệnh `INSERT INTO redshift VALUES(...)`, hoặc (2) Dùng lệnh `COPY` của Redshift. Tại sao cách số 1 lại là "trò hề"?**

<details>
<summary>👁️ Xem đáp án</summary>

Dùng lệnh `INSERT INTO` từng dòng để đưa dữ liệu vào Redshift là "trò hề" vì nó đẩy dữ liệu đi qua cánh cổng độc đạo là **Leader Node**, Leader Node sẽ xử lý tuần tự và đùn xuống Compute Nodes, tốc độ cực kỳ thê thảm.
Lệnh `COPY` tận dụng sức mạnh MPP: Leader Node ra lệnh "Tụi bây ra lấy hàng đi", và 50 máy Compute Nodes sẽ cùng lúc thò tay trực tiếp ra S3 bốc dữ liệu song song (Parallel load) đem thẳng vào bụng chúng nó. Thời gian load giảm từ vài ngày xuống còn vài phút.

</details>

---

**Q2: Một nhà quản trị Database MySQL giỏi (DBA) mới chuyển sang làm Data Engineer trên Redshift. Anh ta bắt đầu tạo Index (B-Tree Index) trên cột `user_id` để tăng tốc độ tìm kiếm. Sai lầm kiến trúc của anh ta ở đây là gì?**

<details>
<summary>👁️ Xem đáp án</summary>

Redshift **KHÔNG CÓ KHÁI NIỆM INDEX**. Cấu trúc B-Tree Index sinh ra để tối ưu việc tìm kiếm 1 dòng duy nhất trong bài toán OLTP. 
Redshift là OLAP (Quét hàng tỷ dòng tính tổng). Để tăng tốc tìm kiếm, Redshift dùng **Zone Maps** (Lưu Min/Max của từng cục dữ liệu) và **Sort Key** (Sắp xếp vật lý). Khi quét, nó dựa vào Zone Maps để loại bỏ trực tiếp các khối đĩa không liên quan. Việc tạo Index vừa vô tác dụng, vừa đi ngược lại thiết kế Columnar MPP của Redshift.

</details>

---
**Tags:** #data-engineering #cloud #aws #redshift #data-warehouse #mpp #tool #advanced
