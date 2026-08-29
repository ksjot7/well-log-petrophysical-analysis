"""
Practical 1: Import well log data from Excel and plot log curves against
depth. Interprets lithology/formation character from curve response and
highlights anomalous (outlier) zones on all tracks.

Input file: KGD6A2_Combine.xlsx  (Sheet1 contains the continuous log data)

Curves plotted: Caliper, Gamma Ray, Neutron (NPHI) & Density (RHOB)
overlay, Sonic (Dt), and Resistivity.

Note: No SP (Spontaneous Potential) curve is present in this dataset,
so it is not included. If you obtain an SP curve for this well, add it
as an extra track using the same pattern as the other tracks below.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

FILE_PATH = "KGD6A2_Combine.xlsx"
SHEET_NAME = "Sheet1"


# -------------------------------------------------
# 1. Load data
# -------------------------------------------------
def load_log_data(path=FILE_PATH, sheet=SHEET_NAME):
    df = pd.read_excel(path, sheet_name=sheet)
    cols = ["Depth", "Caliper", "Gamma", "NPHI", "RHOB",
            "Dt(us/ft)", "SDt", "RES"]
    df = df[cols].dropna().reset_index(drop=True)
    return df


# -------------------------------------------------
# 2. Anomaly (outlier) detection
# -------------------------------------------------
def flag_anomalies(series, n_std=2.0):
    """Return a boolean mask marking values beyond mean +/- n_std*std."""
    mu, sigma = series.mean(), series.std()
    return (series < mu - n_std * sigma) | (series > mu + n_std * sigma)


def anomalous_depth_ranges(depth, mask, min_run=3):
    """
    Collapse a boolean mask into contiguous [start, end] depth ranges,
    keeping only runs of at least `min_run` consecutive samples so
    isolated single-point noise spikes are not reported as zones.
    """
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
# 3. Multi-track log plot
# -------------------------------------------------
def plot_logs(df):
    depth = df["Depth"]

    # Combine anomaly flags from all curves into one set of shaded zones
    anomaly_mask = np.zeros(len(df), dtype=bool)
    for col in ["Caliper", "Gamma", "NPHI", "RHOB", "Dt(us/ft)", "RES"]:
        anomaly_mask |= flag_anomalies(df[col]).to_numpy()
    anomaly_zones = anomalous_depth_ranges(depth.to_numpy(), anomaly_mask)

    fig, axes = plt.subplots(1, 5, figsize=(16, 10), sharey=True)
    fig.suptitle("Well Log Composite Display - KGD6A2", fontsize=14, y=0.995)

    # Track 1: Caliper
    ax = axes[0]
    ax.plot(df["Caliper"], depth, color="black", lw=0.8)
    ax.set_xlabel("Caliper (in)")
    ax.set_title("Caliper")
    ax.grid(alpha=0.3)

    # Track 2: Gamma Ray
    ax = axes[1]
    ax.plot(df["Gamma"], depth, color="green", lw=0.8)
    ax.axvline(75, color="grey", ls="--", lw=0.8, label="Shale cutoff (75 API)")
    ax.set_xlabel("Gamma Ray (API)")
    ax.set_title("Gamma Ray")
    ax.legend(fontsize=7, loc="upper right")
    ax.grid(alpha=0.3)

    # Track 3: Neutron-Density overlay
    ax = axes[2]
    ax.plot(df["NPHI"], depth, color="blue", lw=0.8, label="Neutron (NPHI)")
    ax.set_xlabel("Neutron Porosity (frac)", color="blue")
    ax.set_title("Neutron - Density")
    ax2 = ax.twiny()
    ax2.plot(df["RHOB"], depth, color="red", lw=0.8, label="Density (RHOB)")
    ax2.invert_xaxis()  # standard convention: density track reversed
    ax2.set_xlabel("Bulk Density (g/cc)", color="red")
    ax.grid(alpha=0.3)

    # Track 4: Sonic
    ax = axes[3]
    ax.plot(df["Dt(us/ft)"], depth, color="purple", lw=0.8)
    ax.set_xlabel("Sonic Dt (us/ft)")
    ax.set_title("Sonic")
    ax.grid(alpha=0.3)

    # Track 5: Resistivity (log scale)
    ax = axes[4]
    ax.plot(df["RES"], depth, color="darkorange", lw=0.8)
    ax.set_xscale("log")
    ax.set_xlabel("Resistivity (ohm.m)")
    ax.set_title("Resistivity")
    ax.grid(alpha=0.3, which="both")

    # Shade anomalous depth zones across every track
    for ax in axes:
        for (z_start, z_end) in anomaly_zones:
            ax.axhspan(z_start, z_end, color="yellow", alpha=0.3)

    axes[0].set_ylabel("Depth (m)")
    axes[0].invert_yaxis()  # depth increases downward

    plt.tight_layout(rect=[0, 0, 1, 0.98])
    plt.savefig("practical1_log_plot.png", dpi=150)
    plt.show()

    return anomaly_zones


# -------------------------------------------------
# 4. Main
# -------------------------------------------------
if __name__ == "__main__":
    df = load_log_data()
    zones = plot_logs(df)

    print("=== Practical 1: Well Log Interpretation ===")
    print(f"Depth range: {df['Depth'].min():.0f} - {df['Depth'].max():.0f} m")
    print(f"Number of samples: {len(df)}")
    print("\nAnomalous zones detected (any curve beyond mean +/- 2*std):")
    if zones:
        for (z1, z2) in zones:
            print(f"  {z1:.0f} m - {z2:.0f} m")
    else:
        print("  None detected.")
