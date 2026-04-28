---
tags:
  - elasticsearch
  - mapping
  - analyzer
  - indexing
updated: 2026-04-19
prerequisite:
  - "[[Overview Elasticsearch]]"
related:
  - "[[File Format]]"
---

## Prerequisite
- [[Overview Elasticsearch]] — Cần hiểu inverted index và architecture trước

---

## 1. Tại sao Mapping quan trọng?

Mapping sai = kết quả tìm kiếm sai. Một khi index đã có data, **không thể thay đổi field type** — phải reindex toàn bộ.

```json
// Sai: dùng text cho field cần exact match (category)
"category": {"type": "text"}
// → "Laptop Gaming" bị tokenize → "laptop", "gaming"
// → query category = "Laptop Gaming" không match đúng!

// Đúng:
"category": {"type": "keyword"}
// → exact match, sortable, aggregatable
```

---

## 2. Field Types quan trọng

```json
{
  "mappings": {
    "properties": {

      // Text — full-text search, tokenized
      "title":       {"type": "text", "analyzer": "standard"},
      "description": {"type": "text", "analyzer": "vietnamese"},

      // Keyword — exact match, aggregation, sorting
      "status":      {"type": "keyword"},
      "brand":       {"type": "keyword"},
      "tags":        {"type": "keyword"},  // mảng keywords

      // Multi-field — vừa search vừa aggregate
      "product_name": {
        "type": "text",
        "fields": {
          "raw": {"type": "keyword"}    // product_name.raw → exact match
        }
      },

      // Numeric
      "price":         {"type": "float"},
      "stock_count":   {"type": "integer"},
      "view_count":    {"type": "long"},

      // Date
      "created_at":    {"type": "date", "format": "yyyy-MM-dd HH:mm:ss||epoch_millis"},

      // Boolean
      "is_active":     {"type": "boolean"},

      // Geo
      "location":      {"type": "geo_point"},

      // Object (nested JSON)
      "address": {
        "properties": {
          "city":    {"type": "keyword"},
          "street":  {"type": "text"}
        }
      },

      // Nested (array of objects với độc lập indexing)
      "reviews": {
        "type": "nested",
        "properties": {
          "user_id": {"type": "keyword"},
          "rating":  {"type": "integer"},
          "comment": {"type": "text"}
        }
      }
    }
  }
}
```

**`object` vs `nested`:**
- `object` — fields được flatten: `{"a": [{"b": 1}, {"b": 2}]}` → `a.b: [1, 2]`
- `nested` — mỗi object là document độc lập trong index → query chính xác theo từng object

---

## 3. Analyzers — Cách Elasticsearch tokenize text

**Standard Analyzer (default):**
```
Input:  "Laptop Gaming ASUS ROG 2026"
Steps:  Lowercase → Tokenize by whitespace/punctuation → Remove stopwords
Output: ["laptop", "gaming", "asus", "rog", "2026"]
```

**Anatomy của Analyzer:**
```
Character Filter → Tokenizer → Token Filters

Character Filter: biến đổi text trước khi tokenize
  - html_strip: bỏ HTML tags
  - mapping: replace ký tự đặc biệt

Tokenizer: tách text thành tokens
  - standard: theo whitespace + punctuation
  - whitespace: chỉ theo whitespace
  - keyword: không tách (toàn bộ text = 1 token)
  - edge_ngram: cho autocomplete

Token Filters: biến đổi tokens
  - lowercase: "Gaming" → "gaming"
  - stop: bỏ "the", "a", "an"...
  - stemmer: "running" → "run"
  - synonym: "laptop" → ["laptop", "notebook"]
  - asciifolding: "Nguyễn" → "Nguyen"
```

---

## 4. Custom Analyzer

