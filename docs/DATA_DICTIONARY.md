# Data Dictionary — `sierra_leone_rice_climate_1981_2024.csv`

| Column | Type | Unit | Source | Description |
|---|---|---|---|---|
| `year` | int | Year | FAOSTAT / CHIRPS / NASA POWER | Calendar year (1981–2024) |
| `area` | str | — | FAOSTAT QCL | Country name (`Sierra Leone`) |
| `item` | str | — | FAOSTAT QCL | Crop item (`Rice`) |
| `rice_production_tonnes` | float | tonnes (t) | FAOSTAT QCL | National annual paddy rice production |
| `rice_production_flag` | str | — | FAOSTAT QCL | Quality flag (`A`=Official, `E`=Estimated, `I`=Imputed, `X`=External) |
| `rice_harvested_area_ha` | float | hectares (ha) | FAOSTAT QCL | National annual rice harvested area |
| `rice_harvested_area_flag` | str | — | FAOSTAT QCL | Quality flag for harvested area |
| `rice_yield_kg_per_ha` | float | kg/ha | FAOSTAT QCL | Original FAOSTAT rice yield |
| `rice_yield_tonnes_per_ha` | float | tonnes/ha | Derived (FAOSTAT) | Standardized yield (`rice_yield_kg_per_ha / 1000`) |
| `rice_yield_flag` | str | — | FAOSTAT QCL | Quality flag for yield |
| `calc_production_tonnes` | float | tonnes (t) | Derived | `rice_yield_tonnes_per_ha * rice_harvested_area_ha` |
| `prod_yield_area_abs_diff_t` | float | tonnes (t) | Derived | Absolute difference `|rice_production_tonnes - calc_production_tonnes|` |
| `prod_yield_area_rel_diff_pct` | float | % | Derived | Relative difference (%) between reported and calculated production |
| `annual_rainfall_mm` | float | mm/year | CHIRPS v3.0 | Country-masked spatial mean of annual CHIRPS v3.0 raster |
| `chirps_wet_season_mm` | float | mm/season | CHIRPS v3.0 | Country-masked cumulative rainfall for May–November (rice growing season) |
| `chirps_monthly_sum_mm` | float | mm/year | CHIRPS v3.0 | Sum of 12 country-masked monthly CHIRPS means |
| `chirps_wet_season_share_pct` | float | % | Derived (CHIRPS) | Share of annual rainfall occurring in May–November |
| `chirps_annual_median_mm` | float | mm/year | CHIRPS v3.0 | Spatial median rainfall across Sierra Leone pixels |
| `chirps_annual_min_mm` | float | mm/year | CHIRPS v3.0 | Spatial minimum pixel rainfall in Sierra Leone |
| `chirps_annual_max_mm` | float | mm/year | CHIRPS v3.0 | Spatial maximum pixel rainfall in Sierra Leone |
| `chirps_annual_spatial_std_mm` | float | mm/year | CHIRPS v3.0 | Spatial standard deviation across Sierra Leone pixels |
| `chirps_valid_pixels` | int | pixels | CHIRPS v3.0 | Count of valid `0.05° × 0.05°` pixels inside Sierra Leone boundary |
| `annual_mean_temperature_c` | float | °C | NASA POWER | 5-point national mean of annual `T2M` (2m air temperature) |
| `annual_max_temperature_c` | float | °C | NASA POWER | 5-point national mean of annual `T2M_MAX` |
| `annual_min_temperature_c` | float | °C | NASA POWER | 5-point national mean of annual `T2M_MIN` |
| `nasa_rel_humidity_pct` | float | % | NASA POWER | 5-point national mean of annual `RH2M` |
| `nasa_solar_rad_mj_m2_day` | float | MJ/m²/day | NASA POWER | 5-point mean of `ALLSKY_SFC_SW_DWN` (`NaN` for 1981–1983) |
| `nasa_precip_mm_day` | float | mm/day | NASA POWER | 5-point mean of annual `PRECTOTCORR` |
| `nasa_wet_mean_temp_c` | float | °C | NASA POWER | May–November mean `T2M` across 5 points |
| `nasa_wet_max_temp_c` | float | °C | NASA POWER | May–November mean `T2M_MAX` across 5 points |
| `nasa_wet_rel_humidity_pct` | float | % | NASA POWER | May–November mean `RH2M` across 5 points |
| `nasa_precip_annual_mm` | float | mm/year | NASA POWER | Annualized `PRECTOTCORR` total (`mm/day × days_in_month`) |
| `nasa_precip_wet_mm` | float | mm/season | NASA POWER | May–November `PRECTOTCORR` total |
| `precip_diff_chirps_minus_nasa_mm` | float | mm/year | Derived | `annual_rainfall_mm - nasa_precip_annual_mm` |
| `outlier_flag_*_iqr` | bool | — | Derived | Non-destructive 1.5×IQR outlier indicator flags |
