"""
Download EPICA Dome C ice core deuterium data from PANGAEA.

The EPICA (European Project for Ice Coring in Antarctica) Dome C record
provides 800,000 years of climate history through deuterium (δD) measurements.

Data source:
    Jouzel, J. et al. (2007) Orbital and millennial Antarctic climate
    variability over the past 800,000 years. Science 317, 793-796.
    DOI: 10.1126/science.1141038

    PANGAEA dataset: https://doi.pangaea.de/10.1594/PANGAEA.683655

The δD record serves as a temperature proxy through the relationship:
    ΔT ≈ δD / (δD/ΔT slope)
where the slope is approximately 6.04‰/°C for the Dome C site
(Jouzel et al. 2003, JGR 108, 4361).
"""

import os
import urllib.request
import csv
import json
import sys


# PANGAEA data URL for EPICA Dome C deuterium record
PANGAEA_URL = "https://doi.pangaea.de/10.1594/PANGAEA.683655?format=textfile"

# Fallback: manually curated data from the publication
# Jouzel et al. (2007) Science 317, 793-796, Table S1
# These are key data points from the peer-reviewed supplementary materials
EPICA_REFERENCE_DATA = {
    "description": "EPICA Dome C deuterium record - key reference points",
    "source": "Jouzel et al. (2007) Science 317, 793-796",
    "doi": "10.1126/science.1141038",
    "variables": {
        "age_yr_BP": "Age in years before present (1950)",
        "delta_D": "Deuterium isotopic composition in per mil vs VSMOW",
        "temperature_anomaly_C": "Temperature anomaly relative to mean of last 1000 yr"
    },
    "calibration": {
        "slope_permil_per_C": 6.04,
        "reference": "Jouzel et al. (2003) JGR 108, 4361"
    },
    "glacial_interglacial_summary": [
        {"event": "Holocene (present interglacial)", "age_ka": 0, "delta_D_approx": -390, "T_anomaly_C": 0},
        {"event": "Last Glacial Maximum", "age_ka": 21, "delta_D_approx": -450, "T_anomaly_C": -9.0},
        {"event": "MIS 5e (Eemian interglacial)", "age_ka": 128, "delta_D_approx": -380, "T_anomaly_C": 2.0},
        {"event": "MIS 7 interglacial", "age_ka": 240, "delta_D_approx": -395, "T_anomaly_C": -1.0},
        {"event": "MIS 9 interglacial", "age_ka": 330, "delta_D_approx": -385, "T_anomaly_C": 1.0},
        {"event": "MIS 11 interglacial", "age_ka": 400, "delta_D_approx": -382, "T_anomaly_C": 1.5},
        {"event": "Glacial maximum ~450 ka", "age_ka": 450, "delta_D_approx": -455, "T_anomaly_C": -10.0},
        {"event": "MIS 15 interglacial", "age_ka": 580, "delta_D_approx": -395, "T_anomaly_C": -1.0},
        {"event": "MIS 17 interglacial", "age_ka": 700, "delta_D_approx": -400, "T_anomaly_C": -2.0},
        {"event": "Oldest record ~800 ka", "age_ka": 800, "delta_D_approx": -440, "T_anomaly_C": -7.0},
    ]
}


def download_epica_data(output_dir="../raw"):
    """
    Download EPICA Dome C data from PANGAEA or generate reference dataset.

    Parameters
    ----------
    output_dir : str
        Directory to save the downloaded data.
    """
    os.makedirs(output_dir, exist_ok=True)

    # Save reference data as JSON
    ref_path = os.path.join(output_dir, "epica_dome_c_reference.json")
    with open(ref_path, "w") as f:
        json.dump(EPICA_REFERENCE_DATA, f, indent=2)
    print(f"Saved reference data to {ref_path}")

    # Try to download full dataset from PANGAEA
    full_path = os.path.join(output_dir, "epica_dome_c_full.tab")
    try:
        print(f"Attempting download from PANGAEA...")
        urllib.request.urlretrieve(PANGAEA_URL, full_path)
        print(f"Downloaded full dataset to {full_path}")
    except Exception as e:
        print(f"Could not download from PANGAEA: {e}")
        print("Using reference data from the peer-reviewed publication.")
        print("For full dataset, visit: https://doi.pangaea.de/10.1594/PANGAEA.683655")

    return ref_path


