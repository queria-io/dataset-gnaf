{# 住所ごとの既定の座標（GDA2020 の経緯度）。廃止された行を除く。 #}

select
    "ADDRESS_DETAIL_PID" as address_detail_pid,
    "GEOCODE_TYPE_CODE" as geocode_type_code,
    cast("LATITUDE" as double) as latitude,
    cast("LONGITUDE" as double) as longitude
from {{ ref('raw_address_default_geocode') }}
where "DATE_RETIRED" is null
