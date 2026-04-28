# OPTIMIZE, ZORDER, VACUUM

## ❓ Vấn đề Tool này giải quyết

Mỗi lần ghi vào Delta table (streaming, MERGE liên tục), Delta tạo nhiều file Parquet nhỏ. Sau 1000 lần MERGE → hàng nghìn files vài KB mỗi file. Query phải mở hàng nghìn files thay vì vài files lớn → **small file problem** — cực chậm.

## ⚙️ Cách hoạt động

**OPTIMIZE:** Gộp small files thành files lớn (~1GB). Không thay đổi data, chỉ tổ chức lại vật lý.

**ZORDER:** Sắp xếp data bên trong files theo cột chỉ định → Spark biết chính xác file nào chứa data cần tìm → **data skipping** hiệu quả.

**VACUUM:** Xóa files cũ không còn referenced bởi transaction log → tiết kiệm storage. Files cũ tồn tại để Time Travel hoạt động.

## 💻 Cú pháp / Code Examples

```sql
-- OPTIMIZE: gộp small files
OPTIMIZE finance.silver.transactions;
-- Trước: 1000 files × ~10KB = chậm
-- Sau:   2 files × ~1GB = nhanh

-- OPTIMIZE + ZORDER: gộp + sắp xếp theo cột
OPTIMIZE finance.silver.transactions
ZORDER BY (customer_id, transaction_date);
-- Data sắp xếp theo customer_id → query WHERE customer_id = 123
-- Spark biết chính xác file nào chứa customer 123 → skip files khác

-- VACUUM: xóa files cũ hơn 7 ngày (default retention)
VACUUM finance.silver.transactions;

-- VACUUM với retention tùy chỉnh
VACUUM finance.silver.transactions RETAIN 168 HOURS; -- minimum 7 ngày

-- DRY RUN: xem trước files sẽ bị xóa (không xóa thật)
VACUUM finance.silver.transactions DRY RUN;
```

## ⚠️ Gotchas & Common Mistakes

- **ZORDER không quá nhiều cột:** Hiệu quả giảm dần khi thêm cột. 2-3 cột là tối ưu.
- **Chọn cột ZORDER:** Dùng cột hay xuất hiện trong WHERE hoặc JOIN ON.
- **VACUUM minimum 168 giờ (7 ngày):** Không thể set thấp hơn trừ khi tắt safety check.
- **Sau VACUUM, không thể Time Travel** về versions có files đã bị xóa.
- **OPTIMIZE không ảnh hưởng kết quả query** — chỉ tổ chức lại files vật lý.

## 🔗 Related Notes

- [[time-travel-restore]] — VACUUM ảnh hưởng Time Travel
- [[partitioning-strategy]] — Partition + ZORDER kết hợp tối ưu
- [[file-formats]] — OPTIMIZE gộp Parquet files
- [[table-formats]] — OPTIMIZE là maintenance operation của Delta Lake

## 🧠 Quiz

**Q1: OPTIMIZE và ZORDER khác nhau thế nào?**

<details>
<summary>👁️ Xem đáp án</summary>

OPTIMIZE gộp small files thành large files → giảm số files cần scan. ZORDER sắp xếp data bên trong files theo cột chỉ định → giúp data skipping (Spark biết file nào chứa giá trị cần tìm). Thường dùng kết hợp: `OPTIMIZE table ZORDER BY (col)`.

</details>

---

**Q2: Tại sao VACUUM có minimum retention 168 giờ?**

<details>
<summary>👁️ Xem đáp án</summary>

Để bảo vệ Time Travel. Nếu VACUUM xóa files quá mới, các queries đang chạy hoặc Time Travel queries sẽ fail vì files không còn tồn tại. 7 ngày là safety margin đủ lớn cho hầu hết use cases.

</details>

---
**Tags:** #data-engineering #lakehouse #databricks #delta-lake #optimize #zorder #vacuum #tool #intermediate
