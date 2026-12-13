{# 通り。street_type_code は通りの種類の正式な語（STREET、ROAD）、street_suffix_code は方角などの略号（N）。 #}

select
    "STREET_LOCALITY_PID" as street_locality_pid,
    "STREET_NAME" as street_name,
    "STREET_TYPE_CODE" as street_type_code,
    "STREET_SUFFIX_CODE" as street_suffix_code
from {{ ref('raw_street_locality') }}
where "DATE_RETIRED" is null
