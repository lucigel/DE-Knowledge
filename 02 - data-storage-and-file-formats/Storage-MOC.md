# Storage & File Formats

> Mục tiêu của phần `02` là hiểu dữ liệu được lưu như thế nào từ tầng physical storage cho tới file/table format, và vì sao những quyết định đó ảnh hưởng trực tiếp đến query performance.

## Luồng học nên đi

```text
pages-in-dbms
→ indexes-and-indexing-strategy
→ partitioning-strategy
→ file-formats
→ table-formats
→ schema-evolution
```

## Core Concepts

- [[pages-in-dbms]] — hiểu đơn vị đọc/ghi cơ bản của DBMS ở tầng physical.
- [[indexes-and-indexing-strategy]] — hiểu cách database giảm số page phải đọc.
- [[partitioning-strategy]] — hiểu cách chia dữ liệu lớn để pruning và lifecycle management tốt hơn.
- [[file-formats]] — hiểu vì sao Avro, Parquet, ORC ra đời cho các workload khác nhau.
- [[table-formats]] — hiểu vì sao lakehouse cần metadata layer như Delta Lake, Iceberg, Hudi.
- [[schema-evolution]] — hiểu cách hệ thống chịu được schema drift mà không làm gãy pipeline.

## Tool Notes

- [[cassandra-overview]] — wide-column distributed database tối ưu cho high write throughput và multi-DC availability.
- [[redis-overview]] — in-memory data store tối ưu cho cache, session, counter, queue nhẹ và real-time access.

## Học cùng phần khác

- [[foundations-moc|Foundations]] — nền tảng để hiểu B-Tree, hashing, disk I/O.
- [[query-moc|Query & Transform]] — query performance phụ thuộc mạnh vào storage layout, index, partition và file format.
- [[data-change-management]] — CDC sink thường đổ vào Parquet hoặc modern table formats.
- [[kafka-overview]] — Kafka thường dùng Avro/Schema Registry ở đầu vào, rồi landing xuống storage layer.
- [[optimize-zorder-vacuum|OPTIMIZE, ZORDER, VACUUM]] — bước tiếp theo khi đã hiểu file/table format trong lakehouse.

---
**Tags:** #data-engineering #storage #moc #concept #intermediate
