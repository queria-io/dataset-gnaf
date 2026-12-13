{# G-NAF のコードの名前の表（Authority Code、全国で 1 つずつ）。code_list は表の名前（FLAT_TYPE など）。 #}

select
    regexp_extract(filename, '([A-Z_]+)\.psv$', 1) as code_list,
    "CODE" as code,
    "NAME" as name
from read_csv(
    'data/gnaf/psv/AUTHORITY_CODE/*.psv',
    delim = '|',
    header = true,
    all_varchar = true,
    quote = '',
    escape = '',
    union_by_name = true,
    filename = true
)
