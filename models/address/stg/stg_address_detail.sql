{# G-NAF の住所に型を付け、廃止された住所を除く。番号は接頭辞・番号・接尾辞を 1 つの文字列にする（「3A」）。 #}

select
    "ADDRESS_DETAIL_PID" as address_detail_pid,
    cast("DATE_CREATED" as date) as created_date,
    cast("DATE_LAST_MODIFIED" as date) as last_modified_date,
    "BUILDING_NAME" as building_name,
    nullif(concat("LOT_NUMBER_PREFIX", "LOT_NUMBER", "LOT_NUMBER_SUFFIX"), '') as lot_number,
    "FLAT_TYPE_CODE" as flat_type_code,
    nullif(concat("FLAT_NUMBER_PREFIX", "FLAT_NUMBER", "FLAT_NUMBER_SUFFIX"), '') as flat_number,
    "LEVEL_TYPE_CODE" as level_type_code,
    nullif(concat("LEVEL_NUMBER_PREFIX", "LEVEL_NUMBER", "LEVEL_NUMBER_SUFFIX"), '') as level_number,
    nullif(concat("NUMBER_FIRST_PREFIX", "NUMBER_FIRST", "NUMBER_FIRST_SUFFIX"), '') as number_first,
    nullif(concat("NUMBER_LAST_PREFIX", "NUMBER_LAST", "NUMBER_LAST_SUFFIX"), '') as number_last,
    "STREET_LOCALITY_PID" as street_locality_pid,
    "LOCALITY_PID" as locality_pid,
    "ALIAS_PRINCIPAL" = 'A' as is_alias,
    "POSTCODE" as postal_code,
    "LEGAL_PARCEL_ID" as legal_parcel_id,
    cast("CONFIDENCE" as integer) as confidence,
    "PRIMARY_SECONDARY" as primary_secondary
from {{ ref('raw_address_detail') }}
where "DATE_RETIRED" is null
