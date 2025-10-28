# Danantara Holding Company Executive Dashboard

This project simulates a **centralized executive dashboard** for a holding company with multiple subsidiaries across diverse industries. It aggregates **financial** and **operational KPIs** from simulated subsidiary data into a single PostgreSQL data warehouse, then visualizes them via a professional BI tool.

## 🎯 Purpose
- Demonstrate enterprise-grade data architecture for an IT Head role
- Simulate real-world multi-industry reporting (retail, hospitality, manufacturing, logistics, SAP finance)
- Build a scalable, containerized prototype using open-source tools

## 🗃️ Data Sources (Kaggle)
- **Retail**: Weekly sales, stores, features → revenue, EBITDA  
  https://www.kaggle.com/datasets/manjeetsingh/retaildataset  
- **Hospitality**: Hotel bookings → occupancy rate, ADR, RevPAR  
  https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand  
- **Manufacturing**: Predictive maintenance → equipment downtime, OEE proxy  
  https://www.kaggle.com/datasets/shivamb/machine-predictive-maintenance-classification  
- **Logistics**: Customer delivery records → on-time delivery %  
  https://www.kaggle.com/datasets/prachi13/customer-analytics  
- **SAP**: Sample P&L extract (CPG) → standardized financials  
  https://www.kaggle.com/datasets/aleckszhukovsky/sap-data-example-project  

## 🛠️ Tech Stack
- **Database**: PostgreSQL (Docker)
- **Ingestion**: Python (pandas, SQLAlchemy) — one script per subsidiary
- **Transformation**: dbt (data build tool) — staging + marts with tests & docs
- **Orchestration**: Manual (extensible to Prefect/Airflow)
- **BI / Dashboard**: Metabase (Docker) — *to be added*
- **Infrastructure**: Docker Compose
- **IDE**: Cursor (AI-assisted development)

