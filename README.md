# G-NAF Australian addresses

Every physical address in Australia from [G-NAF](https://data.gov.au/data/dataset/geocoded-national-address-file-g-naf), the Geocoded National Address File, as one table you can query with SQL. Each address has its coordinates, postcode, 2021 Mesh Block and Statistical Area Level 1 (SA1), so you can join it to the 2021 Census in the `abs` dataset.

## Tables

- `gnaf.address.addresses`: one row per address (about 16 million), with its parts, a full address string, GDA2020 latitude and longitude, postcode, Mesh Block and SA1
- `gnaf.address.source_files`: the files the dataset was built from, with where and when they were retrieved

G-NAF is released every quarter (February, May, August and November). This dataset is rebuilt from the newest release.

## Attribution

Incorporates or developed using G-NAF © Geoscape Australia licensed by the Commonwealth of Australia under the [Open Geo-coded National Address File (G-NAF) End User Licence Agreement](https://data.gov.au/data/dataset/19432f89-dc3a-4ef3-b943-5326ef1dbecc/resource/09f74802-08b1-4214-a6ea-3591b2753d30/download/20160226-eula-open-g-naf.pdf).

SA1 codes come from the [ASGS Edition 3 Mesh Block allocation file](https://www.abs.gov.au/statistics/standards/australian-statistical-geography-standard-asgs/edition-3-july-2021-june-2026/access-and-downloads/allocation-files) of the Australian Bureau of Statistics, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The data was processed by Queria: retired addresses were removed, the parts were joined into a full address, and the SA1 code was added.

## Licence

This dataset is under the Open G-NAF End User Licence Agreement, not CC0 like most of Queria. The agreement allows commercial use and requires the attribution above. It does not allow using G-NAF to make a list of addresses for sending mail. Read the agreement before you use the data.

## Code license

The code in this repository is licensed under [MIT](LICENSE.md). The license does not cover the data. See the source notes for the terms that apply to the data.
