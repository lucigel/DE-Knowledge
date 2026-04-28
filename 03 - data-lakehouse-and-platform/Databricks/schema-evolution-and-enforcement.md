Hai ch  hon ton i lp 
Delta lake cho php kim sot cht ch vic schema ca bng c th thay i hay khng. Mc nh Delta khng cho php thm ct mi -- y gi l schema enforecement. Nu mun linh hot hn, bt schema evolution. 
## Schema Enforcement - bo v bng khi d liu sai 
Khi enforcement bt (mc nh). Delta Lake so snh schema ca data ang ghi vo vi schema ca bng. Nu khng khp -> bo li, khng ghi g c 
```python 
# Gi s bng silver.customers c schema:
# id BIGINT, name STRING, email STRING

# Source mi gi thm ct phone_number
new_data = spark.createDataFrame([
    (1, "Minh", "minh@co.com", "0901234567")
], ["id", "name", "email", "phone_number"])

# Ghi vo Delta table  LI NGAY
new_data.write.format("delta") \
    .mode("append") \
    .saveAsTable("silver.customers")

# AnalysisException: A schema mismatch detected when writing to the Delta table
# Table schema: id, name, email
# Data schema:  id, name, email, phone_number   ct tha
```
y l tnh nng bo v -- trnh vic pipeline upstream t nhin thm ct m downstream khng bit gy li im lng. 
## Schema Evolution - T ng cp nht schema 
khi mun bng t ng thm ct mi t source, bt ==***mergeSchema***==
```python 
# Ghi vi mergeSchema=True  Delta t thm ct phone_number vo schema bng
new_data.write.format("delta") \
    .mode("append") \
    .option("mergeSchema", "true") \     #  bt evolution
    .saveAsTable("silver.customers")

# Kt qu: bng gi c schema mi
# id BIGINT, name STRING, email STRING, phone_number STRING
# Cc record c khng c phone_number  t ng in NULL
```
Trong SQL dng ==SET TBLPROPERTIES==
Ch : khng phi mi thay i u c chp nhn d c bt evolution 
```python 
#  C PHP vi mergeSchema=true
# - Thm ct mi
# - Thay i nullable: NOT NULL  nullable
# - overWriteSchema = True nguye him, xa ton b data c 

#  KHNG C PHP d bt evolution  phi dng OVERWRITE
# - i kiu d liu: STRING  INT
# - Xa ct
# - i tn ct (tr khi bt column mapping)

# Mun i kiu d liu  phi overwrite ton b
new_data.write.format("delta") \
    .mode("overwrite") \
    .option("overwriteSchema", "true") \ #  ghi  c schema
    .saveAsTable("silver.customers")
# NGUY HIM: xa ht data c v thay schema mi hon ton
```

