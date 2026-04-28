# Cloud Platforms

> Phần `09` tập trung vào các dịch vụ cloud phổ biến mà data engineer thường phải dùng để chạy compute, ETL, warehouse và hạ tầng nền. Ở giai đoạn hiện tại, module này ưu tiên AWS trước.

## Luồng học nên đi

```text
aws/aws-ec2
→ aws/aws-emr
→ aws/aws-glue
→ aws/aws-redshift
```

## Tool Notes

- [[aws-ec2]] — lớp compute hạ tầng cơ bản nhất trên AWS.
- [[aws-emr]] — managed cluster cho Hadoop/Spark/Flink workloads.
- [[aws-glue]] — serverless data integration và catalog trên AWS.
- [[aws-redshift]] — cloud data warehouse theo hướng OLAP/MPP.

## Học cùng phần khác

- [[storage-moc|Storage & Formats]] — cloud services chỉ thật sự phát huy khi hiểu storage layout và file formats.
- [[query-moc|Processing & Transformation]] — EMR/Glue thường chạy Spark/dbt-like workloads.
- [[analytics-moc|Data Querying & Analytics]] — Redshift là một backend analytics quan trọng.
- [[orchestration-moc|Orchestration]] — Airflow thường điều phối EMR/Glue jobs trên production.

---
**Tags:** #data-engineering #cloud #aws #moc #intermediate
