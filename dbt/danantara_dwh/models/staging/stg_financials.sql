-- models/staging/stg_financials.sql
select
    subsidiary_id::int as subsidiary_id,
    period::date as period,
    round(revenue::numeric, 2) as revenue,
    round(ebitda::numeric, 2) as ebitda
from public.financials
where revenue is not null