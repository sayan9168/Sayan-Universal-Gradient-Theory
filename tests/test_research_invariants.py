"""Regression tests for dimensional consistency and scientific input hygiene."""

import numpy as np
import pytest

from sayan_gradient import (
    ReferenceScales,
    calibrate_k,
    spatial_field_2d,
    theta_critical_energy,
    theta_critical_radius,
    theta_s_line_integral,
)
from sayan_gradient.phenomena import solve_destruction_distance, thermal_profile


def test_physical_line_integral_contains_reference_length_scale():
    """Changing units while preserving dimensionless endpoints scales integral as length."""
    unit = ReferenceScales(E0=1, T0=1, r0=1, K=1)
    scaled = ReferenceScales(E0=10, T0=10, r0=10, K=1)
    first = theta_s_line_integral(2, 3, 2, 8, scales=unit)
    second = theta_s_line_integral(20, 30, 20, 80, scales=scaled)
    assert second == pytest.approx(10 * first)
    assert theta_s_line_integral(20, 30, 20, 80, scales=scaled, method="quad") == pytest.approx(second)


@pytest.mark.parametrize("bad", [np.nan, np.inf, -np.inf])
def test_reference_scales_reject_nonfinite_values(bad):
    with pytest.raises(ValueError):
        ReferenceScales(E0=bad)


@pytest.mark.parametrize("threshold", [0, -1, np.inf, np.nan])
def test_threshold_inversions_require_positive_finite_threshold(threshold):
    with pytest.raises(ValueError):
        theta_critical_radius(2, 1, threshold)
    with pytest.raises(ValueError):
        thermal_profile(2, threshold, 3)


def test_zero_k_energy_inverse_is_undefined():
    with pytest.raises(ValueError):
        theta_critical_energy(2, 1, 1, scales=ReferenceScales(K=0))


def test_calibration_rejects_malformed_observations():
    with pytest.raises(ValueError, match="same number"):
        calibrate_k([1, 2], [1], [2, 3], [1, 1])
    with pytest.raises(ValueError, match="At least two"):
        calibrate_k([1], [1], [2], [1])
    with pytest.raises(ValueError, match="finite"):
        calibrate_k([1, np.inf], [1, 1], [2, 3], [1, 1])


def test_spatial_field_validates_geometry_and_mode():
    grid = np.zeros((2, 2))
    with pytest.raises(ValueError, match="At least one"):
        spatial_field_2d([], grid, grid)
    with pytest.raises(ValueError, match="identical shapes"):
        spatial_field_2d([(0, 0, 1)], grid, np.zeros(3))
    with pytest.raises(ValueError, match="superposition"):
        spatial_field_2d([(0, 0, 1)], grid, grid, superposition="invalid")


def test_root_solver_validates_bracket_order():
    with pytest.raises(ValueError, match="r_max"):
        solve_destruction_distance(2, 1, lambda _: 1, r_bracket=(3, 2))
