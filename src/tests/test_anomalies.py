"""
Tests for the water anomaly database.

Validates database completeness and network structure.
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from aqua_arcana.anomalies import WaterAnomalyDatabase


@pytest.fixture
def db():
    return WaterAnomalyDatabase()


class TestDatabaseCompleteness:
    """Test that the anomaly database contains expected entries."""

    def test_minimum_anomaly_count(self, db):
        """Database should contain at least 20 anomalies."""
        assert len(db.anomalies) >= 20

    def test_all_categories_present(self, db):
        """All expected categories should be represented."""
        categories = db.get_categories()
        expected = {"thermodynamic", "structural", "dynamic", "phase", "quantum"}
        assert expected.issubset(set(categories))

    def test_root_anomaly_exists(self, db):
        """S1 (tetrahedral H-bond network) must exist."""
        assert "S1" in db.anomalies
        assert db.anomalies["S1"].category == "structural"

    def test_density_anomaly_exists(self, db):
        """T1 (density maximum) must exist."""
        assert "T1" in db.anomalies

    def test_quantum_anomalies_exist(self, db):
        """Q1 (competing quantum effects) must exist."""
        assert "Q1" in db.anomalies

    def test_each_anomaly_has_description(self, db):
        """Every anomaly must have a non-empty description."""
        for aid, anomaly in db.anomalies.items():
            assert anomaly.description, f"Anomaly {aid} has no description"

    def test_each_anomaly_has_references(self, db):
        """Every anomaly must have at least one reference."""
        for aid, anomaly in db.anomalies.items():
            assert len(anomaly.references) >= 1, f"Anomaly {aid} has no references"


class TestNetworkStructure:
    """Test the anomaly interdependence network."""

    def test_network_has_nodes(self, db):
        """Network should have nodes for all anomalies."""
        assert db.network.number_of_nodes() >= 20

    def test_network_has_edges(self, db):
        """Network should have dependency edges."""
        assert db.network.number_of_edges() >= 20

    def test_s1_is_most_connected(self, db):
        """S1 should be the most depended-upon anomaly."""
        roots = db.root_anomalies(top_n=1)
        assert roots[0][0].id == "S1"

    def test_no_self_loops(self, db):
        """No anomaly should depend on itself."""
        for u, v in db.network.edges():
            assert u != v, f"Self-loop found: {u}"

    def test_dependency_chain_from_T1(self, db):
        """T1 (density max) should trace back to S1."""
        chains = db.dependency_chain("T1")
        assert len(chains) > 0
        for chain in chains:
            assert "Tetrahedral hydrogen bond network" in chain[-1]


class TestAnalysisMethods:
    """Test analysis and export methods."""

    def test_correlation_matrix(self, db):
        """Should return a valid adjacency matrix."""
        matrix, labels = db.correlation_matrix()
        assert matrix.shape[0] == matrix.shape[1]
        assert len(labels) == matrix.shape[0]

    def test_category_summary(self, db):
        """Should return summary with counts."""
        summary = db.category_summary()
        total = sum(cat["count"] for cat in summary.values())
        assert total == len(db.anomalies)

    def test_json_export(self, db):
        """Should export valid JSON."""
        import json
        json_str = db.to_json()
        data = json.loads(json_str)
        assert "anomalies" in data
        assert "edges" in data
        assert len(data["anomalies"]) >= 20