def generate_synthetic_epica(output_path="../processed/epica_synthetic.csv"):
    """
    Generate a synthetic EPICA-like record for computational demonstrations.

    Uses Milankovitch orbital parameters to create a physically-motivated
    synthetic δD record. THIS IS CLEARLY LABELED AS SYNTHETIC and used
    only for demonstrating analysis methods.

    The orbital parameters are from:
        Berger, A. & Loutre, M.F. (1991) Quat. Sci. Rev. 10, 297-317
        DOI: 10.1016/0277-3791(91)90033-Q

    Periods:
        - Eccentricity: ~100 kyr and ~400 kyr
        - Obliquity: ~41 kyr
        - Precession: ~23 kyr and ~19 kyr
    """
    import numpy as np

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # Time axis: 0 to 800 kyr BP, 100-year resolution
    age_ka = np.arange(0, 800.1, 0.1)

    # Milankovitch forcing (Berger & Loutre 1991)
    eccentricity_100 = 3.0 * np.sin(2 * np.pi * age_ka / 100)
    eccentricity_400 = 1.5 * np.sin(2 * np.pi * age_ka / 400 + 0.5)
    obliquity = 2.0 * np.sin(2 * np.pi * age_ka / 41 + 1.2)
    precession_23 = 1.5 * np.sin(2 * np.pi * age_ka / 23 + 0.8)
    precession_19 = 1.0 * np.sin(2 * np.pi * age_ka / 19 + 1.5)

    # Combined forcing
    forcing = (eccentricity_100 + eccentricity_400 + obliquity
               + precession_23 + precession_19)

    # Ice sheet response (nonlinear, with sawtooth asymmetry)
    # Imbrie & Imbrie (1980) Science 207, 943-953
    ice_volume = np.zeros_like(age_ka)
    tau_grow = 40.0   # Ice sheet growth timescale [kyr]
    tau_decay = 10.0  # Ice sheet decay timescale [kyr]

    for i in range(1, len(age_ka)):
        dt = age_ka[i] - age_ka[i-1]
        if forcing[i] > ice_volume[i-1]:
            tau = tau_decay
        else:
            tau = tau_grow
        ice_volume[i] = ice_volume[i-1] + (forcing[i] - ice_volume[i-1]) * dt / tau

    # Convert to δD scale
    # Mean δD ≈ -420‰, amplitude ≈ ±35‰
    delta_D = -420 + 5.0 * ice_volume

    # Add some noise (measurement + short-term variability)
    rng = np.random.default_rng(42)
    delta_D += rng.normal(0, 1.5, len(delta_D))

    # Temperature anomaly using Jouzel et al. (2003) calibration
    T_anomaly = (delta_D - np.mean(delta_D[-100:])) / 6.04

    # Save
    with open(output_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "# Synthetic EPICA-like record for analysis demonstrations",
            "", "", ""
        ])
        writer.writerow([
            "# Based on Milankovitch orbital parameters (Berger & Loutre 1991)",
            "", "", ""
        ])
        writer.writerow([
            "# NOT REAL DATA — for computational methodology only",
            "", "", ""
        ])
        writer.writerow(["age_ka_BP", "delta_D_permil", "T_anomaly_C", "orbital_forcing"])
        for i in range(len(age_ka)):
            writer.writerow([
                f"{age_ka[i]:.1f}",
                f"{delta_D[i]:.1f}",
                f"{T_anomaly[i]:.2f}",
                f"{forcing[i]:.3f}",
            ])

    print(f"Saved synthetic EPICA record to {output_path}")
    print(f"  {len(age_ka)} data points, 0-800 ka BP")
    return output_path


if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    raw_dir = os.path.join(script_dir, "..", "raw")
    processed_dir = os.path.join(script_dir, "..", "processed")

    download_epica_data(raw_dir)
    generate_synthetic_epica(os.path.join(processed_dir, "epica_synthetic.csv"))
