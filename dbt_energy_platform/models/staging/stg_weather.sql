with source as (

    select * from {{ source('raw', 'raw_weather') }}

),

deduped as (

    select
        *,
        row_number() over (
            partition by location_id, weather_timestamp
            order by ingested_at desc
        ) as row_num
    from source

)

select
    location_id,
    weather_timestamp as timestamp_utc,
    weather_timestamp at time zone 'Europe/Berlin' as timestamp_local,
    cast(weather_timestamp at time zone 'Europe/Berlin' as date) as report_date,
    temperature_2m as temperature_c,
    wind_speed_10m as wind_speed_kmh,
    wind_speed_10m / 3.6 as wind_speed_ms,
    shortwave_radiation as shortwave_radiation_wm2,
    (temperature_2m is not null
        and wind_speed_10m is not null
        and shortwave_radiation is not null) as is_complete,
    ingested_at
from deduped
where row_num = 1
  and weather_timestamp is not null