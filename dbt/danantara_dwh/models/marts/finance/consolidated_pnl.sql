-- models/marts/finance/consolidated_pnl.sql
select
    f.period,
    date_trunc('month', f.period)::date as month,
    s.name as subsidiary_name,
    s.industry,
    f.revenue,
    f.ebitda,
    round(
        case
            when f.revenue != 0 then (f.ebitda / f.revenue) * 100
            else null
        end,
        2
    ) as ebitda_margin_pct
from {{ ref('stg_financials') }} f
join {{ ref('stg_subsidiaries') }} s
    on f.subsidiary_id = s.id
order by f.period desc, s.name