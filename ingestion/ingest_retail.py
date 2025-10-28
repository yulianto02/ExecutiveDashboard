# ingestion/ingest_retail.py
import pandas as pd
from sqlalchemy import create_engine, text
from config import DB_CONFIG

# Database connection
engine_url = f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
engine = create_engine(engine_url)

# Step 1: Insert subsidiary (if not exists)
subsidiary_name = "Danantara Retail"
with engine.connect() as conn:
    result = conn.execute(
        text("SELECT id FROM subsidiaries WHERE name = :name"),
        {"name": subsidiary_name}
    ).fetchone()
    
    if not result:
        conn.execute(
            text("INSERT INTO subsidiaries (name, industry, country) VALUES (:name, :industry, :country)"),
            {"name": subsidiary_name, "industry": "retail", "country": "ID"}
        )
        conn.commit()
        result = conn.execute(
            text("SELECT id FROM subsidiaries WHERE name = :name"),
            {"name": subsidiary_name}
        ).fetchone()
    subsidiary_id = result[0]

# Step 2: Load and transform data — FIX DATE PARSING HERE
sales_df = pd.read_csv(
    "data/raw/retail/sales data-set.csv",
    parse_dates=["Date"],
    dayfirst=True  # 👈 THIS IS CRITICAL: tells pandas dates are DD/MM/YYYY
)

# Optional: verify a few dates
print("Sample parsed dates:")
print(sales_df["Date"].head())

# Aggregate daily revenue (example)
daily_sales = sales_df.groupby("Date").agg(
    revenue=("Weekly_Sales", "sum")
).reset_index()

# Add EBITDA estimate (e.g., 10% margin)
daily_sales["ebitda"] = daily_sales["revenue"] * 0.10

# Prepare for financials table
financials = daily_sales.rename(columns={"Date": "period"})
financials["subsidiary_id"] = subsidiary_id

# Ensure 'period' is a proper date (not string)
financials["period"] = pd.to_datetime(financials["period"]).dt.date

# Insert into financials
financials[["subsidiary_id", "period", "revenue", "ebitda"]].to_sql(
    "financials", engine, if_exists="append", index=False, method="multi"
)

print(f"✅ Loaded {len(financials)} retail financial records for subsidiary ID {subsidiary_id}")