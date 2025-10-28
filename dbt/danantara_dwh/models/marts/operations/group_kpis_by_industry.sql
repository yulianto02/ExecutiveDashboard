-- models/marts/operations/group_kpis_by_industry.sql
with kpi_pivot as (
    select
        subsidiary_id,
        period,
        max(case when kpi_name = 'occupancy_rate' then kpi_value end) as occupancy_rate,
        max(case when kpi_name = 'adr' then kpi_value end) as adr,
        max(case when kpi_name = 'revpar' then kpi_value end) as revpar,
        max(case when kpi_name = 'on_time_delivery_pct' then kpi_value end) as on_time_delivery_pct,
        max(case when kpi_name = 'failure_rate' then kpi_value end) as failure_rate,
        max(case when kpi_name = 'downtime_ratio' then kpi_value end) as downtime_ratio,
        max(case when kpi_name = 'oee_proxy' then kpi_value end) as oee_proxy,
        max(case when kpi_name = 'ebitda_margin' then kpi_value end) as ebitda_margin
    from {{ ref('stg_operational_kpis') }}
    group by subsidiary_id, period
)

select
    s.name as subsidiary_name,
    s.industry,
    k.period,
    date_trunc('month', k.period)::date as month,
    -- Hospitality KPIs
    k.occupancy_rate,
    k.adr,
    k.revpar,
    -- Logistics KPIs
    k.on_time_delivery_pct,
    -- Manufacturing KPIs
    k.failure_rate,
    k.downtime_ratio,
    k.oee_proxy,
    -- Financial KPI (from SAP or others)
    k.ebitda_margin
from kpi_pivot k
join {{ ref('stg_subsidiaries') }} s
    on k.subsidiary_id = s.id
order by k.period desc, s.name