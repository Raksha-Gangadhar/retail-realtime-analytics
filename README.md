# Retail Real‑Time Forecast & Analytics

End‑to‑end retail analytics project that simulates real‑time sales transactions, ingests them via an API into SQLite, and exposes an interactive Power BI dashboard for exploration and drill‑down.

## Project goals

- Simulate **real‑time retail transactions** from historical Kaggle data.
- Ingest events through a **FastAPI** endpoint into a **SQLite** database.
- Maintain a **snapshot CSV** for BI tools.
- Build a **Power BI dashboard** with time‑series trends, filters, and drill‑through into transaction‑level detail.

---

## Architecture

- **Data source**  
  - Kaggle Online Retail dataset (pre‑processed into `data/retail.db` SQLite file).
- **Backend (Python)**  
  - `src/ingestion/app.py`  
    - FastAPI application exposing:
      - `GET /health` – simple health check.
      - `POST /events` – ingests one transaction at a time into `raw_transactions`.
  - `src/producer/replay_from_sqlite.py`  
    - Reads historical rows from `raw_transactions` and **replays** them as HTTP POST requests to `/events` to simulate a live stream.
  - `src/models/export_latest_to_csv.py`  
    - Reads current data from `raw_transactions` and writes a snapshot to `data/powerbi_snapshot.csv` for Power BI.
- **Database**  
  - SQLite file `data/retail.db` with a main table `raw_transactions`.
- **Analytics / BI**  
  - Power BI Desktop report (`.pbix`) built on `powerbi_snapshot.csv`:
    - Page 1: time‑series overview.
    - Page 2: drill‑through detail by store and SKU.

You can describe this as a small “real‑time analytics” system where events flow from producer → API → SQLite → CSV snapshot → Power BI.

---

## Tech stack

- **Python 3.12**
- **FastAPI** + **Uvicorn**
- **SQLite3**
- **Pandas**
- **Requests**
- **Power BI Desktop**

---

## Repository structure

```
.
├── data/
│   ├── retail.db              # SQLite DB with raw_transactions
│   └── powerbi_snapshot.csv   # Export used by Power BI (generated)
├── src/
│   ├── ingestion/
│   │   └── app.py             # FastAPI ingestion service
│   ├── producer/
│   │   └── replay_from_sqlite.py  # Replays transactions as events
│   └── models/
│       └── export_latest_to_csv.py # Exports snapshot CSV for Power BI
├── reports/
│   └── retail_realtime.pbix   # Power BI report (optional, if you commit it)
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Clone and install dependencies

```
git clone https://github.com/Raksha-Gangadhar/retail-realtime-analytics.git
cd retail-realtime-analytics

python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

Make sure `data/retail.db` exists in the `data/` folder.

### 2. Run the ingestion API

```
uvicorn src.ingestion.app:app --reload
```

- The app runs on `http://127.0.0.1:8000`.
- Health check: open `http://127.0.0.1:8000/health` in a browser; it should return status `"ok"`.

### 3. Replay events (simulate real‑time)

In a second terminal:

```
cd <your-repo>
python src/producer/replay_from_sqlite.py
```

This script:

- Reads transactions from `raw_transactions`.
- Sends them one by one to `POST /events`.
- Prints `Status: 200 {"status": "inserted", "txn_id": ...}` for each event.

You can change the limit or sleep time inside the script to control speed.

### 4. Export snapshot for Power BI

After running the replay (or whenever you want a fresh snapshot):

```
python src/models/export_latest_to_csv.py
```

This generates or overwrites:

```
data/powerbi_snapshot.csv
```

containing the current contents of `raw_transactions`.

---

## Power BI dashboard

1. Open **Power BI Desktop** and create a new report.
2. **Get data → Text/CSV** and select `data/powerbi_snapshot.csv`.
3. Click **Load**.

### Page 1 – Overview

- Add a **line chart**:
  - X‑axis: `txn_ts` (date hierarchy or continuous).
  - Values: `qty` (aggregation: Sum).
- Add **slicers**:
  - Slicer 1: `store_id`.
  - Slicer 2: `sku_id`.
  - Optional: date slicer on `txn_ts` (Between).
- Optionally add KPI cards for:
  - Total quantity (`SUM(qty)`).
  - Total revenue (`SUM(qty * price)` – either precomputed or as a measure).

### Page 2 – Drilldown

1. Create a new page named **Drilldown**.
2. With the page background selected, in the **Drill through** bucket add:
   - `store_id`
   - `sku_id`
3. Add a **table** visual with:
   - `txn_ts`, `store_id`, `sku_id`, `qty`, `price`, `currency`, `customer_id`.
4. On Page 1, add a **table visual** listing `store_id`, `sku_id`, and `qty`.
5. Right‑click a row in that table → **Drill through → Drilldown** to see detailed transactions for that combination.

---

## How to run the full demo

When you present this project:

1. **Start API**

   ```
   uvicorn src.ingestion.app:app --reload
   ```

2. **Start replay**

   ```
   python src/producer/replay_from_sqlite.py
   ```

3. **Export fresh snapshot**

   ```
   python src/models/export_latest_to_csv.py
   ```

4. **Refresh Power BI**

   - Open the `.pbix` report built on `powerbi_snapshot.csv`.
   - Click **Refresh** to pull in the latest data.

Explain that historical data is replayed as real‑time events into the database, then surfaced through a dashboard with filters and drill‑through.

---

## Possible extensions (future work)

- Add basic **forecasting** (e.g., Prophet or ARIMA) on top of aggregated daily sales.
- Add a **Dockerfile** and `docker-compose.yml` to run API + replay easily.
- Schedule the export script and dashboard refresh for near‑real‑time behavior.
- Deploy the API to a cloud service (Render, Azure, etc.) and host the report online.

---