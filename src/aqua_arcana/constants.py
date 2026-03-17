"""
Physical constants and conversion factors for water science.

All values from CODATA 2018 recommended values and IAPWS standards.
References:
    - Tiesinga et al. (2021) Rev. Mod. Phys. 93, 025010 (CODATA 2018)
    - IAPWS-95: Wagner & Pruss (2002) J. Phys. Chem. Ref. Data 31, 387-535
"""

import numpy as np


class _Constants:
    """Immutable physical constants for water science calculations."""

    # Fundamental constants (CODATA 2018)
    k_B = 1.380649e-23          # Boltzmann constant [J/K]
    h = 6.62607015e-34          # Planck constant [J·s]
    hbar = 1.054571817e-34      # Reduced Planck constant [J·s]
    N_A = 6.02214076e23         # Avogadro number [mol⁻¹]
    R = 8.314462618             # Gas constant [J/(mol·K)]
    c = 299792458.0             # Speed of light [m/s]

    # Water molecule properties
    M_H2O = 18.01528e-3        # Molar mass H₂¹⁶O [kg/mol]
    M_HDO = 19.02142e-3        # Molar mass HD¹⁶O [kg/mol]
    M_H2O18 = 20.01481e-3     # Molar mass H₂¹⁸O [kg/mol]

    # Water molecule geometry (equilibrium, gas phase)
    # Benedict et al. (1956) J. Chem. Phys. 24, 1139
    r_OH = 0.9572e-10          # O-H bond length [m]
    theta_HOH = 104.52         # H-O-H angle [degrees]
    theta_HOH_rad = np.radians(104.52)

    # Dipole moment
    # Clough et al. (1973) J. Chem. Phys. 59, 2254
    mu_water = 1.8546           # Electric dipole moment [Debye]
    mu_water_SI = 6.186e-30    # Electric dipole moment [C·m]

    # Vibrational frequencies (gas phase, cm⁻¹)
    # Benedict et al. (1956)
    nu1_H2O = 3657.05          # Symmetric stretch [cm⁻¹]
    nu2_H2O = 1594.75          # Bending mode [cm⁻¹]
    nu3_H2O = 3755.93          # Asymmetric stretch [cm⁻¹]

    nu1_HDO = 2726.73          # OD stretch in HDO [cm⁻¹]
    nu2_HDO = 1402.20          # Bending in HDO [cm⁻¹]
    nu3_HDO = 3707.47          # OH stretch in HDO [cm⁻¹]

    # Thermodynamic properties at standard conditions (298.15 K, 1 atm)
    # IAPWS-95: Wagner & Pruss (2002)
    T_triple = 273.16          # Triple point temperature [K]
    P_triple = 611.657         # Triple point pressure [Pa]
    T_critical = 647.096       # Critical temperature [K]
    P_critical = 22.064e6      # Critical pressure [Pa]
    rho_critical = 322.0       # Critical density [kg/m³]

    T_boil = 373.15            # Normal boiling point [K]
    T_density_max = 277.13     # Temperature of max density [K] (3.98°C)

    rho_ice_Ih = 916.7         # Density of ice Ih at 0°C [kg/m³]
    rho_water_0C = 999.84      # Density of water at 0°C [kg/m³]
    rho_water_4C = 999.97      # Density of water at 3.98°C [kg/m³]
    rho_water_25C = 997.05     # Density of water at 25°C [kg/m³]

    Cp_water = 4181.3          # Specific heat at 25°C [J/(kg·K)]
    Cp_ice = 2090.0            # Specific heat of ice at 0°C [J/(kg·K)]

    Lv_water = 2.257e6         # Latent heat of vaporization at 100°C [J/kg]
    Lf_water = 3.337e5         # Latent heat of fusion at 0°C [J/kg]
    Ls_water = 2.834e6         # Latent heat of sublimation at 0°C [J/kg]

    gamma_water = 0.07197      # Surface tension at 25°C [N/m]
    epsilon_water = 78.4       # Dielectric constant at 25°C

    # Hydrogen bond properties
    # Isaacs et al. (1999) Phys. Rev. Lett. 82, 600
    E_Hbond = 23.3e3 / N_A    # H-bond energy ~23.3 kJ/mol [J per bond]
    E_Hbond_kJmol = 23.3      # H-bond energy [kJ/mol]
    r_Hbond = 1.97e-10         # O-H···O hydrogen bond length [m]
    r_OO = 2.76e-10            # O···O distance in liquid water [m]

    # Isotope standards
    # Vienna Standard Mean Ocean Water (VSMOW)
    # Baertschi (1976), De Wit et al. (1980)
    R_18O_VSMOW = 2005.20e-6  # ¹⁸O/¹⁶O ratio in VSMOW
    R_D_VSMOW = 155.76e-6     # D/H ratio in VSMOW

    # Clausius-Clapeyron scaling
    # Held & Soden (2006) J. Climate 19, 5686
    CC_scaling = 0.07          # ~7% per K increase in saturation vapor pressure

    # Astronomical
    M_ocean = 1.335e21         # Mass of Earth's oceans [kg]
    V_ocean = 1.335e18         # Volume of Earth's oceans [m³]
    water_Earth_surface = 0.71  # Fraction of Earth's surface covered by water


CONSTANTS = _Constants()
