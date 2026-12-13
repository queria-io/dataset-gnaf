{# 住所の地区（suburb や town）と、その州の略号。廃止された行を除く。 #}

select
    l."LOCALITY_PID" as locality_pid,
    l."LOCALITY_NAME" as locality_name,
    s."STATE_ABBREVIATION" as state
from {{ ref('raw_locality') }} l
join {{ ref('raw_state') }} s on s."STATE_PID" = l."STATE_PID" and s."DATE_RETIRED" is null
where l."DATE_RETIRED" is null
