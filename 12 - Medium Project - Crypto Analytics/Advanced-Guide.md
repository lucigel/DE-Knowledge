# Medium Project: Real-time Crypto Analytics Platform

> [!IMPORTANT]
> D n ny s dng d liu tht t Binance. Yu cu my tnh c kt ni Internet n nh.

## 1. Kin trc h thng (Architecture)
`Binance WebSocket` -> `Python Ingestor` -> `Kafka` -> `Flink (Processing)` -> `Iceberg (Storage)` -> `Trino` -> `Superset`
*B sung:* `Prometheus` & `Grafana`  gim st.

## 2. Phase 1: Ingestion (D liu tht)
Chng ta s dng th vin `websocket-client` trong Python  kt ni ti:
`wss://stream.binance.com:9443/ws/btcusdt@trade`

D liu th s c dng:
```json
{
  "e": "trade",     // Event type
  "E": 123456789,   // Event time
  "s": "BTCUSDT",   // Symbol
  "p": "65000.00",  // Price
  "q": "0.0100",    // Quantity
  "T": 123456785    // Trade time
}
```

## 3. Phase 2: Flink SQL (Complex Logic)
Bn s vit cc cu lnh Flink SQL  tnh ton:
1. **Minutely Candles:** Gi m, cao, thp, ng trong mi 1 pht.
2. **Anomaly Detection:** Nu `Price_current > Price_avg_last_30s * 1.05` -> y cnh bo vo mt Kafka Topic khc.

## 4. Phase 3: Iceberg Optimization
Hc cch dng:
- `partitioned-by (hour(event_time))`
- `write.format.default = 'parquet'`
- `vacuum` v `snapshot expiration`  dn dp d liu c.

---

## 5. L trnh thc hin chi tit
1. **Bc 1:** Dng Docker Stack (Bao gm c Prometheus/Grafana).
2. **Bc 2:** Chy script `binance_ingestor.py`.
3. **Bc 3:** To Flink Table kt ni Kafka vi Schema ca Binance.
4. **Bc 4:** Thc hin cu lnh SQL "Pht hin bin ng" (Anomaly Detection).
5. **Bc 5:** Theo di qua Grafana Dashboard.
