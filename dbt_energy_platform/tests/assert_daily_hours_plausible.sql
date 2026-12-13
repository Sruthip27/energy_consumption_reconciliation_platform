select report_date, hourly_record_count
from {{ ref('fct_daily_energy') }}
where hourly_record_count not between 23 and 25