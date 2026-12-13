with source as (

    select * from {{ source('raw', 'raw_smard_consumption') }}

),

deduped as (

    select
        *,
        row_number() over (
            partition by source_timestamp, source_system, series_id
            order by ingested_at desc
        ) as row_num
    from source

)

select
    source_timestamp as timestamp_utc,
    source_timestamp at time zone 'Europe/Berlin' as timestamp_local,
    cast(source_timestamp at time zone 'Europe/Berlin' as date) as report_date,
    source_system,
    value as consumption_mwh,
    ingested_at
from deduped
where row_num = 1
  and source_timestamp is not null
  and value is not null
  and value >= 0