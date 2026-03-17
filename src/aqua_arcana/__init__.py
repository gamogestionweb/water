"""
Aqua Arcana: The Hydrogen Bond Continuum
=========================================

A scientific Python library for cross-scale water science analysis.

Modules:
    constants   - Physical constants and conversion factors
    isotopes    - Stable isotope fractionation calculations
    anomalies   - Water anomaly database and correlation analysis
    hbond_network - Hydrogen bond network topology analysis
    visualization - Publication-quality figure styling
"""

from aqua_arcana.constants import CONSTANTS
from aqua_arcana.isotopes import (
    fractionation_factor_18O,
    fractionation_factor_D,
    delta_notation,
    rayleigh_distillation,
)
from aqua_arcana.anomalies import WaterAnomalyDatabase
from aqua_arcana.hbond_network import HBondNetwork

__version__ = "1.0.0"
__all__ = [
    "CONSTANTS",
    "fractionation_factor_18O",
    "fractionation_factor_D",
    "delta_notation",
    "rayleigh_distillation",
    "WaterAnomalyDatabase",
    "HBondNetwork",
]
