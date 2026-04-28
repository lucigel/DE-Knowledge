# Data Querying & Analytics

> Phần `05` tập trung vào các engine dùng để query và phân tích dữ liệu ở quy mô lớn: SQL on Data Lake, search engine, và real-time OLAP phục vụ dashboard hoặc user-facing analytics.

## Luồng học nên đi

```text
presto/presto-overview
→ presto/presto-query-optimization
→ trino/trino-overview
→ elasticsearch/elasticsearch-overview
→ elasticsearch/elasticsearch-mapping-analyzers
→ elasticsearch/elasticsearch-query-dsl
→ clickhouse-starrocks
```

## Core Concepts

- [[clickhouse-starrocks]] — hiểu lớp engine phục vụ sub-second analytics khác gì với query engine kiểu Presto/Trino.

## Tool Notes

- [[presto-overview]] — distributed SQL engine cho ad-hoc analytics và query federation.
- [[presto-query-optimization]] — cách đọc plan và viết query để không đốt tài nguyên cluster vô ích.
- [[trino-overview]] — hướng cloud-native hơn của họ Presto, mạnh hơn ở ecosystem hiện đại.
- [[elasticsearch-overview]] — search engine dùng inverted index cho full-text search và log analytics.
- [[elasticsearch-mapping-analyzers]] — cách khai báo field types và text analysis đúng để search không sai nghĩa.
- [[elasticsearch-query-dsl]] — cách diễn đạt query/search/filter/aggregation trong Elasticsearch.

## Học cùng phần khác

- [[storage-moc|Storage & Formats]] — file format, partition và table format quyết định rất lớn tới hiệu năng query.
- [[query-moc|Processing & Transformation]] — SQL fundamentals và transformation logic là nền trước khi học query engines.
- [[superset-overview]] — BI layer thường ngồi trên Presto, Trino hoặc ClickHouse.
- [[kibana-overview]] — Kibana là visualization layer phổ biến đi cùng Elasticsearch.

---
**Tags:** #data-engineering #analytics #query-engine #search #moc #intermediate
