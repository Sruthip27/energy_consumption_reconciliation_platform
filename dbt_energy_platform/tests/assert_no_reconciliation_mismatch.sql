{{ config(severity='warn') }}

select report_date, consumption_diff_mwh, generation_diff_mwh, record_count_diff
from {{ ref('fct_reconciliation_daily') }}
where reconciliation_status = 'MISMATCH'