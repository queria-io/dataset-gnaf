{# 空でない部分だけを sep でつなぐ。どれも空なら NULL。住所の表記を組み立てるのに使う。 #}
{% macro join_parts(sep, parts) -%}
nullif(array_to_string(list_filter([{{ parts | join(', ') }}], lambda x: x is not null and x <> ''), '{{ sep }}'), '')
{%- endmacro %}
