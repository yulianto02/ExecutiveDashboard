-- models/staging/stg_subsidiaries.sql
select
    id::int as id,
    name::text as name,
    industry::text as industry,
    country::text as country
from public.subsidiaries