{# メッシュブロックから SA1 への割当（ASGS 第 3 版）。xlsx の数値が「.0」付きの文字列で読めたときに備えて整える。 #}

select
    regexp_replace("MB_CODE_2021", '\.0$', '') as mesh_block_code,
    regexp_replace("SA1_CODE_2021", '\.0$', '') as sa1_code
from {{ ref('raw_mb_allocation') }}
