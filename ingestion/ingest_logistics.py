# ingestion/ingest_logistics.py
import pandas as pd
from sqlalchemy import create_engine, text
from config import DB_CONFIG
import numpy as np
from datetime import datetime, timedelta

# Database connection
engine_url = f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
engine = create_engine(engine_url)

# Step 1: Register subsidiary
subsidiary_name = "Danantara Logistics"
with engine.connect() as conn:
    result = conn.execute(
        text("SELECT id FROM subsidiaries WHERE name = :name"),
        {"name": subsidiary_name}
    ).fetchone()
    
    if not result:
        conn.execute(
            text("INSERT INTO subsidiaries (name, industry, country) VALUES (:name, :industry, :country)"),
            {"name": subsidiary_name, "industry": "logistics", "country": "ID"}
        )
        conn.commit()
        result = conn.execute(
            text("SELECT id FROM subsidiaries WHERE name = :name"),
            {"name": subsidiary_name}
        ).fetchone()
    subsidiary_id = result[0]

# Step 2: Load data
df = pd.read_csv("data/raw/logistics/Train.csv")

# Validate expected column
if "Reached.on.Time_Y.N" not in df.columns:
    raise ValueError("Expected column 'Reached.on.Time_Y.N' not found in Train.csv")

# Step 3: Assign synthetic dates (last 60 days)
num_records = len(df)
start_date = datetime.today() - timedelta(days=59)
date_range = pd.date_range(start=start_date, periods=60, freq='D')
df["date"] = np.random.choice(date_range, size=num_records)

# Step 4: Group by date and compute on-time rate
daily_summary = df.groupby(df["date"].dt.date).agg(
    total_shipments=("Reached.on.Time_Y.N", "count"),
    late_shipments=("Reached.on.Time_Y.N", "sum")
).reset_index()

daily_summary.rename(columns={"date": "period"}, inplace=True)
daily_summary["period"] = pd.to_datetime(daily_summary["period"])

# On-time % = (1 - late_ratio) * 100
daily_summary["on_time_delivery_pct"] = (
    (1 - daily_summary["late_shipments"] / daily_summary["total_shipments"]) * 100
)

# Step 5: Insert into financials
# Estimate revenue: $20 per shipment, 15% EBITDA margin
daily_summary["revenue"] = daily_summary["total_shipments"] * 20
daily_summary["ebitda"] = daily_summary["revenue"] * 0.15

financials = daily_summary[["period", "revenue", "ebitda"]].copy()
financials["subsidiary_id"] = subsidiary_id
financials = financials[["subsidiary_id", "period", "revenue", "ebitda"]]
financials.to_sql("financials", engine, if_exists="append", index=False, method="multi")

# Step 6: Insert operational KPIs
kpi_rows = []
for _, row in daily_summary.iterrows():
    kpi_rows.append({
        "subsidiary_id": subsidiary_id,
        "period": row["period"],
        "kpi_name": "on_time_delivery_pct",
        "kpi_value": row["on_time_delivery_pct"],
        "unit": "%"
    })

kpi_df = pd.DataFrame(kpi_rows)
kpi_df.to_sql("operational_kpis", engine, if_exists="append", index=False, method="multi")

print(f"✅ Loaded logistics  {len(daily_summary)} daily records")