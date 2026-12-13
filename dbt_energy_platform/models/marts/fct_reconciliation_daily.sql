{% set tol = var('reconciliation_tolerance_mwh', 0.001) %}

with src_consumption as (

    select
        cast(source_timestamp at time zone 'Europe/Berlin' as date) as report_date,
        sum(value) as source_consumption_mwh,
        count(*) as source_consumption_records
    from {{ source('raw', 'raw_smard_consumption') }}
    group by 1

),

src_generation as (

    select
        cast(source_timestamp at time zone 'Europe/Berlin' as date) as report_date,
        sum(value) as source_generation_mwh
    from {{ source('raw', 'raw_smard_generation') }}
    group by 1

),

mart as (

    select
        report_date,
        total_consumption_mwh as mart_consumption_mwh,
        total_generation_mwh as mart_generation_mwh,
        consumption_record_count as mart_consumption_records
    from {{ ref('fct_daily_energy') }}

),

spine as (

    select report_date from src_consumption
    union
    select report_date from src_generation
    union
    select report_date from mart

),

compared as (

    select
        s.report_date,
        c.source_consumption_mwh,
        m.mart_consumption_mwh,
        coalesce(m.mart_consumption_mwh, 0) - coalesce(c.source_consumption_mwh, 0) as consumption_diff_mwh,
        c.source_consumption_records,
        m.mart_consumption_records,
        coalesce(m.mart_consumption_records, 0) - coalesce(c.source_consumption_records, 0) as record_count_diff,
        g.source_generation_mwh,
        m.mart_generation_mwh,
        coalesce(m.mart_generation_mwh, 0) - coalesce(g.source_generation_mwh, 0) as generation_diff_mwh
    from spine s
    left join src_consumption c on s.report_date = c.report_date
    left join src_generation g on s.report_date = g.report_date
    left join mart m on s.report_date = m.report_date

)

select
    *,
    consumption_diff_mwh / nullif(source_consumption_mwh, 0) as consumption_diff_pct,
    generation_diff_mwh / nullif(source_generation_mwh, 0) as generation_diff_pct,
    case when abs(consumption_diff_mwh) <= {{ tol }} then 'MATCH' else 'MISMATCH' end as consumption_status,
    case when abs(generation_diff_mwh) <= {{ tol }} then 'MATCH' else 'MISMATCH' end as generation_status,
    case when record_count_diff = 0 then 'MATCH' else 'MISMATCH' end as record_count_status,
    case
        when abs(consumption_diff_mwh) <= {{ tol }}
         and abs(generation_diff_mwh) <= {{ tol }}
         and record_count_diff = 0
        then 'MATCH' else 'MISMATCH'
    end as reconciliation_status,
    current_timestamp as reconciled_at
from compared