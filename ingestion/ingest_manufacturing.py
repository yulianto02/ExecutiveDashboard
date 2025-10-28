# ingestion/ingest_manufacturing.py
import pandas as pd
from sqlalchemy import create_engine, text
from config import DB_CONFIG
import numpy as np
from datetime import datetime, timedelta

# Database connection
engine_url = f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
engine = create_engine(engine_url)

# Step 1: Register subsidiary
subsidiary_name = "Danantara Manufacturing"
with engine.connect() as conn:
    result = conn.execute(
        text("SELECT id FROM subsidiaries WHERE name = :name"),
        {"name": subsidiary_name}
    ).fetchone()
    
    if not result:
        conn.execute(
            text("INSERT INTO subsidiaries (name, industry, country) VALUES (:name, :industry, :country)"),
            {"name": subsidiary_name, "industry": "manufacturing", "country": "ID"}
        )
        conn.commit()
        result = conn.execute(
            text("SELECT id FROM subsidiaries WHERE name = :name"),
            {"name": subsidiary_name}
        ).fetchone()
    subsidiary_id = result[0]

# Step 2: Load data
df = pd.read_csv("data/raw/manufacturing/predictive_maintenance.csv")

# Ensure 'Target' column exists (1 = failure, 0 = no failure)
if "Target" not in df.columns:
    raise ValueError("Expected 'Target' column in predictive_maintenance.csv")

# Step 3: Assign synthetic dates (distribute over last 90 days)
num_records = len(df)
start_date = datetime.today() - timedelta(days=89)  # 90-day window
date_range = pd.date_range(start=start_date, periods=90, freq='D')
df["date"] = np.random.choice(date_range, size=num_records)

# Step 4: Group by date
daily_summary = df.groupby(df["date"].dt.date).agg(
    total_units=("Target", "count"),
    failed_units=("Target", "sum")
).reset_index()

daily_summary.rename(columns={"date": "period"}, inplace=True)
daily_summary["period"] = pd.to_datetime(daily_summary["period"])

# Compute KPIs
daily_summary["failure_rate"] = (daily_summary["failed_units"] / daily_summary["total_units"]) * 1000  # per 1k units
daily_summary["downtime_ratio"] = daily_summary["failed_units"] / daily_summary["total_units"]
daily_summary["oee_proxy"] = 1.0 - daily_summary["downtime_ratio"]

# Step 5: Insert into financials
# Assume $100 revenue per unit, 20% EBITDA margin
daily_summary["revenue"] = daily_summary["total_units"] * 100
daily_summary["ebitda"] = daily_summary["revenue"] * 0.20

financials = daily_summary[["period", "revenue", "ebitda"]].copy()
financials["subsidiary_id"] = subsidiary_id
financials = financials[["subsidiary_id", "period", "revenue", "ebitda"]]
financials.to_sql("financials", engine, if_exists="append", index=False, method="multi")

# Step 6: Insert operational KPIs
kpi_rows = []
for _, row in daily_summary.iterrows():
    kpi_rows.extend([
        {
            "subsidiary_id": subsidiary_id,
            "period": row["period"],
            "kpi_name": "failure_rate",
            "kpi_value": row["failure_rate"],
            "unit": "failures_per_1k"
        },
        {
            "subsidiary_id": subsidiary_id,
            "period": row["period"],
            "kpi_name": "downtime_ratio",
            "kpi_value": row["downtime_ratio"],
            "unit": "ratio"
        },
        {
            "subsidiary_id": subsidiary_id,
            "period": row["period"],
            "kpi_name": "oee_proxy",
            "kpi_value": row["oee_proxy"],
            "unit": "ratio"
        }
    ])

kpi_df = pd.DataFrame(kpi_rows)
kpi_df.to_sql("operational_kpis", engine, if_exists="append", index=False, method="multi")

print(f"✅ Loaded manufacturing data: {len(daily_summary)} daily records")