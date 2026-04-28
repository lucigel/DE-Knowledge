# Hng dn chi tit: D n E-commerce Data Pipeline

> [!IMPORTANT]
> y l hng dn Step-by-Step. Hy lm xong bc 1 ri mi sang bc 2. ng vi vng!

## Phase 1: Chun b mi trng (Mt khong 10-15 pht)

1. To th mc d n: `d:\DE_2026\11 - First Project - Ecommerce`
2. To file `docker-compose.yml` (Ti s cung cp ni dung file ny  bc sau).
3. M Terminal (PowerShell/CMD) ti th mc  v g:
   ```bash
   docker-compose up -d
   ```
4. **Kim tra:** M trnh duyt, truy cp `localhost:9000` (Giao din MinIO). Nu vo c l thnh cng.

---

## Phase 2: To ngun d liu (Source)

1. Chng ta cn mt bng  Postgres  cha n hng.
2. Truy cp vo Postgres:
   ```bash
   docker exec -it postgres psql -U user -d ecommerce
   ```
3. Chy lnh SQL to bng:
   ```sql
   CREATE TABLE orders (
       id SERIAL PRIMARY KEY,
       customer_name VARCHAR(100),
       product_name VARCHAR(100),
       price DECIMAL(10, 2),
       order_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
   );
   ```
4. Chy script Python `generator.py` (Ti s vit cho bn)   d liu vo.

---

## Phase 3: Cu hnh "ng dn" Debezium

1. Debezium s theo di bng `orders`.
2. Gi lnh cu hnh cho Debezium (Dng Postman hoc Curl):
   ```bash
   curl -i -X POST -H "Accept:application/json" -H "Content-Type:application/json" localhost:8083/connectors/ -d '{
     "name": "ecommerce-connector",
     "config": {
       "connector.class": "io.debezium.connector.postgresql.PostgresConnector",
       "database.hostname": "postgres",
       "database.port": "5432",
       "database.user": "user",
       "database.password": "password",
       "database.dbname" : "ecommerce",
       "database.server.name": "dbserver1",
       "table.include.list": "public.orders"
     }
   }'
   ```

---

## Phase 4: X l vi Flink SQL

1. M Flink SQL Client:
   ```bash
   docker exec -it flink-jobmanager ./bin/sql-client.sh
   ```
2. To bng o kt ni vi Kafka.
3. To bng kt ni vi Iceberg.
4. Chy lnh: `INSERT INTO iceberg_table SELECT * FROM kafka_table;`

---

## Phase 5: Tn hng thnh qu

1. M Trino CLI hoc DBeaver.
2. Kt ni Trino (port 8080).
3. G: `SELECT product_name, SUM(price) FROM iceberg.db.orders GROUP BY 1;`
4. Xem doanh thu nhy s thi gian thc!
