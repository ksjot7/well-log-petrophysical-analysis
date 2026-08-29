"""
Practical 2: Calculate Porosity, Permeability, Shale Volume, Young's
Modulus, Shear Modulus, Bulk Modulus and Poisson's Ratio from well log
curves, plot each against depth, and identify anomalous zones.

Input file: KGD6A2_Combine.xlsx  (Sheet1 contains the continuous log data)

Formulas used (as derived in the practical write-up):

  Density porosity:   phi = (rho_matrix - rho_log) / (rho_matrix - rho_fluid)
                       rho_matrix (sandstone) = 2.65 g/cc
                       rho_fluid  (fresh water) = 1.00 g/cc

  Shale volume:        Vsh = (GR_log - GR_min) / (GR_max - GR_min)
                        GR_min, GR_max taken from the log's own range

  Permeability:         k = 1000 * phi^4

  Elastic moduli (from Vp, Vs, and bulk density RHOB):
      Shear modulus:    mu = rho * Vs^2
      Bulk modulus:     K  = rho * (Vp^2 - (4/3)*Vs^2)
      Young's modulus:  E  = 9*K*mu / (3*K + mu)
      Poisson's ratio:  nu = (Vp^2 - 2*Vs^2) / (2*(Vp^2 - Vs^2))
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

FILE_PATH = "KGD6A2_Combine.xlsx"
SHEET_NAME = "Sheet1"

RHO_MATRIX = 2.65   # g/cc, sandstone matrix
RHO_FLUID = 1.00    # g/cc, fresh water


# -------------------------------------------------
# 1. Load data
# -------------------------------------------------
def load_log_data(path=FILE_PATH, sheet=SHEET_NAME):
    df = pd.read_excel(path, sheet_name=sheet)
    cols = ["Depth", "Gamma", "RHOB", "Vp(m/s)", "Vs(m/s)"]
    df = df[cols].dropna().reset_index(drop=True)
    return df


# -------------------------------------------------
# 2. Petrophysical calculations
# -------------------------------------------------
def compute_porosity(rhob, rho_matrix=RHO_MATRIX, rho_fluid=RHO_FLUID):
    return (rho_matrix - rhob) / (rho_matrix - rho_fluid)


def compute_shale_volume(gr):
    gr_min, gr_max = gr.min(), gr.max()
    return (gr - gr_min) / (gr_max - gr_min), gr_min, gr_max


def compute_permeability(porosity):
    return 1000 * porosity**4


def compute_elastic_moduli(vp, vs, rhob):
    """vp, vs in m/s; rhob in g/cc (converted to kg/m3 internally)."""
    rho = rhob * 1000.0  # g/cc -> kg/m3
    mu = rho * vs**2                              # Shear modulus (Pa)
    K = rho * (vp**2 - (4.0 / 3.0) * vs**2)        # Bulk modulus (Pa)
    E = 9 * K * mu / (3 * K + mu)                  # Young's modulus (Pa)
    nu = (vp**2 - 2 * vs**2) / (2 * (vp**2 - vs**2))  # Poisson's ratio (-)
    # Convert moduli to GPa for readability
    return mu / 1e9, K / 1e9, E / 1e9, nu


# -------------------------------------------------
# 3. Anomaly detection (same approach as Practical 1)
# -------------------------------------------------
def flag_anomalies(series, n_std=2.0):
    mu, sigma = series.mean(), series.std()
    return (series < mu - n_std * sigma) | (series > mu + n_std * sigma)


def anomalous_depth_ranges(depth, mask, min_run=3):
    ranges = []
    in_zone = False
    start = None
    run_len = 0
    prev_d = None
    for d, flag in zip(depth, mask):
        if flag:
            if not in_zone:
                start = d
                in_zone = True
                run_len = 0
            run_len += 1
        else:
            if in_zone:
                if run_len >= min_run:
                    ranges.append((start, prev_d))
                in_zone = False
        prev_d = d
    if in_zone and run_len >= min_run:
        ranges.append((start, prev_d))
    return ranges


# -------------------------------------------------
# 4. Plot all computed parameters vs depth
# -------------------------------------------------
def plot_parameters(df):
    depth = df["Depth"]
    params = ["Porosity", "Shale Volume", "Permeability (mD)",
              "Young's Modulus (GPa)", "Shear Modulus (GPa)",
              "Bulk Modulus (GPa)", "Poisson's Ratio"]

    anomaly_mask = np.zeros(len(df), dtype=bool)
    for p in params:
        anomaly_mask |= flag_anomalies(df[p]).to_numpy()
    anomaly_zones = anomalous_depth_ranges(depth.to_numpy(), anomaly_mask)

    fig, axes = plt.subplots(1, len(params), figsize=(18, 10), sharey=True)
    fig.suptitle("Computed Petrophysical & Elastic Properties - KGD6A2",
                 fontsize=14, y=0.995)

    colors = ["teal", "brown", "black", "crimson",
              "darkorange", "navy", "seagreen"]

    for ax, p, c in zip(axes, params, colors):
        ax.plot(df[p], depth, color=c, lw=0.8)
        ax.set_xlabel(p, fontsize=8)
        ax.grid(alpha=0.3)
        if "Permeability" in p:
            ax.set_xscale("log")
        for (z1, z2) in anomaly_zones:
            ax.axhspan(z1, z2, color="yellow", alpha=0.3)

    axes[0].set_ylabel("Depth (m)")
    axes[0].invert_yaxis()

    plt.tight_layout(rect=[0, 0, 1, 0.98])
    plt.savefig("practical2_petrophysics_plot.png", dpi=150)
    plt.show()

    return anomaly_zones


# -------------------------------------------------
# 5. Main
# -------------------------------------------------
if __name__ == "__main__":
    df = load_log_data()

    df["Porosity"] = compute_porosity(df["RHOB"])
    df["Shale Volume"], gr_min, gr_max = compute_shale_volume(df["Gamma"])
    df["Permeability (mD)"] = compute_permeability(df["Porosity"])
    mu, K, E, nu = compute_elastic_moduli(df["Vp(m/s)"], df["Vs(m/s)"], df["RHOB"])
    df["Shear Modulus (GPa)"] = mu
    df["Bulk Modulus (GPa)"] = K
    df["Young's Modulus (GPa)"] = E
    df["Poisson's Ratio"] = nu

    print("=== Practical 2: Petrophysical & Elastic Property Calculation ===")
    print(f"GR_min = {gr_min:.4f} API, GR_max = {gr_max:.4f} API")
    print(f"Matrix density (sandstone) = {RHO_MATRIX} g/cc, "
          f"Fluid density (fresh water) = {RHO_FLUID} g/cc\n")

    summary_cols = ["Porosity", "Shale Volume", "Permeability (mD)",
                     "Young's Modulus (GPa)", "Shear Modulus (GPa)",
                     "Bulk Modulus (GPa)", "Poisson's Ratio"]
    print(df[summary_cols].describe().loc[["mean", "min", "max"]].round(4))

    zones = plot_parameters(df)
    print("\nAnomalous zones detected (any parameter beyond mean +/- 2*std, "
          "sustained over >= 3 samples):")
    if zones:
        for (z1, z2) in zones:
            print(f"  {z1:.0f} m - {z2:.0f} m")
    else:
        print("  None detected.")
