# ingestion/ingest_hotel.py
import pandas as pd
from sqlalchemy import create_engine, text
from config import DB_CONFIG
import calendar

# Database connection
engine_url = f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
engine = create_engine(engine_url)

# Step 1: Insert subsidiary (one per hotel type)
hotel_types = ["Resort Hotel", "City Hotel"]
subsidiary_ids = {}

with engine.connect() as conn:
    for hotel_type in hotel_types:
        name = f"Danantara {hotel_type}"
        result = conn.execute(
            text("SELECT id FROM subsidiaries WHERE name = :name"),
            {"name": name}
        ).fetchone()
        
        if not result:
            conn.execute(
                text("INSERT INTO subsidiaries (name, industry, country) VALUES (:name, :industry, :country)"),
                {"name": name, "industry": "hospitality", "country": "ID"}
            )
            conn.commit()
            result = conn.execute(
                text("SELECT id FROM subsidiaries WHERE name = :name"),
                {"name": name}
            ).fetchone()
        subsidiary_ids[hotel_type] = result[0]

# Step 2: Load and transform data
df = pd.read_csv("data/raw/hospitality/hotel_bookings.csv")

# Filter out canceled bookings
df = df[df["is_canceled"] == 0].copy()

# Convert month names to numbers (e.g., "July" → 7)
month_to_num = {name: idx for idx, name in enumerate(calendar.month_name) if name}
df["arrival_date_month_num"] = df["arrival_date_month"].map(month_to_num)

# Validate that all months were mapped (optional but safe)
if df["arrival_date_month_num"].isnull().any():
    unmapped = df[df["arrival_date_month_num"].isnull()]["arrival_date_month"].unique()
    raise ValueError(f"Unmapped month names found: {unmapped}")

# Reconstruct full arrival date
df["arrival_date"] = pd.to_datetime(
    df[["arrival_date_year", "arrival_date_month_num", "arrival_date_day_of_month"]]
    .rename(columns={
        "arrival_date_year": "year",
        "arrival_date_month_num": "month",
        "arrival_date_day_of_month": "day"
    })
)

# Total nights stayed
df["total_nights"] = df["stays_in_weekend_nights"] + df["stays_in_week_nights"]
df = df[df["total_nights"] > 0]  # avoid zero-length stays

# Explode each booking into daily rows (one per night stayed)
daily_records = []
for _, row in df.iterrows():
    for i in range(int(row["total_nights"])):
        stay_date = row["arrival_date"] + pd.Timedelta(days=i)
        daily_records.append({
            "subsidiary_id": subsidiary_ids[row["hotel"]],
            "stay_date": stay_date.date(),
            "adr": row["adr"]
        })

daily_df = pd.DataFrame(daily_records)

# Step 3: Aggregate by date and hotel
# Occupancy: count of rooms occupied per day
occupancy = daily_df.groupby(["subsidiary_id", "stay_date"]).size().reset_index(name="occupied_rooms")

# Revenue: sum of ADR per day (each row = 1 room-night)
revenue = daily_df.groupby(["subsidiary_id", "stay_date"])["adr"].sum().reset_index(name="revenue")

# Merge
summary = pd.merge(occupancy, revenue, on=["subsidiary_id", "stay_date"])

# Assume fixed room capacity per hotel (for occupancy %)
ROOM_CAPACITY = {
    subsidiary_ids["Resort Hotel"]: 200,
    subsidiary_ids["City Hotel"]: 150
}

def calc_occupancy_rate(row):
    cap = ROOM_CAPACITY.get(row["subsidiary_id"], 100)
    return min(row["occupied_rooms"] / cap, 1.0)  # cap at 100%

summary["occupancy_rate"] = summary.apply(calc_occupancy_rate, axis=1)
summary["revpar"] = summary["revenue"] / summary["occupied_rooms"].replace(0, 1)  # avoid div/0

# Step 4: Insert into financials
financials = summary.rename(columns={"stay_date": "period"})[["subsidiary_id", "period", "revenue"]]
# Estimate EBITDA as 25% of revenue (typical for hotels)
financials["ebitda"] = financials["revenue"] * 0.25
financials.to_sql("financials", engine, if_exists="append", index=False, method="multi")

# Step 5: Insert operational KPIs
kpi_rows = []
for _, row in summary.iterrows():
    occupied = row["occupied_rooms"]
    adr_val = row["revenue"] / occupied if occupied > 0 else 0
    kpi_rows.extend([
        {
            "subsidiary_id": row["subsidiary_id"],
            "period": row["stay_date"],
            "kpi_name": "occupancy_rate",
            "kpi_value": row["occupancy_rate"],
            "unit": "%"
        },
        {
            "subsidiary_id": row["subsidiary_id"],
            "period": row["stay_date"],
            "kpi_name": "adr",
            "kpi_value": adr_val,
            "unit": "USD"
        },
        {
            "subsidiary_id": row["subsidiary_id"],
            "period": row["stay_date"],
            "kpi_name": "revpar",
            "kpi_value": row["revpar"],
            "unit": "USD"
        }
    ])

kpi_df = pd.DataFrame(kpi_rows)
kpi_df.to_sql("operational_kpis", engine, if_exists="append", index=False, method="multi")

print(f"✅ Loaded hospitality data: {len(summary)} daily records across 2 hotels")