"""
Stable isotope fractionation calculations for water.

Implements equilibrium and kinetic fractionation for oxygen-18 and deuterium
in the water cycle. Core equations for paleoclimate reconstruction.

Key References:
    - Dansgaard, W. (1964) Tellus 16, 436-468
    - Majoube, M. (1971) J. Chim. Phys. 68, 1423-1436
    - Merlivat, L. & Jouzel, J. (1979) J. Geophys. Res. 84, 5029-5033
    - Horita, J. & Wesolowski, D.J. (1994) Geochim. Cosmochim. Acta 58, 3425-3437
"""

import numpy as np
from aqua_arcana.constants import CONSTANTS


def fractionation_factor_18O(T, phase_transition="liquid-vapor"):
    """
    Equilibrium fractionation factor for ¹⁸O/¹⁶O.

    Parameters
    ----------
    T : float or array_like
        Temperature in Kelvin.
    phase_transition : str
        'liquid-vapor' or 'ice-vapor'.

    Returns
    -------
    alpha : float or ndarray
        Fractionation factor α = R_condensate / R_vapor.

    References
    ----------
    Liquid-vapor: Horita & Wesolowski (1994) GCA 58, 3425-3437
        ln(α) = -7.685 + 6.7123(10³/T) - 1.6664(10⁶/T²) + 0.35041(10⁹/T³)
    Ice-vapor: Majoube (1971) J. Chim. Phys. 68, 1423-1436
        ln(α) = 11.839/T - 0.028224
    """
    T = np.asarray(T, dtype=float)

    if phase_transition == "liquid-vapor":
        # Horita & Wesolowski (1994), valid 273-473 K
        ln_alpha = (-7.685 + 6.7123e3 / T - 1.6664e6 / T**2
                    + 0.35041e9 / T**3) * 1e-3
    elif phase_transition == "ice-vapor":
        # Majoube (1971), valid 233-273 K
        ln_alpha = 11.839 / T - 0.028224
    else:
        raise ValueError(f"Unknown phase_transition: {phase_transition}")

    return np.exp(ln_alpha)


def fractionation_factor_D(T, phase_transition="liquid-vapor"):
    """
    Equilibrium fractionation factor for D/H (deuterium/hydrogen).

    Parameters
    ----------
    T : float or array_like
        Temperature in Kelvin.
    phase_transition : str
        'liquid-vapor' or 'ice-vapor'.

    Returns
    -------
    alpha : float or ndarray
        Fractionation factor α = R_condensate / R_vapor.

    References
    ----------
    Liquid-vapor: Horita & Wesolowski (1994) GCA 58, 3425-3437
        ln(α) = 1158.8(T³/10⁹) - 1620.1(T²/10⁶) + 794.84(T/10³)
                - 161.04 + 2.9992(10⁹/T³)
    Ice-vapor: Merlivat & Nief (1967) Tellus 19, 122-127
        ln(α) = 16288/T² - 0.0934
    """
    T = np.asarray(T, dtype=float)

    if phase_transition == "liquid-vapor":
        # Horita & Wesolowski (1994), valid 273-473 K
        ln_alpha = (1158.8 * T**3 / 1e12 - 1620.1 * T**2 / 1e9
                    + 794.84 * T / 1e6 - 161.04e-3
                    + 2.9992e6 / T**3)
    elif phase_transition == "ice-vapor":
        # Merlivat & Nief (1967)
        ln_alpha = 16288.0 / T**2 - 0.0934
    else:
        raise ValueError(f"Unknown phase_transition: {phase_transition}")

    return np.exp(ln_alpha)


def delta_notation(R_sample, R_standard=None, isotope="18O"):
    """
    Convert isotope ratio to delta notation (per mil, ‰).

    δ = (R_sample / R_standard - 1) × 1000

    Parameters
    ----------
    R_sample : float or array_like
        Isotope ratio of the sample.
    R_standard : float, optional
        Isotope ratio of the standard. Defaults to VSMOW.
    isotope : str
        '18O' or 'D' to select VSMOW standard.

    Returns
    -------
    delta : float or ndarray
        Delta value in per mil (‰).

    References
    ----------
    Craig, H. (1961) Science 133, 1702-1703 (delta notation definition)
    """
    if R_standard is None:
        if isotope == "18O":
            R_standard = CONSTANTS.R_18O_VSMOW
        elif isotope == "D":
            R_standard = CONSTANTS.R_D_VSMOW
        else:
            raise ValueError(f"Unknown isotope: {isotope}. Use '18O' or 'D'.")

    R_sample = np.asarray(R_sample, dtype=float)
    return (R_sample / R_standard - 1.0) * 1000.0


