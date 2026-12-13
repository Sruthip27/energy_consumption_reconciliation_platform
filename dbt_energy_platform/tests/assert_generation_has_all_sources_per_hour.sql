select timestamp_utc, generation_source_count
from {{ ref('int_energy_weather_hourly') }}
where generation_source_count is distinct from 11