# ingestion/ingest_sap.py
import pandas as pd
from sqlalchemy import create_engine, text
from config import DB_CONFIG

engine_url = f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
engine = create_engine(engine_url)

# Step 1: Register subsidiary
subsidiary_name = "Danantara CPG (SAP)"
with engine.connect() as conn:
    result = conn.execute(
        text("SELECT id FROM subsidiaries WHERE name = :name"),
        {"name": subsidiary_name}
    ).fetchone()
    if not result:
        conn.execute(
            text("INSERT INTO subsidiaries (name, industry, country) VALUES (:name, :industry, :country)"),
            {"name": subsidiary_name, "industry": "retail_cpg", "country": "ID"}
        )
        conn.commit()
        result = conn.execute(
            text("SELECT id FROM subsidiaries WHERE name = :name"),
            {"name": subsidiary_name}
        ).fetchone()
    subsidiary_id = result[0]

# Step 2: Load data
df = pd.read_excel(
    "data/raw/sap_example/SAP Extract Report.xlsx",
    sheet_name="SAP Data Extract"
)

# Clean column names
df.columns = df.columns.str.strip()

# Validate presence of key columns
required_cols = ["Year", "Month", "Net Sales", "Cost of Goods Sold", "Distribution", "Warehousing"]
for col in required_cols:
    if col not in df.columns:
        raise ValueError(f"Missing column: '{col}'. Available: {list(df.columns)}")

# 🔧 CRITICAL: Drop rows where Year or Month is NaN
df = df.dropna(subset=["Year", "Month"])

# Convert to int (now safe)
df["Year"] = df["Year"].astype(int)
df["Month"] = df["Month"].astype(int)

# Ensure Month is between 1–12 (optional safety)
df = df[(df["Month"] >= 1) & (df["Month"] <= 12)]

# Build period
df["period"] = pd.to_datetime(
    df["Year"].astype(str) + "-" +
    df["Month"].astype(str).str.zfill(2) + "-01"
)

# Aggregate
monthly = df.groupby("period").agg(
    revenue=("Net Sales", "sum"),
    cogs=("Cost of Goods Sold", "sum"),
    distribution=("Distribution", "sum"),
    warehousing=("Warehousing", "sum")
).reset_index()

monthly["ebitda"] = (
    monthly["revenue"] +
    monthly["cogs"] +
    monthly["distribution"] +
    monthly["warehousing"]
)

# Insert financials
financials = monthly[["period", "revenue", "ebitda"]].copy()
financials["subsidiary_id"] = subsidiary_id
financials = financials[["subsidiary_id", "period", "revenue", "ebitda"]]
financials.to_sql("financials", engine, if_exists="append", index=False, method="multi")

# Insert EBITDA margin KPI
kpi_rows = []
for _, row in monthly.iterrows():
    margin = (row["ebitda"] / row["revenue"] * 100) if row["revenue"] != 0 else 0
    kpi_rows.append({
        "subsidiary_id": subsidiary_id,
        "period": row["period"],
        "kpi_name": "ebitda_margin",
        "kpi_value": margin,
        "unit": "%"
    })

if kpi_rows:
    kpi_df = pd.DataFrame(kpi_rows)
    kpi_df.to_sql("operational_kpis", engine, if_exists="append", index=False, method="multi")

print(f"✅ Loaded SAP  {len(monthly)} monthly records from {monthly['period'].min()} to {monthly['period'].max()}")