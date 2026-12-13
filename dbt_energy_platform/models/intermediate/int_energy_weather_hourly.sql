with consumption as (

    select timestamp_utc, consumption_mwh
    from {{ ref('stg_smard_consumption') }}

),

prices as (

    select timestamp_utc, price_eur_per_mwh
    from {{ ref('stg_smard_prices') }}

),

generation as (

    select
        timestamp_utc,
        sum(generation_mwh) as total_generation_mwh,
        count(*) as generation_source_count
    from {{ ref('stg_smard_generation') }}
    group by timestamp_utc

),

weather as (

    select
        timestamp_utc,
        temperature_c,
        wind_speed_ms,
        shortwave_radiation_wm2
    from {{ ref('stg_weather') }}

),

spine as (

    select timestamp_utc from consumption
    union
    select timestamp_utc from prices
    union
    select timestamp_utc from generation
    union
    select timestamp_utc from weather

)

select
    s.timestamp_utc,
    s.timestamp_utc at time zone 'Europe/Berlin' as timestamp_local,
    cast(s.timestamp_utc at time zone 'Europe/Berlin' as date) as report_date,
    c.consumption_mwh,
    g.total_generation_mwh,
    g.generation_source_count,
    p.price_eur_per_mwh,
    w.temperature_c,
    w.wind_speed_ms,
    w.shortwave_radiation_wm2
from spine s
left join consumption c on s.timestamp_utc = c.timestamp_utc
left join generation g on s.timestamp_utc = g.timestamp_utc
left join prices p on s.timestamp_utc = p.timestamp_utc
left join weather w on s.timestamp_utc = w.timestamp_utc