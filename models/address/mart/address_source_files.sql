{# 取り込んだファイル。1 行が 1 ファイル（G-NAF の zip と ABS のメッシュブロック割当表）。 #}

select
    file,
    title,
    page_url,
    url as source_url,
    sha256,
    bytes,
    media_type,
    retrieved_at,
    etag,
    last_modified
from {{ ref('stg_source_file') }}
order by file
