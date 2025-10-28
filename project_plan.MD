# Danantara Dashboard – Project Plan & Progress

## 🎯 Objective
Build a **professional, multi-industry executive dashboard** that aggregates financial and operational performance from simulated subsidiaries of a holding company—suitable for presentation in an IT leadership role.

## ✅ Completed So Far

### **Phase 1: Environment & Schema**
- Project structure created (`DanantaraDashboard/`)
- PostgreSQL + pgAdmin running via Docker (`db/docker-compose.yml`)
- Core schema deployed:
  - `subsidiaries(id, name, industry, country)`
  - `financials(subsidiary_id, period, revenue, ebitda)`
  - `operational_kpis(subsidiary_id, period, kpi_name, kpi_value, unit)`

### **Phase 2: Data Ingestion (100% Complete)**
All 5 subsidiaries ingested with industry-aligned KPIs:

| Subsidiary              | Script                    | Financials                     | Operational KPIs       |
|-------------------------|---------------------------|--------------------------------|------------------------|
| Danantara Retail        | `ingest_retail.py`        | Daily revenue, EBITDA (10%)    | —                      |
| Danantara Hospitality   | `ingest_hotel.py`         | Daily revenue, EBITDA (25%)    | Occupancy, ADR, RevPAR |
| Danantara Manufacturing | `ingest_manufacturing.py` | Daily revenue, EBITDA (20%)    | Failure rate, OEE proxy|
| Danantara Logistics     | `ingest_logistics.py`     | Daily revenue, EBITDA (15%)    | On-time delivery %     |
| Danantara CPG (SAP)     | `ingest_sap.py`           | Monthly Net Sales, EBITDA proxy| EBITDA margin          |

> ✅ All scripts handle synthetic dates, data cleaning, and subsidiary auto-registration.

### **Phase 3: Transformation Layer (dbt) – Complete**
- dbt project initialized (`dbt/danantara_dwh`)
- **Staging models**: `stg_subsidiaries`, `stg_financials`, `stg_operational_kpis`
- **Mart models**:
  - `consolidated_pnl`: Group P&L by subsidiary, industry, month
  - `group_kpis_by_industry`: Pivoted operational KPIs (wide format)
- **Data tests**: All pass (not null, uniqueness, referential integrity)
- **Documentation**: Auto-generated via `dbt docs` (viewable at `http://localhost:8080`)

## 🚧 In Progress
- **Phase 4: Dashboarding with Metabase**
  - Add Metabase service to `docker-compose.yml`
  - Connect to PostgreSQL
  - Build executive dashboard:
    - Group revenue & EBITDA trend (last 12 months)
    - Subsidiary performance comparison
    - Industry-specific KPI cards (occupancy, on-time %, OEE proxy)

## 📅 Upcoming Phases

### **Phase 4: Dashboarding (Next)**
- [ ] Extend `docker-compose.yml` to include Metabase
- [ ] Pre-configure Metabase connection via env vars
- [ ] Create dashboard JSON export for version control

### **Phase 5 (Optional): Orchestration & Automation**
- [ ] Add Prefect flow to orchestrate ingestion → dbt run
- [ ] Parameterize business assumptions (margins, room capacity)
- [ ] Add data freshness alerts

## 🧭 Design Principles
- **Modular**: One script per subsidiary; one model per business concept
- **Realistic**: Industry-aligned KPIs and financial assumptions
- **Professional**: Full dbt transformation layer with tests & docs
- **Reproducible**: Fully containerized, documented, and version-controlled