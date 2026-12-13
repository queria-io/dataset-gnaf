{# 取り込んだファイルを取得した記録。pipelines/gnaf.py が data/gnaf/source_file.ndjson に書いたものをそのまま読む。 #}

select *
from read_json(
    'data/gnaf/source_file.ndjson',
    format = 'newline_delimited',
    columns = {
        file: 'VARCHAR',
        url: 'VARCHAR',
        sha256: 'VARCHAR',
        bytes: 'BIGINT',
        media_type: 'VARCHAR',
        retrieved_at: 'VARCHAR',
        etag: 'VARCHAR',
        last_modified: 'VARCHAR',
        title: 'VARCHAR',
        page_url: 'VARCHAR'
    }
)
