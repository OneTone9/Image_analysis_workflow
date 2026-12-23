GLACIES — OBSERVATIONAL DATA REVIEW PACKAGE
22 December 2026 | Glacies revision data documentation

CONTENTS
Glacies_Meteorological_Data_Verified.xlsx — station observations, source checks and provenance
Glacies_Snowpit_Data_Verified.xlsx — four-site layers, formula-based summary, separate unlabelled profile and provenance
meteorological_observations.csv — same station observations with ISO local timestamps
snowpit_layers_23Dec2024.csv — four-site layer observations with computed thickness and SWE
snowpit_unlabelled_profile.csv — separate original 28 cm profile; site not verified

METEOROLOGY
Source: SP Push Alex air T RP5 flipped cut.xlsx, exactly reconciled by timestamp to SP Push Alex air T RP5.xlsx. 1,960 rows: Sergiev Posad 1,128, Pushkino 399, Alexandrov 433. Coverage 1 Nov 2024 to 25 Dec 2024 00:00 local time. No interpolation or infilling. Source timestamps, temperatures, wind speeds, and original Russian wind directions retained. Source row numbers refer to the cropped workbook; first observation is row 2. Temperature missing once at Alexandrov. The older intermediate extracts are not authoritative. No new precipitation totals are supplied because Pushkino has overlapping reporting intervals. Numeric zero is only assigned where source explicitly says no precipitation (or records numeric zero); blank is unavailable, trace is separately flagged, not treated as zero. Alexandrov precipitation and snow depth are inferred from shifted spreadsheet columns Y, Z and AD; these mappings require independent source metadata confirmation. Candidate Alexandrov snow depth is not the original Figure 1 snow-depth series. Pushkino remains the author-approved attribution; original series was not recovered. Check RP5 redistribution permissions before public deposit.

SNOW PITS
Source: Coloumns properties.xlsx, worksheet '24 dec', slope rows 3–7, field 13–17, forest 22–26, meadow 31–36. Author confirmed all four profiles were measured 23 December 2024. Source sheet names and row numbers retained. Forest basal upper boundary corrected from 6 to 5 cm; original boundary, thickness and SWE included. Layer thickness = top - bottom, SWE (mm) = thickness (cm) x density (kg/m3) / 100, bulk density (kg/m3) = SWE (mm) / depth (cm) x 100. Original layer descriptions retained alongside harmonized English labels. Temperature values copied unchanged; column-temperature zeros not independently verified. Separate unlabelled 23 Dec profile is not included in the four-site summary. Column volume/mass workbooks and disputed mass enrichment results are intentionally excluded pending review, in accordance with author decision. Original uploaded files unchanged.

All verification is internal to supplied data and author confirmations; no independent station archive or field notebook verification was performed. The observational data were originally archived on the glacies-revision branch and are now included in main. See the current [research materials license](../LICENSE-DATA.md); RP5 observations are excluded and remain subject to source terms. The original workbook provenance notes, including private-review and redistribution cautions, are retained unchanged.
