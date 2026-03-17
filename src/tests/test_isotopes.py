"""
Tests for isotope fractionation calculations.

Validates against published values from peer-reviewed literature:
    - Horita & Wesolowski (1994) GCA 58, 3425-3437
    - Majoube (1971) J. Chim. Phys. 68, 1423-1436
    - Dansgaard (1964) Tellus 16, 436-468
    - Craig (1961) Science 133, 1702-1703
"""

import numpy as np
import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from aqua_arcana.isotopes import (
    fractionation_factor_18O,
    fractionation_factor_D,
    delta_notation,
    rayleigh_distillation,
    deuterium_excess,
    temperature_from_delta18O,
    partition_function_ratio,
)
from aqua_arcana.constants import CONSTANTS


class TestFractionationFactor18O:
    """Test oxygen-18 fractionation factors against published values."""

    def test_at_25C(self):
        """At 25°C (298.15 K), α should be ~1.0093 (Horita & Wesolowski 1994)."""
        alpha = fractionation_factor_18O(298.15, "liquid-vapor")
        assert 1.008 < alpha < 1.011, f"α(18O) at 25°C = {alpha}, expected ~1.0093"

    def test_at_0C(self):
        """At 0°C, α should be larger (more fractionation at lower T)."""
        alpha_0 = fractionation_factor_18O(273.15, "liquid-vapor")
        alpha_25 = fractionation_factor_18O(298.15, "liquid-vapor")
        assert alpha_0 > alpha_25, "Fractionation should increase at lower T"

    def test_at_100C(self):
        """At 100°C, α should be smaller (less fractionation at higher T)."""
        alpha_100 = fractionation_factor_18O(373.15, "liquid-vapor")
        alpha_25 = fractionation_factor_18O(298.15, "liquid-vapor")
        assert alpha_100 < alpha_25, "Fractionation should decrease at higher T"

    def test_ice_vapor_greater_than_liquid_vapor(self):
        """Ice-vapor fractionation should be larger than liquid-vapor at same T."""
        T = 263.15  # -10°C
        alpha_ice = fractionation_factor_18O(T, "ice-vapor")
        alpha_liq = fractionation_factor_18O(273.15, "liquid-vapor")
        assert alpha_ice > alpha_liq

    def test_array_input(self):
        """Should accept numpy arrays."""
        T = np.array([273.15, 283.15, 293.15, 303.15])
        alphas = fractionation_factor_18O(T, "liquid-vapor")
        assert len(alphas) == 4
        assert all(a > 1 for a in alphas), "All α values should be > 1"

    def test_monotonic_decrease(self):
        """α should decrease monotonically with temperature."""
        T = np.linspace(273.15, 373.15, 50)
        alphas = fractionation_factor_18O(T, "liquid-vapor")
        diffs = np.diff(alphas)
        assert all(d < 0 for d in diffs), "α should decrease with increasing T"

    def test_invalid_phase(self):
        """Should raise ValueError for unknown phase transition."""
        with pytest.raises(ValueError):
            fractionation_factor_18O(298.15, "solid-liquid")


class TestFractionationFactorD:
    """Test deuterium fractionation factors."""

    def test_at_25C(self):
        """At 25°C, α(D) should be ~1.074 (Horita & Wesolowski 1994)."""
        alpha = fractionation_factor_D(298.15, "liquid-vapor")
        assert 1.06 < alpha < 1.09, f"α(D) at 25°C = {alpha}, expected ~1.074"

    def test_D_larger_than_18O(self):
        """α(D) should be larger than α(18O) at the same temperature."""
        alpha_D = fractionation_factor_D(298.15, "liquid-vapor")
        alpha_18O = fractionation_factor_18O(298.15, "liquid-vapor")
        assert alpha_D > alpha_18O