```json
PUT /products
{
  "settings": {
    "analysis": {
      "char_filter": {
        "html_cleaner": {"type": "html_strip"}
      },
      "tokenizer": {
        "edge_ngram_tokenizer": {
          "type": "edge_ngram",
          "min_gram": 2,
          "max_gram": 20,
          "token_chars": ["letter", "digit"]
        }
      },
      "filter": {
        "vietnamese_stop": {
          "type": "stop",
          "stopwords": ["và", "hoặc", "của", "để", "với"]
        },
        "product_synonym": {
          "type": "synonym",
          "synonyms": [
            "laptop, máy tính xách tay, notebook",
            "điện thoại, phone, smartphone"
          ]
        }
      },
      "analyzer": {
        "product_search_analyzer": {
          "type": "custom",
          "char_filter": ["html_cleaner"],
          "tokenizer": "standard",
          "filter": ["lowercase", "vietnamese_stop", "product_synonym"]
        },
        "product_autocomplete_analyzer": {
          "type": "custom",
          "tokenizer": "edge_ngram_tokenizer",
          "filter": ["lowercase"]
        }
      }
    }
  },
  "mappings": {
    "properties": {
      "name": {
        "type": "text",
        "analyzer": "product_autocomplete_analyzer",   // indexing
        "search_analyzer": "product_search_analyzer"   // query (không dùng ngram khi search)
      }
    }
  }
}
```

**Test analyzer:**
```json
GET /products/_analyze
{
  "analyzer": "product_search_analyzer",
  "text": "Laptop Gaming ASUS ROG"
}

// Response:
{
  "tokens": [
    {"token": "laptop", "position": 0},
    {"token": "máy tính xách tay", "position": 0},  // synonym
    {"token": "gaming", "position": 1},
    {"token": "asus", "position": 2},
    {"token": "rog", "position": 3}
  ]
}
```

---

## 5. Index Settings quan trọng

```json
PUT /products
{
  "settings": {
    "number_of_shards": 3,       // quyết định lúc tạo, không đổi được
    "number_of_replicas": 1,     // có thể thay đổi sau

    "refresh_interval": "30s",   // default 1s — index mới được search sau 30s
                                  // tăng lên giảm overhead, giảm freshness
    "max_result_window": 10000,  // max offset cho pagination (default)

    "index.mapping.total_fields.limit": 1000  // giới hạn số fields
  }
}
```

**Bulk indexing optimization:**
```json
// Trước khi bulk index lớn:
PUT /products/_settings
{"index.refresh_interval": "-1",      // tắt refresh
 "index.number_of_replicas": 0}       // tắt replication

// Bulk index...

// Sau khi xong:
PUT /products/_settings
{"index.refresh_interval": "1s",
 "index.number_of_replicas": 1}

POST /products/_forcemerge  // merge segments để optimize read
```

---

## 6. Index Lifecycle Management (ILM)

Với log data, indices cần rotate và xóa tự động:

```json
PUT _ilm/policy/log_policy
{
  "policy": {
    "phases": {
      "hot": {
        "actions": {
          "rollover": {
            "max_size": "50GB",     // hoặc
            "max_age": "7d"         // tạo index mới sau 7 ngày
          }
        }
      },
      "warm": {
        "min_age": "30d",           // sau 30 ngày chuyển sang warm
        "actions": {
          "shrink": {"number_of_shards": 1},
          "forcemerge": {"max_num_segments": 1}
        }
      },
      "delete": {
        "min_age": "90d",           // xóa sau 90 ngày
        "actions": {"delete": {}}
      }
    }
  }
}
```

---

## 7. Reindex — Khi cần thay đổi mapping

Không thể đổi field type trực tiếp → phải reindex:

```json
// 1. Tạo index mới với mapping đúng
PUT /products_v2 { ...new mapping... }

// 2. Copy data từ index cũ
POST _reindex
{
  "source": {"index": "products_v1"},
  "dest":   {"index": "products_v2"}
}

// 3. Tạo alias để không cần đổi code
POST _aliases
{
  "actions": [
    {"remove": {"index": "products_v1", "alias": "products"}},
    {"add":    {"index": "products_v2", "alias": "products"}}
  ]
}
```

---

## Câu hỏi ôn tập

1. Tại sao không nên dùng `text` cho fields cần aggregate (GROUP BY equivalent)? Giải thích qua tokenization.
2. `object` type và `nested` type khác nhau thế nào? Khi nào cần `nested`?
3. `analyzer` và `search_analyzer` trong mapping khác nhau thế nào? Tại sao đôi khi cần set khác nhau?
4. Tại sao cần tắt `refresh_interval` và replicas trước khi bulk index?
5. Nếu cần đổi `price` field từ `text` sang `float` trên index đang production, làm thế nào?

---

## Related Topics

Prerequisite:
- [[Overview Elasticsearch]] — Inverted index, architecture, Query DSL cơ bản
