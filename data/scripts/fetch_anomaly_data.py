"""
Compile water anomaly property data from peer-reviewed sources.

All numerical values are from published, peer-reviewed sources.
Each data point includes its literature reference and DOI.

Primary sources:
    - Wagner & Pruss (2002) IAPWS-95 formulation. J. Phys. Chem. Ref. Data 31, 387-535
      DOI: 10.1063/1.1461829
    - Kell, G.S. (1975) Density, thermal expansivity, and compressibility of liquid
      water from 0° to 150°C. J. Chem. Eng. Data 20, 97-105
      DOI: 10.1021/je60064a005
    - Angell, C.A. et al. (1982) J. Phys. Chem. 86, 998-1002
      DOI: 10.1021/j100395a032
    - Speedy, R.J. & Angell, C.A. (1976) J. Chem. Phys. 65, 851-858
      DOI: 10.1063/1.433153
"""

import json
import os
import csv


def compile_thermodynamic_properties():
    """
    Compile temperature-dependent thermodynamic properties of liquid water.

    All values from IAPWS-95 (Wagner & Pruss 2002) unless noted.
    """
    # Temperature [°C], Density [kg/m³], Cp [J/(kg·K)], κT [10⁻⁶/bar],
    # Surface tension [mN/m], Viscosity [mPa·s]
    # Sources: IAPWS-95, Kell (1975), Vargaftik (1983), Kestin (1978)
    properties = {
        "description": "Thermodynamic properties of liquid water at 1 atm",
        "sources": [
            {
                "short": "IAPWS-95",
                "full": "Wagner, W. & Pruss, A. (2002) J. Phys. Chem. Ref. Data 31, 387-535",
                "doi": "10.1063/1.1461829",
                "properties": ["density", "Cp", "compressibility"]
            },
            {
                "short": "Kell1975",
                "full": "Kell, G.S. (1975) J. Chem. Eng. Data 20, 97-105",
                "doi": "10.1021/je60064a005",
                "properties": ["density"]
            },
            {
                "short": "Vargaftik1983",
                "full": "Vargaftik, N.B. et al. (1983) J. Phys. Chem. Ref. Data 12, 817-820",
                "doi": "10.1063/1.555688",
                "properties": ["surface_tension"]
            },
            {
                "short": "Kestin1978",
                "full": "Kestin, J. et al. (1978) J. Phys. Chem. Ref. Data 7, 941-948",
                "doi": "10.1063/1.555581",
                "properties": ["viscosity"]
            },
        ],
        "columns": ["T_C", "density_kg_m3", "Cp_J_kgK", "kappa_T_1e6_per_bar",
                     "gamma_mN_m", "eta_mPa_s"],
        "data": [
            [0, 999.84, 4217.6, 50.89, 75.6, 1.793],
            [4, 999.97, 4204.6, 49.18, 75.0, 1.567],
            [10, 999.70, 4192.1, 47.81, 74.2, 1.307],
            [15, 999.10, 4185.5, 46.70, 73.5, 1.138],
            [20, 998.21, 4181.8, 45.90, 72.8, 1.002],
            [25, 997.05, 4181.3, 45.25, 72.0, 0.890],
            [30, 995.65, 4178.4, 44.77, 71.2, 0.798],
            [35, 994.03, 4178.0, 44.24, 70.4, 0.719],
            [40, 992.22, 4178.5, 44.17, 69.6, 0.653],
            [45, 990.21, 4180.1, 44.18, 68.7, 0.596],
            [50, 988.04, 4181.0, 44.24, 67.9, 0.547],
            [60, 983.20, 4184.1, 44.72, 66.2, 0.467],
            [70, 977.78, 4189.5, 45.59, 64.4, 0.404],
            [80, 971.82, 4196.6, 46.82, 62.6, 0.354],
            [90, 965.35, 4205.0, 48.40, 60.8, 0.315],
            [100, 958.37, 4215.7, 50.32, 58.9, 0.282],
        ],
    }
    return properties


