# Streaming Crypto Data with CDC (Binance → Postgres → Cassandra)

This is a **learning project** demonstrating how to use **Change Data Capture (CDC)** with Debezium and Kafka to stream data from PostgreSQL into Cassandra.

---

## 🛠 Tools Used

- **Python** — pulls crypto data from Binance API and inserts into PostgreSQL
  
- **PostgreSQL** — stores raw crypto data from the Python script
  
- **Debezium + Kafka + Zookeeper** — captures changes from Postgres (via WAL) and streams them into Kafka topics
  
- **Cassandra** — sink database that receives and stores streamed data
  
- **pgAdmin** — web UI to inspect Postgres
  
- **Kafka UI** — web UI to inspect Kafka topics and consumers
  
- **Docker Compose** — container orchestration for the full stack
  

---

## ⚙️ How It Works

1. A Python script fetches crypto symbol data from the Binance API.
  
2. The script writes this data into a **PostgreSQL** table (`staging`).
  
3. **Debezium** listens for changes in PostgreSQL and publishes CDC events to a Kafka topic.
  
4. The **Cassandra Sink Connector** consumes messages from Kafka and inserts them into a Cassandra table.
  
5. You can then explore the pipeline via pgAdmin, Kafka UI, and Cassandra shell.
  

---

## 🚀 How to Run

### 1. Start the stack

```bash
docker compose up -d
```

### 2. Register the connectors

```bash
# postgres connector
curl -X POST -H "Content-Type: application/json" \
  --data @src/postgres-staging-connector.json \
  http://localhost:8083/connectors

# cassandra sink connector
curl -X POST -H "Content-Type: application/json" \
  --data @src/cassandra-staging-connector.json \
  http://localhost:8083/connectors
```

### 3. Setup Cassandra schema

Run the `.cql` script to create keyspace and table:

```bash
docker exec -i crypto_cassandra cqlsh < db_scripts/trial.cql
```

### 4. Run the Python script

```bash
docker compose run app uv run src/crypto.py
```

### 5. Explore the pipeline

- **pgAdmin** → [http://localhost:8080](http://localhost:8080)
  
  - Login with: `admin@gmail.com` / `AdminPass`
    
- **Kafka UI** → [http://localhost:8081](http://localhost:8081)
  
  - Inspect topics (`pg_crypto.public.staging`) and consumers (`cassandra-sink`)
    
- **Cassandra shell** → open interactive CLI:
  
  - ```bash
    docker exec -it crypto_cassandra cqlsh
    
    USE crypto;
    SELECT * FROM staging LIMIT 10;
    ```