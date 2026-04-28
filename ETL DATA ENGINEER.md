![[Pasted image 20260413135807.png]]

[1] Ngun d liu l streaming 
- S dng **Kafka Consumers, Spark Structured Streaming**  ingestion d liu, 
- **Pydantic**  validate schema 
[2] Ngun d liu l JDBC 
- S dng **Pandas** hoc l **SQLALchemy**  load d liu s c cc kch bn sau 
	- Full Load: load full d liu 
	- Incremental Load: ch load d liu mi / thay i theo watermark hoc timestamp
	- CDC (Change Data Capture): Bt s kin INSERT / UPDATE / DELETE t database 
- Pydantic  validate schema 
[3] Ngun d liu l File-based
- Pyarrow  c / ghi cc nh dng file Parquet, JSON, CSV  
- Pydantic cho schema enforce 
[4] Ngun d liu l API 
- concurrent callss  tng tc  thu nhp
- pagination  x l d liu phn trnag 
- pydantic parse response

V bn cht Validate schema v Schema enforce u m bo d liu ng cu trc v kiu d liu mong mun tuyen nhin chng thng dng trong cc ng cnh khc nhau 
- Validate schema thng dng theo ngha kim tra u vo: d liu n t bn ngoi (nu d liu sai th reject hoc raise error)
- Schema Enforce thng dng theo ngha p kiu p t cu trc: d liu  i vo h thng cn m bo ng format trc khi ghi xung 