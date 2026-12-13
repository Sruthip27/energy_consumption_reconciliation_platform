select
    report_date,
    sum(consumption_mwh) as total_consumption_mwh,
    sum(total_generation_mwh) as total_generation_mwh,
    avg(price_eur_per_mwh) as avg_price_eur_per_mwh,
    max(price_eur_per_mwh) as max_price_eur_per_mwh,
    avg(temperature_c) as avg_temperature_c,
    count(*) as hourly_record_count,
    count(consumption_mwh) as consumption_record_count
from {{ ref('int_energy_weather_hourly') }}
group by report_date