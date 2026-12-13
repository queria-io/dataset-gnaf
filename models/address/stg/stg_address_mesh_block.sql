{# 住所が入る 2021 年のメッシュブロック。G-NAF の中の ID をメッシュブロックコード（11 桁）に置き換える。 #}

select
    a."ADDRESS_DETAIL_PID" as address_detail_pid,
    a."MB_MATCH_CODE" as mesh_block_match_code,
    m."MB_2021_CODE" as mesh_block_code
from {{ ref('raw_address_mesh_block_2021') }} a
join {{ ref('raw_mb_2021') }} m on m."MB_2021_PID" = a."MB_2021_PID" and m."DATE_RETIRED" is null
where a."DATE_RETIRED" is null
