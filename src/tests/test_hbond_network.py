"""
Tests for hydrogen bond network analysis.

Validates network topology and percolation behavior
against known results from the literature.
"""

import numpy as np
import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from aqua_arcana.hbond_network import HBondNetwork


@pytest.fixture
def network():
    return HBondNetwork(n_molecules=500, p_bond=0.875, seed=42)


class TestNetworkCreation:
    """Test network initialization."""

    def test_correct_node_count(self, network):
        assert network.graph.number_of_nodes() == 500

    def test_average_degree_near_target(self, network):
        degrees = [d for _, d in network.graph.degree()]
        avg_deg = np.mean(degrees)
        # Target: 4 * 0.875 = 3.5
        assert 2.5 < avg_deg < 4.5, f"Average degree {avg_deg}, expected ~3.5"

    def test_nodes_have_structural_motif(self, network):
        for node in network.graph.nodes():
            assert "structural_motif" in network.graph.nodes[node]
            assert network.graph.nodes[node]["structural_motif"] in ("LDL", "HDL")


class TestPercolation:
    """Test percolation analysis."""

    def test_percolation_transition_exists(self, network):
        p_vals, largest, _ = network.percolation_analysis()
        # At low p, largest cluster should be small
        assert largest[0] < 0.5
        # At high p, largest cluster should span most of the system
        assert largest[-1] > 0.5

    def test_above_threshold_is_connected(self, network):
        """At p=0.875, network should be mostly connected."""
        metrics = network.network_metrics()
        assert metrics["largest_component_fraction"] > 0.8


class TestTwoStateAnalysis:
    """Test the two-structural-motif analysis."""

    def test_fractions_sum_to_one(self, network):
        result = network.two_state_analysis()
        total = result["f_LDL"] + result["f_HDL"]
        assert abs(total - 1.0) < 1e-10

    def test_q_tet_in_range(self, network):
        result = network.two_state_analysis()
        q_values = result["q_tet_distribution"]
        assert all(0 <= q <= 1 for q in q_values)


class TestTemperatureSweep:
    """Test temperature-dependent analysis."""

    def test_ldl_increases_at_low_T(self, network):
        T, _, f_ldl, _ = network.temperature_sweep()
        # LDL fraction should be higher at low T than high T
        assert f_ldl[0] > f_ldl[-1], "LDL should increase at lower temperatures"

    def test_p_bond_decreases_with_T(self, network):
        T, p_bond, _, _ = network.temperature_sweep()
        # Bond probability should decrease with temperature
        assert p_bond[0] > p_bond[-1], "Bond probability should decrease with T"


class TestNetworkMetrics:
    """Test network metric calculations."""

    def test_metrics_complete(self, network):
        metrics = network.network_metrics()
        expected_keys = {"n_nodes", "n_edges", "avg_degree", "n_components",
                        "density", "largest_component_fraction", "avg_clustering"}
        assert expected_keys.issubset(set(metrics.keys()))

    def test_clustering_positive(self, network):
        metrics = network.network_metrics()
        assert metrics["avg_clustering"] > 0


class TestClusterSizeDistribution:
    """Test cluster size distribution."""

    def test_returns_sizes_and_counts(self, network):
        sizes, counts = network.cluster_size_distribution()
        assert len(sizes) > 0
        assert len(counts) > 0
        assert len(sizes) == len(counts)

    def test_total_molecules_conserved(self, network):
        sizes, counts = network.cluster_size_distribution()
        total = np.sum(sizes * counts)
        assert total == 500, f"Total molecules {total}, expected 500"
