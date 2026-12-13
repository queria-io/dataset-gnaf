{# G-NAF のコードと名前。code_list ごとに code が一意。 #}

select code_list, code, name
from {{ ref('raw_authority_code') }}
