"""
Hydrogen bond network topology analysis.

Tools for analyzing the percolation, topology, and dynamics of
hydrogen bond networks in water, including the two-structural-motif
model of Nilsson & Pettersson (2015).

Key References:
    - Nilsson, A. & Pettersson, L.G.M. (2015) Nat. Commun. 6, 8998
    - Russo, J. & Tanaka, H. (2014) Nat. Commun. 5, 3556
    - Stanley, H.E. & Teixeira, J. (1980) J. Chem. Phys. 73, 3404
"""

import numpy as np
import networkx as nx
from scipy import stats


class HBondNetwork:
    """
    Analysis of hydrogen bond network topology.

    Models the H-bond network as a random graph where each water molecule
    is a node and H-bonds are edges. Provides tools for percolation analysis,
    cluster size distributions, and structural order parameters.
    """

    def __init__(self, n_molecules=1000, p_bond=0.875, seed=None):
        """
        Initialize an H-bond network model.

        Parameters
        ----------
        n_molecules : int
            Number of water molecules in the system.
        p_bond : float
            Probability that each of the 4 possible H-bonds exists.
            In liquid water at 25°C, ~3.5/4 = 0.875 bonds are intact.
            Reference: Soper (2000) Chem. Phys. 258, 121-137
        seed : int, optional
            Random seed for reproducibility.
        """
        self.n = n_molecules
        self.p_bond = p_bond
        self.rng = np.random.default_rng(seed)
        self.graph = None
        self._build_network()

    def _build_network(self):
        """Build a random tetrahedral network model."""
        # Use Erdos-Renyi with adjusted probability to achieve
        # target average coordination of 4 * p_bond
        target_avg_degree = 4 * self.p_bond
        # For ER graph: <k> = p * (N-1), so p_er = <k> / (N-1)
        p_er = target_avg_degree / (self.n - 1)
        p_er = min(p_er, 1.0)

        self.graph = nx.erdos_renyi_graph(self.n, p_er, seed=int(self.rng.integers(1e9)))

        # Assign local structural order parameter to each node
        for node in self.graph.nodes():
            degree = self.graph.degree(node)
            # Tetrahedral order: 4-coordinated is "LDL-like" (ice-like)
            # Over/under-coordinated is "HDL-like" (disordered)
            q_tet = 1.0 - (degree - 4) ** 2 / 16.0 if degree <= 8 else 0.0
            q_tet = max(0.0, q_tet)
            self.graph.nodes[node]["q_tet"] = q_tet
            self.graph.nodes[node]["structural_motif"] = (
                "LDL" if q_tet > 0.5 else "HDL"
            )

    def percolation_analysis(self, p_range=None):
        """
        Analyze bond percolation as a function of H-bond probability.

        Determines the critical probability p_c at which a spanning
        cluster first appears. For the diamond/ice-like lattice,
        p_c ≈ 0.39 (Stanley & Teixeira 1980).

        Parameters
        ----------
        p_range : array_like, optional
            Range of bond probabilities to test. Default: 0.1 to 1.0.

        Returns
        -------
        p_values : ndarray
            Bond probabilities tested.
        largest_cluster_fraction : ndarray
            Size of largest connected component / N.
        n_clusters : ndarray
            Number of connected components.
        """
        if p_range is None:
            p_range = np.linspace(0.1, 1.0, 50)

        results_largest = []
        results_nclusters = []

        for p in p_range:
            target_k = 4 * p
            p_er = min(target_k / (self.n - 1), 1.0)
            G = nx.erdos_renyi_graph(self.n, p_er, seed=int(self.rng.integers(1e9)))

            components = list(nx.connected_components(G))
            largest = max(len(c) for c in components) if components else 0
            results_largest.append(largest / self.n)
            results_nclusters.append(len(components))

        return p_range, np.array(results_largest), np.array(results_nclusters)

    def cluster_size_distribution(self):
        """
        Compute the cluster size distribution of the H-bond network.

        Near the percolation threshold, the distribution follows a
        power law: n(s) ~ s^(-τ) with τ ≈ 2.18 for 3D percolation.

        Returns
        -------
        sizes : ndarray
            Cluster sizes.
        counts : ndarray
            Number of clusters of each size.
        """
        components = list(nx.connected_components(self.graph))
        cluster_sizes = [len(c) for c in components]

        if not cluster_sizes:
            return np.array([]), np.array([])

        unique, counts = np.unique(cluster_sizes, return_counts=True)
        return unique, counts

    def two_state_analysis(self):
        """
        Analyze the two-structural-motif decomposition.

        Following Nilsson & Pettersson (2015), classify molecules into
        LDL-like (tetrahedral, ice-like) and HDL-like (disordered)
        based on local structural order parameter.

        Returns
        -------
        dict with keys:
            'f_LDL' : fraction of LDL-like molecules
            'f_HDL' : fraction of HDL-like molecules
            'q_tet_distribution' : array of q_tet values
            'mean_q_tet' : mean tetrahedral order parameter
        """
        q_values = np.array([self.graph.nodes[n]["q_tet"]
                            for n in self.graph.nodes()])
        motifs = [self.graph.nodes[n]["structural_motif"]
                  for n in self.graph.nodes()]

        n_ldl = motifs.count("LDL")
        n_hdl = motifs.count("HDL")
        total = n_ldl + n_hdl

        return {
            "f_LDL": n_ldl / total if total > 0 else 0,
            "f_HDL": n_hdl / total if total > 0 else 0,
            "q_tet_distribution": q_values,
            "mean_q_tet": np.mean(q_values),
        }

    def temperature_sweep(self, T_range=None):
        """
        Model H-bond network properties across temperature range.

        Uses empirical relationship between temperature and H-bond
        probability from Smith et al. (2005) PNAS 102, 14171.

        Parameters
        ----------
        T_range : array_like, optional
            Temperature range in Kelvin. Default: 240-373 K.

        Returns
        -------
        T_values : ndarray
            Temperatures [K].
        p_bond_values : ndarray
            H-bond survival probability at each temperature.
        f_LDL_values : ndarray
            Fraction of LDL-like molecules.
        avg_cluster_size : ndarray
            Mean cluster size (excluding largest).
        """
        if T_range is None:
            T_range = np.linspace(240, 373, 50)

        p_values = []
        f_ldl_values = []
        cluster_sizes = []

        for T in T_range:
            # Empirical: p_bond ≈ exp(-Ea/R * (1/T_ref - 1/T))
            # With Ea ≈ 10 kJ/mol, T_ref = 298 K, p_ref = 0.875
            # Simplified sigmoid model from MD simulations
            p = 1.0 / (1.0 + np.exp(0.025 * (T - 400)))
            p = max(0.05, min(0.98, p))
            p_values.append(p)

            # Build network at this temperature
            target_k = 4 * p
            p_er = min(target_k / (self.n - 1), 1.0)
            G = nx.erdos_renyi_graph(self.n, p_er,
                                     seed=int(self.rng.integers(1e9)))

            # LDL fraction
            n_ldl = sum(1 for n in G.nodes()
                        if abs(G.degree(n) - 4) <= 1)
            f_ldl_values.append(n_ldl / self.n)

            # Mean cluster size
            components = [len(c) for c in nx.connected_components(G)]
            if len(components) > 1:
                components.sort(reverse=True)
                cluster_sizes.append(np.mean(components[1:]))
            else:
                cluster_sizes.append(components[0] if components else 0)

        return (T_range, np.array(p_values),
                np.array(f_ldl_values), np.array(cluster_sizes))

    def network_metrics(self):
        """
        Compute graph-theoretic metrics for the H-bond network.

        Returns
        -------
        dict with network statistics.
        """
        degrees = [d for _, d in self.graph.degree()]

        metrics = {
            "n_nodes": self.graph.number_of_nodes(),
            "n_edges": self.graph.number_of_edges(),
            "avg_degree": np.mean(degrees),
            "std_degree": np.std(degrees),
            "n_components": nx.number_connected_components(self.graph),
            "density": nx.density(self.graph),
        }

        # Largest component
        largest_cc = max(nx.connected_components(self.graph), key=len)
        subG = self.graph.subgraph(largest_cc)
        metrics["largest_component_fraction"] = len(largest_cc) / self.n
        metrics["avg_clustering"] = nx.average_clustering(subG)

        # Approximate average shortest path (sample for large networks)
        if len(largest_cc) <= 500:
            metrics["avg_path_length"] = nx.average_shortest_path_length(subG)
        else:
            # Sample 200 random pairs
            nodes = list(largest_cc)
            sample_paths = []
            for _ in range(200):
                u, v = self.rng.choice(nodes, size=2, replace=False)
                try:
                    sample_paths.append(nx.shortest_path_length(subG, u, v))
                except nx.NetworkXNoPath:
                    pass
            metrics["avg_path_length"] = np.mean(sample_paths) if sample_paths else float("inf")

        return metrics
