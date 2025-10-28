-- models/staging/stg_operational_kpis.sql
select
    subsidiary_id::int as subsidiary_id,
    period::date as period,
    kpi_name::text as kpi_name,
    kpi_value::numeric as kpi_value,
    unit::text as unit
from public.operational_kpis
where kpi_value is not null