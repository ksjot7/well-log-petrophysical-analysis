# Well Log & Petrophysical Analysis (KGD6A2)

Python scripts for interpreting well log data from a real borehole (**KGD6A2**), covering two practicals: composite log visualization with anomaly detection, and derivation of petrophysical/elastic rock properties from raw logs.

## Dataset

`KGD6A2_Combine.xlsx` — continuous well log data over **1800–2286 m** depth (487 samples), including Caliper, Gamma Ray, Neutron Porosity (NPHI), Bulk Density (RHOB), Sonic (Dt), Shear Sonic (SDt), four resistivity curves, and pre-computed compressional/shear velocities (Vp, Vs).

> Note: This dataset does not include an SP (Spontaneous Potential) curve.

## Contents

### 1. `practical1_log_plot.py` — Composite Log Display & Anomaly Detection

Imports the well log data and produces a 5-track composite display:

- **Caliper** — borehole diameter, for identifying washouts/tight zones
- **Gamma Ray** — with a shale cutoff line (75 API) for lithology discrimination
- **Neutron–Density overlay** — the classic crossover plot used to spot gas effects and porosity zones
- **Sonic (Dt)** — compressional travel time
- **Resistivity** (log scale)

Anomalous zones are detected statistically (any curve beyond mean ± 2σ, sustained over at least 3 consecutive samples) and shaded across all tracks for easy visual correlation.

**Key output:** 9 anomalous zones identified, most notably **2064–2072 m** and **2205–2225 m**, where resistivity spikes coincide with neutron-density crossover — a classic hydrocarbon or tight-streak signature.

### 2. `practical2_petrophysics_calc.py` — Petrophysical & Elastic Property Calculation

Calculates the following directly from raw logs, then plots each against depth:

| Property | Formula |
|---|---|
| **Porosity** (density method) | `φ = (ρ_matrix − ρ_log) / (ρ_matrix − ρ_fluid)`, sandstone matrix = 2.65 g/cc, fresh water = 1.00 g/cc |
| **Shale Volume** | `Vsh = (GR_log − GR_min) / (GR_max − GR_min)` |
| **Permeability** | `k = 1000 · φ⁴` |
| **Shear Modulus** | `μ = ρ·Vs²` |
| **Bulk Modulus** | `K = ρ·(Vp² − 4/3·Vs²)` |
| **Young's Modulus** | `E = 9Kμ / (3K + μ)` |
| **Poisson's Ratio** | `ν = (Vp² − 2Vs²) / (2·(Vp² − Vs²))` |

Anomalous zones are flagged using the same statistical method as Practical 1.

**Key output:**
- `GR_min = 61.7869 API`, `GR_max = 120.5214 API` (matches the well's actual gamma ray range)
- Porosity ranges 12–70% (mean 35.8%), Shale Volume 0–100% (mean 38.1%)
- Computed elastic moduli closely match the pre-computed reference columns already present in the source spreadsheet, validating the implementation

## Requirements

```bash
pip install numpy pandas matplotlib openpyxl
```

## Usage

Place `KGD6A2_Combine.xlsx` in the same folder as the scripts (or edit `FILE_PATH` at the top of each script), then run:

```bash
python practical1_log_plot.py
python practical2_petrophysics_calc.py
```

Each script prints a summary to the console, saves its composite plot as a PNG, and displays it interactively.

## Outputs

- `practical1_log_plot.png` — 5-track composite log display with anomalous zones shaded
- `practical2_petrophysics_plot.png` — 7-track display of computed petrophysical and elastic properties with anomalous zones shaded

## Notes

Both scripts use a simple statistical outlier method (mean ± 2σ, sustained over ≥3 samples) for anomaly detection rather than fixed geological cutoffs, so the flagged zones reflect where the log response deviates most from the well's overall trend — useful as a first-pass screening tool before detailed geological interpretation.