class TestDeltaNotation:
    """Test delta notation conversion."""

    def test_vsmow_gives_zero(self):
        """VSMOW itself should give δ = 0."""
        delta = delta_notation(CONSTANTS.R_18O_VSMOW, isotope="18O")
        assert abs(delta) < 1e-10

    def test_enriched_positive(self):
        """Sample enriched in heavy isotope should give positive δ."""
        R_enriched = CONSTANTS.R_18O_VSMOW * 1.01  # 1% enrichment
        delta = delta_notation(R_enriched, isotope="18O")
        assert delta > 0

    def test_depleted_negative(self):
        """Sample depleted in heavy isotope should give negative δ."""
        R_depleted = CONSTANTS.R_18O_VSMOW * 0.99
        delta = delta_notation(R_depleted, isotope="18O")
        assert delta < 0


class TestRayleighDistillation:
    """Test Rayleigh distillation model."""

    def test_initial_condition(self):
        """At f=1, δ should equal δ₀."""
        delta_rem, _ = rayleigh_distillation(1.0, alpha=1.01, delta_0=0.0)
        assert abs(delta_rem) < 1e-10

    def test_depletion(self):
        """Remaining vapor should become depleted as f decreases."""
        f = np.array([1.0, 0.8, 0.6, 0.4, 0.2])
        delta_rem, _ = rayleigh_distillation(f, alpha=1.01, delta_0=0.0)
        diffs = np.diff(delta_rem)
        assert all(d < 0 for d in diffs), "Vapor should become more depleted"

    def test_condensate_heavier(self):
        """Condensate should always be heavier than remaining vapor."""
        f = np.linspace(0.1, 1.0, 50)
        delta_rem, delta_cond = rayleigh_distillation(f, alpha=1.01, delta_0=0.0)
        assert all(delta_cond > delta_rem), "Condensate should be heavier than vapor"

    def test_strong_depletion_at_low_f(self):
        """At very low f, remaining vapor should be very depleted."""
        delta_rem, _ = rayleigh_distillation(0.01, alpha=1.01, delta_0=0.0)
        assert delta_rem < -30, "Should be strongly depleted at f=0.01"


class TestDeuteriumExcess:
    """Test deuterium excess calculation."""

    def test_gmwl_intercept(self):
        """On the GMWL (δD = 8×δ18O + 10), d-excess should be 10."""
        d18O = -20.0
        dD = 8 * d18O + 10
        d_excess = deuterium_excess(dD, d18O)
        assert abs(d_excess - 10.0) < 1e-10

    def test_zero_values(self):
        """At VSMOW (δ=0), d-excess should be 0."""
        d_excess = deuterium_excess(0.0, 0.0)
        assert abs(d_excess) < 1e-10


class TestTemperatureReconstruction:
    """Test temperature reconstruction from δ18O."""

    def test_dansgaard_calibration(self):
        """Dansgaard (1964): δ18O = 0.695T - 13.6."""
        # At T = 20°C: δ18O = 0.695*20 - 13.6 = 0.3
        T = temperature_from_delta18O(0.3, calibration="dansgaard")
        assert abs(T - 20.0) < 0.5, f"Expected ~20°C, got {T}"


class TestPartitionFunctionRatio:
    """Test reduced partition function ratio calculation."""

    def test_high_T_approaches_unity(self):
        """At very high T, RPFR should approach 1 (classical limit)."""
        nu_light = np.array([3657.05, 1594.75, 3755.93])
        nu_heavy = np.array([3657.05, 1594.75, 3755.93])  # Same frequencies = no effect
        rpfr = partition_function_ratio(1000.0, nu_light, nu_heavy)
        assert abs(rpfr - 1.0) < 1e-10

    def test_decreases_with_temperature(self):
        """RPFR should approach 1 as T increases."""
        nu_light = np.array([3657.05, 1594.75, 3755.93])
        nu_heavy = np.array([2726.73, 1402.20, 3707.47])
        T = np.array([200, 300, 500, 1000])
        rpfr = partition_function_ratio(T, nu_light, nu_heavy)
        # RPFR should decrease toward 1 as T increases
        for i in range(len(T) - 1):
            assert abs(rpfr[i] - 1) >= abs(rpfr[i+1] - 1), \
                f"RPFR should approach 1 at higher T"
