# L trnh thc hin d n vi k lut Git

> [!TIP]
> Mi d n hy to mt Repository ring trn Github. Lm theo trnh t cc nhnh di y.

---

##  D n 11: E-commerce Pipeline
1. **Branch:** `feat/infra-setup`
   - **Commit:** `feat: thm docker-compose cha postgres, kafka, debezium`
2. **Branch:** `feat/data-generator`
   - **Commit:** `feat: to bng orders v script python generator`
3. **Branch:** `feat/cdc-config`
   - **Commit:** `feat: cu hnh debezium connector  bt s kin t postgres`
4. **Branch:** `feat/flink-processing`
   - **Commit:** `feat: vit flink sql y d liu t kafka vo iceberg`
5. **Branch:** `docs/final-readme`
   - **Commit:** `docs: hon thin hng dn chy d n v s  kin trc`

---

##  D n 12: Crypto Analytics
1. **Branch:** `feat/monitoring-stack`
   - **Commit:** `feat: b sung prometheus v grafana vo docker-compose`
2. **Branch:** `feat/binance-ingestion`
   - **Commit:** `feat: vit script kt ni websocket binance v y vo kafka`
3. **Branch:** `feat/flink-streaming-logic`
   - **Commit:** `feat: trin khai windowing tnh OHLC v pht hin bin ng gi`
4. **Branch:** `feat/storage-optimization`
   - **Commit:** `refactor: cu hnh partitioning v compaction cho iceberg`
5. **Branch:** `docs/dashboard-guide`
   - **Commit:** `docs: hng dn setup dashboard grafana`

---

##  D n 13: Cloud Ad-Tech
1. **Branch:** `feat/terraform-base`
   - **Commit:** `feat: khi to terraform  to S3 v Kinesis trn AWS`
2. **Branch:** `feat/kinesis-producer`
   - **Commit:** `feat: trin khai script y d liu bidding vo kinesis`
3. **Branch:** `feat/managed-flink-app`
   - **Commit:** `feat: vit ng dng flink tch hp gi lambda  check fraud`
4. **Branch:** `feat/governance-setup`
   - **Commit:** `feat: cu hnh aws glue schema registry`
5. **Branch:** `feat/finops-optimization`
   - **Commit:** `chore: cu hnh s3 lifecycle v iceberg compaction jobs`

---

##  Quy trnh chun mi khi bt u mt Branch mi:
1. `git checkout main` (Quay v nhnh chnh)
2. `git pull origin main` (Cp nht code mi nht)
3. `git checkout -b <tn-nhnh-mi>` (To nhnh lm vic mi)
4. Lm vic...
5. `git add .`
6. `git commit -m "..."`
7. `git push origin <tn-nhnh-mi>`
8. Ln Github to **Pull Request** v **Merge**.