def compile_comparison_with_hydrides():
    """
    Compile boiling/melting points of group 16 hydrides for anomaly demonstration.

    Source: CRC Handbook of Chemistry and Physics, 97th ed. (2016-2017)
    Haynes, W.M. (ed.) CRC Press. ISBN: 978-1498754286
    """
    hydrides = {
        "description": "Boiling and melting points of group 16 hydrides",
        "source": "CRC Handbook of Chemistry and Physics, 97th ed. (2016-2017)",
        "doi": "10.1201/9781315380476",
        "data": [
            {"molecule": "H₂O", "M_g_mol": 18.015, "Tb_C": 100.0, "Tm_C": 0.0,
             "period": 2, "group": 16},
            {"molecule": "H₂S", "M_g_mol": 34.081, "Tb_C": -60.3, "Tm_C": -85.5,
             "period": 3, "group": 16},
            {"molecule": "H₂Se", "M_g_mol": 80.976, "Tb_C": -41.3, "Tm_C": -65.7,
             "period": 4, "group": 16},
            {"molecule": "H₂Te", "M_g_mol": 129.616, "Tb_C": -2.0, "Tm_C": -49.0,
             "period": 5, "group": 16},
        ],
        "note": "H₂O boiling point is ~180°C higher than predicted by the "
                "group trend, demonstrating the anomalous effect of hydrogen bonding."
    }
    return hydrides


def compile_ice_phases():
    """
    Compile known ice crystal phases with their P-T stability ranges.

    Source: Salzmann, C.G. (2019) Advances in the experimental exploration
    of water's phase diagram. J. Chem. Phys. 150, 060301.
    DOI: 10.1063/1.5085163
    """
    ice_phases = {
        "description": "Known crystalline phases of ice",
        "source": "Salzmann, C.G. (2019) J. Chem. Phys. 150, 060301",
        "doi": "10.1063/1.5085163",
        "phases": [
            {"name": "Ice Ih", "crystal_system": "Hexagonal",
             "proton_ordered": False, "density_g_cm3": 0.917,
             "P_range_GPa": "0-0.2", "T_range_K": "<273",
             "note": "Ordinary ice, only naturally occurring phase on Earth's surface"},
            {"name": "Ice Ic", "crystal_system": "Cubic",
             "proton_ordered": False, "density_g_cm3": 0.917,
             "P_range_GPa": "~0", "T_range_K": "<160",
             "note": "Cubic stacking variant, found in upper atmosphere"},
            {"name": "Ice II", "crystal_system": "Rhombohedral",
             "proton_ordered": True, "density_g_cm3": 1.17,
             "P_range_GPa": "0.2-0.5", "T_range_K": "<250"},
            {"name": "Ice III", "crystal_system": "Tetragonal",
             "proton_ordered": False, "density_g_cm3": 1.14,
             "P_range_GPa": "0.2-0.35", "T_range_K": "240-260"},
            {"name": "Ice V", "crystal_system": "Monoclinic",
             "proton_ordered": False, "density_g_cm3": 1.23,
             "P_range_GPa": "0.35-0.6", "T_range_K": "220-270"},
            {"name": "Ice VI", "crystal_system": "Tetragonal",
             "proton_ordered": False, "density_g_cm3": 1.31,
             "P_range_GPa": "0.6-2.2", "T_range_K": "130-355"},
            {"name": "Ice VII", "crystal_system": "Cubic",
             "proton_ordered": False, "density_g_cm3": 1.65,
             "P_range_GPa": "2.2-60", "T_range_K": "<715",
             "note": "Found as inclusions in natural diamonds (Tschauner et al. 2018 Science)"},
            {"name": "Ice X", "crystal_system": "Cubic",
             "proton_ordered": True, "density_g_cm3": 2.51,
             "P_range_GPa": "60-150", "T_range_K": "<300",
             "note": "Symmetric hydrogen bonds — protons centered between oxygens"},
            {"name": "Ice XVIII", "crystal_system": "BCC/FCC",
             "proton_ordered": False, "density_g_cm3": ">5",
             "P_range_GPa": ">20", "T_range_K": ">2000",
             "note": "Superionic: oxygen lattice with fluid protons. "
                     "Millot et al. (2019) Nature 569, 251-255"},
        ],
    }
    return ice_phases


def save_all_data(output_dir="../processed"):
    """Save all compiled data as JSON files."""
    os.makedirs(output_dir, exist_ok=True)

    datasets = {
        "water_thermodynamic_properties.json": compile_thermodynamic_properties(),
        "hydride_comparison.json": compile_comparison_with_hydrides(),
        "ice_phases.json": compile_ice_phases(),
    }

    for filename, data in datasets.items():
        filepath = os.path.join(output_dir, filename)
        with open(filepath, "w") as f:
            json.dump(data, f, indent=2)
        print(f"Saved {filepath}")

    return list(datasets.keys())


if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    processed_dir = os.path.join(script_dir, "..", "processed")
    save_all_data(processed_dir)