## 📂 Project Structure
DanantaraDashboard
├── READMEold.md
├── dashboard_env (Truncated)
├── data
│   └── raw
│       ├── hospitality
│       │   └── hotel_bookings.csv
│       ├── logistics
│       │   └── Train.csv
│       ├── manufacturing
│       │   └── predictive_maintenance.csv
│       ├── retail
│       │   ├── Features data set.csv
│       │   ├── sales data-set.csv
│       │   └── stores data-set.csv
│       └── sap_example
│           ├── SAP Extract Report.xlsx
│           └── ~$SAP Extract Report.xlsx
├── db
│   ├── docker-compose.yml
│   └── init
│       └── 01_schema.sql
├── dbt
│   ├── danantara_dwh
│   │   ├── README.md
│   │   ├── analyses
│   │   ├── dbt_project.yml
│   │   ├── logs
│   │   │   └── dbt.log
│   │   ├── macros
│   │   ├── models
│   │   │   ├── marts
│   │   │   │   ├── finance
│   │   │   │   │   └── consolidated_pnl.sql
│   │   │   │   └── operations
│   │   │   │       └── group_kpis_by_industry.sql
│   │   │   ├── schema.yml
│   │   │   └── staging
│   │   │       ├── stg_financials.sql
│   │   │       ├── stg_operational_kpis.sql
│   │   │       └── stg_subsidiaries.sql
│   │   ├── profiles.yml
│   │   ├── seeds
│   │   ├── snapshots
│   │   ├── target
│   │   │   ├── catalog.json
│   │   │   ├── compiled
│   │   │   │   └── danantara_dwh
│   │   │   │       └── models
│   │   │   │           ├── example
│   │   │   │           │   ├── my_first_dbt_model.sql
│   │   │   │           │   ├── my_second_dbt_model.sql
│   │   │   │           │   └── schema.yml
│   │   │   │           │       ├── not_null_my_first_dbt_model_id.sql
│   │   │   │           │       ├── not_null_my_second_dbt_model_id.sql
│   │   │   │           │       ├── unique_my_first_dbt_model_id.sql
│   │   │   │           │       └── unique_my_second_dbt_model_id.sql
│   │   │   │           ├── marts
│   │   │   │           │   ├── finance
│   │   │   │           │   │   └── consolidated_pnl.sql
│   │   │   │           │   └── operations
│   │   │   │           │       └── group_kpis_by_industry.sql
│   │   │   │           ├── schema.yml
│   │   │   │           │   ├── not_null_stg_financials_period.sql
│   │   │   │           │   ├── not_null_stg_financials_revenue.sql
│   │   │   │           │   ├── not_null_stg_financials_subsidiary_id.sql
│   │   │   │           │   ├── not_null_stg_operational_kpis_kpi_value.sql
│   │   │   │           │   ├── not_null_stg_operational_kpis_period.sql
│   │   │   │           │   ├── not_null_stg_operational_kpis_subsidiary_id.sql
│   │   │   │           │   ├── not_null_stg_subsidiaries_id.sql
│   │   │   │           │   ├── relationships_stg_financials_8f6d04d6376a3db4fa857c9b4a04d92a.sql
│   │   │   │           │   ├── relationships_stg_financials_revenue__id__ref_stg_subsidiaries_.sql
│   │   │   │           │   ├── relationships_stg_operational__b36a1af36e9a0020f5e10aaf7a1b1416.sql
│   │   │   │           │   └── unique_stg_subsidiaries_id.sql
│   │   │   │           └── staging
│   │   │   │               ├── stg_financials.sql
│   │   │   │               ├── stg_operational_kpis.sql
│   │   │   │               └── stg_subsidiaries.sql
│   │   │   ├── graph.gpickle
│   │   │   ├── graph_summary.json
│   │   │   ├── index.html
│   │   │   ├── manifest.json
│   │   │   ├── partial_parse.msgpack
│   │   │   ├── run
│   │   │   │   └── danantara_dwh
│   │   │   │       └── models
│   │   │   │           ├── marts
│   │   │   │           │   ├── finance
│   │   │   │           │   │   └── consolidated_pnl.sql
│   │   │   │           │   └── operations
│   │   │   │           │       └── group_kpis_by_industry.sql
│   │   │   │           ├── schema.yml
│   │   │   │           │   ├── not_null_stg_financials_period.sql
│   │   │   │           │   ├── not_null_stg_financials_revenue.sql
│   │   │   │           │   ├── not_null_stg_financials_subsidiary_id.sql
│   │   │   │           │   ├── not_null_stg_operational_kpis_kpi_value.sql
│   │   │   │           │   ├── not_null_stg_operational_kpis_period.sql
│   │   │   │           │   ├── not_null_stg_operational_kpis_subsidiary_id.sql
│   │   │   │           │   ├── not_null_stg_subsidiaries_id.sql
│   │   │   │           │   ├── relationships_stg_financials_8f6d04d6376a3db4fa857c9b4a04d92a.sql
│   │   │   │           │   ├── relationships_stg_financials_revenue__id__ref_stg_subsidiaries_.sql
│   │   │   │           │   ├── relationships_stg_operational__b36a1af36e9a0020f5e10aaf7a1b1416.sql
│   │   │   │           │   └── unique_stg_subsidiaries_id.sql
│   │   │   │           └── staging
│   │   │   │               ├── stg_financials.sql
│   │   │   │               ├── stg_operational_kpis.sql
│   │   │   │               └── stg_subsidiaries.sql
│   │   │   ├── run_results.json
│   │   │   └── semantic_manifest.json
│   │   └── tests
│   ├── logs
│   │   └── dbt.log
│   └── models
│       ├── schema.yml
│       └── staging
│           └── stg_financials.sql
├── ingestion
│   ├── __pycache__
│   │   └── config.cpython-311.pyc
│   ├── config.py
│   ├── ingest_hotel.py
│   ├── ingest_logistics.py
│   ├── ingest_manufacturing.py
│   ├── ingest_retail.py
│   └── ingest_sap.py
├── project_plan.MD
├── project_plan_old.MD
├── prompt.txt
├── readme.MD
└── requirements.txt

## ▶️ Quick Start
1. `cd db && docker-compose up -d` → start PostgreSQL + pgAdmin
2. Ensure tables exist (`subsidiaries`, `financials`, `operational_kpis`)
3. Set up Python env:  
   ```bash
   python -m venv dashboard_env
   source dashboard_env/bin/activate
   pip install -r requirements.txt

4. Load Data
    python ingestion/ingest_retail.py
    python ingestion/ingest_hotel.py
    python ingestion/ingest_manufacturing.py
    python ingestion/ingest_logistics.py
    python ingestion/ingest_sap.py

5. Run dbt:
    cd dbt/danantara_dwh
    export $(grep -v '^#' ../../.env | xargs)
    dbt run
    dbt test
    dbt docs generate && dbt docs serve  # view at http://localhost:8080

6. (Next) Add Metabase to docker-compose.yml and build dashboards

