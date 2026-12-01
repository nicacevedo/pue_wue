# Steady-state operation dataset of an experimental Combined Cooling System pilot plant located at Plataforma Solar de Almería

Experimental data from the combined cooling system pilot plant at
[Plataforma Solar de Almería](https://www.psa.es/es/index.php) (CIEMAT-PSA,
Almería, Spain).

Every row in this dataset is **one measured steady-state operating point**. Model
outputs are not included: the upstream modelling repository also stores
data-driven and physics-based predictions for the same campaign
(`cc_out_mod_data.csv`, `cc_out_mod_physical.csv`), and those are deliberately
left out.

<details>
<summary>Table of contents</summary>

- [The plant](#the-plant)
- [Campaign](#campaign)
- [Files](#files)
- [Variables](#variables)
- [Processing decisions](#processing-decisions)
- [What you can and cannot do with this data](#what-you-can-and-cannot-do-with-this-data)
- [Usage](#usage)
- [Provenance](#provenance)
- [Citation](#citation)
- [License](#license)

</details>

## The plant

![P&ID of the hybrid cooling pilot plant at Plataforma Solar de Almería](combined_cooler_diagram.png)

*Instrumentation diagram of the hybrid cooling system. Each subsystem is
outlined in its own colour: dry cooler (DC / ACHE, green), surface condenser
(SC, dark teal) and wet cooling tower (WCT, purple). The ambient conditions
`Tamb` and `HR` are top right; the legend bottom left maps the icons to
electrical consumption, water consumption, cooling load, fan frequency,
temperature and relative humidity; R1 and R2 are the three-way mixing valves.
Symbol names in the diagram match the column names in this dataset.*

The combined cooling system rejects the condenser heat load with a **dry cooler**
(air-cooled heat exchanger) and a **wet cooling tower** that can be operated in
parallel and in series. Three settings define the hydraulic configuration:

- `Rp` — the fraction of the condenser flow sent **in parallel** to the tower;
- `Rs` — the fraction of the dry-cooler outlet flow routed **in series** to the
  tower;
- `wdc`, `wwct` — the fan setpoints of each cooler, in percent.

## Campaign

This record contains the **`CC-val`** campaign: the experimental campaign designed
to validate the complete combined-cooling model.

| Campaign | Thesis name | Table | Points | Dates | `Tamb` (°C) | `HR` (%) | `qc` (m³/h) | `Tv` (°C) | `Ce` (kW) | `Cw` (l/h) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `val` | `CC-val` | `cc_out_measurements.csv` | 24 | 2024-12-02 … 2025-07-24 | 12.2 – 36.7 | 14.2 – 62.1 | 18.0 – 24.0 | 36.2 – 56.6 | 2.02 – 11.84 | 0 – 263.3 |

The design of experiments was a full factorial **FF-2-2-2-3** over the decision
variables of the CC system, as reported in the campaign summary of the thesis.

The thesis quotes the intended envelope of this campaign — `Tamb` 12–37 °C,
`HR` 14–63 %, `qc` 18–24 m³/h, `Tv` 36–57 °C, `qdc` 5–24 m³/h, `qwct` 6–24 m³/h,
`wdc` 11–100 %, `wwct` 21–87 %. The measured data matches that envelope exactly
for every component that was running — the smallest non-zero values are
`wdc = 11 %`, `wwct = 21 %`, `qdc = 5.7 m³/h`, `qwct = 5.9 m³/h`. The thesis
table, however, lists only the active range, while the published file also
contains the points where a cooler was switched off: six of the 24 points have
the dry cooler off (`wdc = 0`, `qdc < 0.4 m³/h`) and one has the tower off
(`wwct = 0`, `qwct < 0.001 m³/h`). Those zeros are real operating states (see
*What you can and cannot do* below), not missing values. The exact observed
extremes are in [`../../schema/ranges.yml`](../../schema/ranges.yml).

These same 24 points are the reference dataset used to validate the combined
model in the upstream repository
(`modeling/notebooks/validation_table.ipynb` reads `cc_out_exp.csv` as the
reference and evaluates the models against it).

### How each operating point was obtained

The experiments followed the normative framework of **UNE 13741** and the
Spanish **CTI** code, which specify the test duration and the permitted
variation of the representative magnitudes (water flow rate, heat load, tower
range, wet- and dry-bulb temperature, wind) during a test. The standards prescribe a
test of at least one hour; because the pilot-plant components are small, the
campaigns here used tests of **up to 30 minutes** instead.

Once stable conditions held for the defined interval, the **mean and standard
deviation of every measurement** were computed and checked against the
allowable limits of the standard. A test that passed became one valid
steady-state operating point — which is why each row of this dataset carries no
standard deviation of its own: it is already an average of a stationary window.

The full description — the eleven campaigns of the facility, the sensors, and
the standards applied — is in the thesis, chapter *Experimental campaigns*
([source](https://github.com/juan11iguel/my-thesis/blob/main/chapters/cc-facility.tex)):

> Serrano Rodríguez, Juan Miguel. *Towards optimal resource management in solar
> thermal applications: CSP and desalination*. PhD thesis, University of
> Almería, 2026. <https://doi.org/10.5281/zenodo.18756029>

## Files

| File | Contents |
| --- | --- |
| `cc_out_measurements.csv` | Measured operating points (24 rows) |
| `data_dictionary.csv` | Every column: name, units, meaning |
| `combined-cooling-system.h5` | Self-contained NetCDF4/HDF5 file with the same table, this README and the data dictionary |
| `README.md` | This document |
| `SHA256SUMS` | `sha256sum -c` manifest of all files above |

These are **all** the files in this record. Filenames with the upstream
`<subsystem>_<campaign>_<source>` pattern (`*_exp.csv`, `*_mod_*.csv`) that
appear later are the *source files in the SOLhycool repository*, quoted so the
mapping back is auditable — they are **not** part of this record.

The CSV is UTF-8, comma-separated, LF-terminated, and uses an empty field for a
missing value.

## Variables

| Column | Unit | Meaning |
| --- | --- | --- |
| `date` | — | ISO 8601 measurement date |
| `date_source` | — | The date exactly as written upstream (e.g. `19-Feb-2025`) |
| `campaign` | — | `val` |
| `Tamb` | °C | Ambient dry-bulb temperature |
| `HR` | % | Ambient relative humidity |
| `mv` | kg/h | Steam mass flow rate into the condenser |
| `qc` | m³/h | Condenser cooling-water flow rate |
| `Rp` | – | Parallel distribution ratio (0–1) |
| `Rs` | – | Series distribution ratio, dry-cooler outlet → tower (0–1) |
| `wdc` | % | Dry cooler fan load |
| `wwct` | % | Wet cooling tower fan load |
| `Tv` | °C | Vapour / condensation temperature |
| `Tcond` | °C | Condensate temperature |
| `Tc_in` | °C | Condenser cooling-water inlet temperature |
| `Tc_out` | °C | Condenser cooling-water outlet temperature |
| `Tdc_in` | °C | Dry cooler inlet temperature |
| `Tdc_out` | °C | Dry cooler outlet temperature |
| `Twct_in` | °C | Tower inlet temperature |
| `Twct_out` | °C | Tower outlet temperature |
| `qdc` | m³/h | Flow through the dry cooler |
| `qwct` | m³/h | Flow through the tower |
| `Ce` | kW | Total electrical consumption of the cooling system |
| `Ce_cc` | kW | Electrical consumption of the coolers |
| `Cw` | l/h | Water consumption |
| `source_table` | — | Upstream file the row came from |
| `source_row` | — | 1-based row number in that file |

## Processing decisions

The upstream files live in
[`juan11iguel/SOLhycool`](https://github.com/juan11iguel/SOLhycool/tree/main/modeling/data)
and are reproduced without modification (see [Provenance](#provenance)). The only
changes applied when building this dataset:

- line endings are normalised to LF (the upstream file uses CRLF);
- `date` becomes ISO 8601, with the original string kept in `date_source`;
- values are copied verbatim apart from numeric parsing.

Nothing was filtered, reordered or corrected. The rows are in upstream order.

Upstream `data.csv` is **not** published. It is a 8-row working subset whose first
22 columns match `cc_out_exp.csv`: 4 of its rows duplicate those points exactly
and 4 are different (two re-measurements on dates that already appear). It adds
`Qreleased`, `Qabsorbed` and seven `Qtransferred_option_*` heat-transfer
estimates, which are computed quantities rather than new measurements.

## What you can and cannot do with this data

- **Steady state only.** Each row is an averaged steady-state point, not a time
  series.
- **`qdc + qwct` does not equal `qc`.** In every row the sum of the two branch
  flows differs from the condenser flow, and the difference grows with `Rs`:
  about **-1 %** when `Rs = 0` (parallel only) and up to **+98 %** as `Rs → 1`.
  The reason is that in series operation the tower also receives the dry-cooler
  outlet, so `qdc` and `qwct` overlap. `qdc` is the dry-cooler branch flow and
  `qwct` the total tower flow: do **not** add them. This is how the upstream data
  is recorded; nothing has been rescaled or corrected here.
- **Missing outlet temperatures.** No row of this campaign leaves `Tdc_out` or
  `Twct_out` empty; both are present for all 24 points.
- **`Cw = 0` in one row** means no water consumption was recorded for that
  point, not necessarily a physically zero consumption.
- **`Tv` and `Tcond` are different measurements**; their difference (subcooling)
  is real and small.

## Usage

```python
import pandas as pd

df = pd.read_csv("cc_out_measurements.csv", parse_dates=["date"])

df["parallel_fraction"] = df["qdc"] / df["qc"]
print(df[["date", "Rp", "Rs", "wdc", "wwct", "Ce", "Cw"]].describe())
```

```python
import xarray as xr

ds = xr.open_dataset("combined-cooling-system.h5", group="cc_out_measurements")
print(ds.Tamb.attrs["units"])          # degC
print(ds[["Tamb", "qc", "Ce", "Cw"]].to_dataframe().head())
```

## Provenance

| Item | Value |
| --- | --- |
| Source repository | <https://github.com/juan11iguel/SOLhycool> |
| Path | `modeling/data` |
| Commit | `baaff50b8d6eb7c7c55474a03b6310a4af211e62` |
| Source file | `cc_out_exp.csv` |
| Source licence | Apache-2.0 |
| Built by | this repository, `pixi run build` |

Upstream files deliberately **not** published here, with the reason:

| Upstream file | Reason |
| --- | --- |
| `cc_out_mod_data.csv` | model output (data-driven), not a measurement |
| `cc_out_mod_physical.csv` | model output (physics-based), not a measurement |
| `data.csv` | working subset of `cc_out_exp.csv` plus computed heat columns |

The wet cooling tower campaigns (`wct_*.csv`) belong to the separately published
record [10.5281/zenodo.10806201](https://doi.org/10.5281/zenodo.10806201).

## Citation

If you use this dataset, please cite the data, the article it supports, and —
for the experimental methodology — the thesis:

> Serrano, Juan Miguel, Patricia Palenzuela, Javier Ruiz, et al. "Combined
> cooling for CSP plants: Modeling, experimental validation and optimization
> analysis." *Energy Conversion and Management* 348 (January 2026): 120752.
> <https://doi.org/10.1016/j.enconman.2025.120752>

The campaign methodology and the full experimental programme are described in
the PhD thesis:

> Serrano Rodríguez, Juan Miguel. *Towards optimal resource management in solar
> thermal applications: CSP and desalination*. PhD thesis, University of
> Almería, 2026. <https://doi.org/10.5281/zenodo.18756029\>


```bibtex
@article{serrano2026combined,
  title   = {Combined cooling for CSP plants: Modeling, experimental validation and optimization analysis},
  author  = {Serrano, Juan Miguel and Palenzuela, Patricia and Ruiz, Javier and others},
  journal = {Energy Conversion and Management},
  volume  = {348},
  pages   = {120752},
  year    = {2026},
  month   = jan,
  doi     = {10.1016/j.enconman.2025.120752}
}

@phdthesis{serrano2026thesis,
  title  = {Towards optimal resource management in solar thermal applications: {CSP} and desalination},
  author = {Serrano Rodr{\'i}guez, Juan Miguel},
  school = {University of Almer{\'i}a},
  year   = {2026},
  doi    = {10.5281/zenodo.18756029}
}
```

## License

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — Creative Commons
Attribution 4.0 International.
