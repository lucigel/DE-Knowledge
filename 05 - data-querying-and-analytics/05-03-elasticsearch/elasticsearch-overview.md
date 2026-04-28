# Elasticsearch Overview

## ❓ Vấn đề Tool này giải quyết

Các cơ sở dữ liệu quan hệ (PostgreSQL, MySQL) sử dụng cấu trúc B-Tree để lập chỉ mục (Index). B-Tree rất tuyệt cho việc tìm kiếm chính xác (VD: `id = 1`) hoặc theo khoảng (VD: `price BETWEEN 1 AND 10`), nhưng lại vô dụng trước bài toán tìm kiếm văn bản tự do (Full-text search), ví dụ như gõ từ khóa `"laptop gaming giá rẻ"` và tìm ra sản phẩm phù hợp. Nếu dùng toán tử `LIKE '%laptop gaming%'`, DB sẽ phải rà soát từ dòng đầu tiên tới dòng cuối cùng (Full Table Scan) cực kỳ chậm chạp và không thể xếp hạng (Ranking) độ liên quan.

## 💡 Giải pháp & Tư duy

**Elasticsearch (ES)** giải quyết vấn đề Full-text Search thông qua cơ chế **Inverted Index (Chỉ mục đảo ngược)**. Nó bẻ nhỏ (Tokenize) đoạn văn bản dài thành các từ đơn (Tokens) và lưu lại danh sách các Document chứa từ đó. 

Thay vì lưu: `Document 1 -> Chứa văn bản "laptop gaming giá rẻ"`.
Nó sẽ lưu: 
- Từ `"laptop"` -> Nằm ở `Document 1`, `Document 5`.
- Từ `"gaming"` -> Nằm ở `Document 1`, `Document 9`.

Khi người dùng tìm kiếm, ES chỉ tốn `O(1)` (lookup trong Hash map) để lấy ra tất cả ID chứa từ khóa và tính điểm độ liên quan (TF-IDF/BM25) để đưa kết quả liên quan nhất lên đầu.

## 🔧 Công cụ / Khái niệm ra đời

**Kiến trúc Elasticsearch:**
- **Node & Cluster:** Một cụm máy chủ ES gồm nhiều Node. Có Master Node (quản lý meta) và Data Node (lưu trữ data).
- **Index:** Tương đương với 1 Table trong RDBMS.
- **Document:** Tương đương với 1 Row, được lưu dưới định dạng JSON.
- **Shard:** Một Index thường quá lớn nên bị cắt nhỏ thành nhiều Shard (mảnh). Mỗi Shard là một engine Apache Lucene độc lập. Các Shard được phân tán ra nhiều Node để chạy truy vấn song song, đồng thời có bản sao (Replica Shard) để đề phòng mất dữ liệu.

## 💻 Code Example

### 1. Inverted Index Workflow
Khi bạn nạp Document vào ES: `PUT /products/1 { "title": "Laptop Gaming ASUS ROG" }`
Nó sẽ đi qua chu trình **Analysis (Analyzer)**:
1. **Lowercase:** Viết thường toàn bộ -> `"laptop gaming asus rog"`
2. **Tokenizer:** Tách theo dấu cách -> `["laptop", "gaming", "asus", "rog"]`
3. **Lưu Inverted Index:** Thêm các từ trên vào từ điển, trỏ về Document ID = 1.

### 2. Truy vấn Query DSL (Tìm kiếm văn bản)

Khi người dùng tìm kiếm, query cũng được bẻ nhỏ như trên và tìm kiếm trong Inverted Index:

```json
GET /products/_search
{
  "query": {
    "match": {
      "title": "laptop asus"    // Sẽ tìm các doc chứa "laptop" HOẶC "asus"
    }
  }
}
```

## 🖼️ Diagram Suggestion

Tìm diagram về chủ đề này với keywords:
- `"elasticsearch inverted index diagram"`
- `"elasticsearch cluster nodes shards architecture"`
- Nguồn gợi ý: Elastic.co documentation, System Design Primer.

## 🔗 Related Notes

- [[indexes-and-indexing-strategy]] — Sự khác biệt giữa B-Tree (RDBMS) và Inverted Index (Elasticsearch).
- [[elasticsearch-mapping-analyzers]] — Cách cấu hình bộ phân tách từ (Analyzer) phù hợp với tiếng Việt thay vì dùng tiếng Anh.
- [[elasticsearch-query-dsl]] — Ngôn ngữ truy vấn phức tạp của ES.
- [[kibana-overview]] — Giao diện biểu đồ (Visualization) gắn liền với Elasticsearch trong bộ ELK Stack.

## 🧠 Quiz

**Q1: Inverted Index lưu trữ dữ liệu theo chiều "đảo ngược" như thế nào so với cơ sở dữ liệu quan hệ truyền thống?**

<details>
<summary>👁️ Xem đáp án</summary>

RDBMS truyền thống lưu trữ theo chiều thuận: `Record/Row -> Giá trị các cột`. Để tìm xem một từ nằm ở row nào, hệ thống phải lướt qua toàn bộ rows (nếu không có index đặc biệt). 
Inverted Index lưu theo chiều đảo ngược: `Từ khóa (Token) -> Danh sách ID của các Documents chứa từ khóa đó`. Giúp tốc độ tìm kiếm văn bản trở thành truy vấn trực tiếp (O(1)).

</details>

---

**Q2: Tại sao Elasticsearch cực kỳ tốt cho Full-text Search nhưng lại KHÔNG ĐƯỢC dùng để làm Primary Database thay thế PostgreSQL/MySQL?**

<details>
<summary>👁️ Xem đáp án</summary>

Elasticsearch không hỗ trợ giao dịch ACID (ví dụ: chuyển tiền ngân hàng cần nguyên vẹn toàn bộ hoặc rollback) và nó không hỗ trợ JOIN giữa các bảng hiệu quả như CSDL quan hệ. Hơn nữa, để phục vụ tìm kiếm cực nhanh, ES "hy sinh" tốc độ Ghi (Write/Update rất tốn kém). Vì vậy ES thường đóng vai trò là "Search Engine" đứng cạnh làm phụ tá cho Primary Database.

</details>

---
**Tags:** #data-engineering #querying #elasticsearch #search #concept #intermediate
