{# G-NAF の住所。1 行が 1 住所（別名の住所を含む）。
   座標は既定のジオコード（GDA2020）、メッシュブロックは 2021 年のもので、SA1 は ABS の割当表から引く。
   地域で引くので、メッシュブロックの順に並べる。 #}

with codes as (
    select * from {{ ref('stg_authority_code') }}
),

parts as (
    select
        d.*,
        s.street_name,
        s.street_type_code as street_type,
        suffix.name as street_suffix,
        flat.name as flat_type,
        level.name as level_type,
        l.locality_name,
        l.state,
        g.latitude,
        g.longitude,
        geocode.name as geocode_type,
        m.mesh_block_code,
        mb.sa1_code
    from {{ ref('stg_address_detail') }} d
    left join {{ ref('stg_street_locality') }} s using (street_locality_pid)
    left join {{ ref('stg_locality') }} l using (locality_pid)
    left join {{ ref('stg_address_default_geocode') }} g using (address_detail_pid)
    left join {{ ref('stg_address_mesh_block') }} m using (address_detail_pid)
    left join {{ ref('stg_mb_allocation') }} mb using (mesh_block_code)
    left join codes flat on flat.code_list = 'FLAT_TYPE' and flat.code = d.flat_type_code
    left join codes level on level.code_list = 'LEVEL_TYPE' and level.code = d.level_type_code
    left join codes suffix on suffix.code_list = 'STREET_SUFFIX' and suffix.code = s.street_suffix_code
    left join codes geocode on geocode.code_list = 'GEOCODE_TYPE' and geocode.code = g.geocode_type_code
)

select
    address_detail_pid,
    {{ join_parts(', ', [
        'building_name',
        "concat_ws(' ', flat_type, flat_number)",
        "concat_ws(' ', level_type, level_number)",
        "concat_ws(' ', coalesce(number_first || coalesce('-' || number_last, ''), 'LOT ' || lot_number), street_name, street_type, street_suffix)",
        "concat_ws(' ', locality_name, state, postal_code)",
    ]) }} as full_address,
    building_name,
    flat_type,
    flat_number,
    level_type,
    level_number,
    number_first,
    number_last,
    lot_number,
    street_name,
    street_type,
    street_suffix,
    locality_name,
    state,
    postal_code,
    latitude,
    longitude,
    st_point(longitude, latitude) as geometry,
    geocode_type,
    confidence,
    is_alias,
    primary_secondary,
    legal_parcel_id,
    mesh_block_code,
    sa1_code,
    created_date,
    last_modified_date,
    (select sha256 from {{ ref('stg_source_file') }} where file = 'gnaf') as source_sha256
from parts
order by mesh_block_code nulls last, address_detail_pid
