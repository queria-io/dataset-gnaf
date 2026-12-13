---
title: Find an address and join it to the 2021 Census
order: 1
---

Every address in `gnaf.address.addresses` carries the SA1 (Statistical Area Level 1) it sits in. SA1 is the smallest area the 2021 Census publishes most tables for, so the SA1 code is the bridge from an address to the people who live around it.

## Look up an address

Search by street and locality. Leave out aliases to get one row per place.

```sql
SELECT full_address, postal_code, latitude, longitude, sa1_code
FROM gnaf.address.addresses
WHERE street_name = 'NORTHBOURNE'
  AND street_type = 'AVENUE'
  AND locality_name = 'BRADDON'
  AND NOT is_alias
ORDER BY number_first
LIMIT 10
```

Addresses are stored in upper case, as G-NAF writes them.

## Join addresses to census medians

`abs.census_2021.g02` holds the median and average values of the 2021 Census for each SA1. This counts the addresses in each SA1 of a postcode and puts the median weekly household income and rent next to it.

```sql
WITH counts AS (
  SELECT sa1_code, count(*) AS addresses
  FROM gnaf.address.addresses
  WHERE postal_code = '2612' AND NOT is_alias
  GROUP BY sa1_code
)
SELECT c.sa1_code, c.addresses, g.Median_tot_hhd_inc_weekly, g.Median_rent_weekly
FROM counts c
JOIN abs.census_2021.g02 g USING (sa1_code)
ORDER BY c.addresses DESC
```

The census counts people where they were on census night in August 2021. G-NAF lists addresses as they are now, so newer streets can have addresses and no census figures yet.