def rayleigh_distillation(f, alpha, delta_0=0.0):
    """
    Rayleigh distillation model for progressive isotope fractionation.

    Models the evolution of isotopic composition during evaporation or
    condensation as the remaining fraction of the reservoir decreases.

    δ_remaining = (1 + δ_0/1000) × f^(α-1) × 1000 - 1000

    Parameters
    ----------
    f : float or array_like
        Remaining fraction of the reservoir (0 < f ≤ 1).
    alpha : float
        Fractionation factor (α > 1 means heavy isotope preferentially
        enters condensate).
    delta_0 : float
        Initial delta value in per mil (‰). Default is 0 (VSMOW).

    Returns
    -------
    delta_remaining : float or ndarray
        Delta value of the remaining vapor/liquid in per mil (‰).
    delta_condensate : float or ndarray
        Instantaneous delta value of the condensate in per mil (‰).

    References
    ----------
    Dansgaard, W. (1964) Tellus 16, 436-468 (Rayleigh model for precipitation)
    Rayleigh, Lord (1902) Phil. Mag. 4, 521-537 (original distillation equation)
    """
    f = np.asarray(f, dtype=float)

    R0_ratio = 1.0 + delta_0 / 1000.0

    # Remaining reservoir
    delta_remaining = R0_ratio * f ** (alpha - 1) * 1000.0 - 1000.0

    # Instantaneous condensate (product)
    delta_condensate = alpha * (delta_remaining + 1000.0) - 1000.0

    return delta_remaining, delta_condensate


def deuterium_excess(delta_D, delta_18O):
    """
    Calculate deuterium excess (d-excess).

    d = δD - 8 × δ¹⁸O

    Deuterium excess is a second-order parameter sensitive to kinetic
    effects during evaporation, particularly sea surface temperature
    and relative humidity at the moisture source.

    Parameters
    ----------
    delta_D : float or array_like
        δD value in per mil (‰).
    delta_18O : float or array_like
        δ¹⁸O value in per mil (‰).

    Returns
    -------
    d_excess : float or ndarray
        Deuterium excess in per mil (‰).

    References
    ----------
    Dansgaard, W. (1964) Tellus 16, 436-468 (defined d-excess)
    Merlivat, L. & Jouzel, J. (1979) J. Geophys. Res. 84, 5029-5033
    """
    return np.asarray(delta_D) - 8.0 * np.asarray(delta_18O)


def temperature_from_delta18O(delta_18O, calibration="dansgaard"):
    """
    Estimate temperature from δ¹⁸O using empirical calibrations.

    Parameters
    ----------
    delta_18O : float or array_like
        δ¹⁸O value in per mil (‰).
    calibration : str
        'dansgaard' : T = 1.5 × δ¹⁸O + 20.4 (Greenland precipitation)
        'jouzel'    : T = 1/(0.01667) × (δD/8 + offset) (Antarctic)

    Returns
    -------
    T : float or ndarray
        Temperature estimate in °C.

    References
    ----------
    Dansgaard, W. (1964) Tellus 16, 436-468
        δ¹⁸O = 0.695T - 13.6 → T = (δ¹⁸O + 13.6) / 0.695
    """
    delta_18O = np.asarray(delta_18O, dtype=float)

    if calibration == "dansgaard":
        # Dansgaard (1964) spatial calibration
        return (delta_18O + 13.6) / 0.695
    else:
        raise ValueError(f"Unknown calibration: {calibration}")


def partition_function_ratio(T, nu_light, nu_heavy):
    """
    Calculate reduced partition function ratio for isotope fractionation.

    Uses the Bigeleisen-Mayer equation (simplified harmonic oscillator):
        (s/s') × f = Π_i [u_i' / u_i] × [exp(-u_i'/2) / exp(-u_i/2)]
                      × [(1-exp(-u_i)) / (1-exp(-u_i'))]

    where u_i = hν_i / (k_B T)

    Parameters
    ----------
    T : float or array_like
        Temperature in Kelvin.
    nu_light : array_like
        Vibrational frequencies of light isotopologue [cm⁻¹].
    nu_heavy : array_like
        Vibrational frequencies of heavy isotopologue [cm⁻¹].

    Returns
    -------
    rpfr : float or ndarray
        Reduced partition function ratio.

    References
    ----------
    Bigeleisen, J. & Mayer, M.G. (1947) J. Chem. Phys. 15, 261-267
    Urey, H.C. (1947) J. Chem. Soc. (London) 562-581
    """
    T = np.asarray(T, dtype=float)
    nu_light = np.asarray(nu_light)
    nu_heavy = np.asarray(nu_heavy)

    # Convert cm⁻¹ to u = hν/(k_B T)
    # h*c = 6.626e-34 * 2.998e10 cm/s = 1.9864e-23 J·cm
    hc_over_kB = 1.4388  # cm·K (hc/k_B in CGS-compatible units)

    rpfr = np.ones_like(T)
    for nu_l, nu_h in zip(nu_light, nu_heavy):
        u_l = hc_over_kB * nu_l / T
        u_h = hc_over_kB * nu_h / T

        factor = (u_h / u_l
                  * np.exp(-u_h / 2) / np.exp(-u_l / 2)
                  * (1 - np.exp(-u_l)) / (1 - np.exp(-u_h)))
        rpfr *= factor

    return rpfr
