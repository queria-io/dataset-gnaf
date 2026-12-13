{# G-NAF の ADDRESS_DEFAULT_GEOCODE 表（全州分）。pipelines/gnaf.py が zip から出した PSV をそのまま読む。値はすべて文字列。 #}

select *
from read_csv(
    'data/gnaf/psv/ADDRESS_DEFAULT_GEOCODE/*.psv',
    delim = '|',
    header = true,
    all_varchar = true,
    quote = '',
    escape = '',
    union_by_name = true
)
