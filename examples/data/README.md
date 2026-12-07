# Atlanta hourly temperature example

`atlanta-1979.csv` contains the 8,760 records dated in calendar year 1979,
with only `date` and `DB` retained from ECI's Atlanta observation dataset.
`DB` is dry-bulb temperature in degrees Fahrenheit. Dates are copied without
timezone conversion; the source CSV does not record a timezone.

The units are documented by ECI's Datafiller comparisons notebook, which reads
this source CSV and explicitly converts `DB` with `Q_(data, "degF").to("K")`.
The source is `notebooks/data/atl_obs_data_1979-2023.csv` in ECI's datafiller
repository, revision `1f46b9935870f22f69f79df402ffbeb74aa36f34`.
ECI authorized publication of this date-and-temperature subset.

No temperatures were changed, filled or resampled during extraction.
All 1979 values are finite and the 8,760 timestamps are unique. The range is
10.9–97.0 °F. The upstream observation provider is not identified in this CSV;
these notes describe the verified ECI source rather than claiming new provenance.

Subset SHA-256: `1f681bd73f855bf4c6a89645df826b8dc90471317bcf6a6ba77072c8f545ed9c`.
