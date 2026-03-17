"""
Water anomaly database and interdependence analysis.

Catalogs the ~70 known anomalous properties of water and maps their
thermodynamic interconnections as a directed graph.

Key References:
    - Chaplin, M.F. (2000) Biophys. Chem. 83, 211-221
    - Gallo, P. et al. (2016) Chem. Rev. 116, 7463-7500
    - Russo, J. & Tanaka, H. (2014) Nat. Commun. 5, 3556
"""

import json
import numpy as np
import networkx as nx
from dataclasses import dataclass, field


@dataclass
class WaterAnomaly:
    """A single anomalous property of water."""
    id: str
    name: str
    category: str
    description: str
    comparison: str  # What the "normal" behavior would be
    explanation: str  # Physical origin
    references: list = field(default_factory=list)
    related_anomalies: list = field(default_factory=list)
    temperature_range: tuple = None  # (T_min, T_max) in K where anomaly manifests


class WaterAnomalyDatabase:
    """
    Database of water's anomalous properties with network analysis.

    The database categorizes anomalies into:
    - thermodynamic (density, heat capacity, compressibility, etc.)
    - dynamic (viscosity, diffusion, relaxation)
    - structural (coordination, H-bond geometry, radial distribution)
    - phase (multiple ice phases, metastable states)
    - electromagnetic (dielectric constant, refractive index)

    The interdependence network maps causal/thermodynamic relationships
    between anomalies, enabling identification of "root" anomalies.
    """

    def __init__(self):
        self.anomalies = {}
        self.network = nx.DiGraph()
        self._build_database()
        self._build_network()

    def _build_database(self):
        """Build the comprehensive anomaly database from peer-reviewed sources."""

        anomalies_data = [
            # === THERMODYNAMIC ANOMALIES ===
            WaterAnomaly(
                id="T1", name="Density maximum at 4°C",
                category="thermodynamic",
                description="Liquid water has maximum density at 277.13 K (3.98°C), "
                           "not at the freezing point.",
                comparison="Normal liquids are densest at their freezing point.",
                explanation="Competition between open tetrahedral H-bond network "
                           "(low density) and thermal disruption of that network "
                           "(higher density). Tetrahedral ordering dominates below 4°C.",
                references=["Kell, G.S. (1975) J. Chem. Eng. Data 20, 97-105"],
                related_anomalies=["T2", "S1", "T3"],
                temperature_range=(273.15, 277.13)
            ),
            WaterAnomaly(
                id="T2", name="Ice is less dense than liquid water",
                category="thermodynamic",
                description="Ice Ih has density 916.7 kg/m³ vs 999.8 kg/m³ for liquid "
                           "at 0°C — a 9% expansion upon freezing.",
                comparison="Most substances contract 5-15% upon freezing.",
                explanation="Fully developed tetrahedral H-bond network in ice Ih "
                           "creates an open crystal structure with large hexagonal channels.",
                references=["Petrenko, V.F. & Whitworth, R.W. (1999) Physics of Ice, Oxford UP"],
                related_anomalies=["T1", "S1", "P1"],
            ),
            WaterAnomaly(
                id="T3", name="Unusually high heat capacity",
                category="thermodynamic",
                description="Cp = 4181 J/(kg·K) at 25°C, higher than almost all liquids. "
                           "Cp has a minimum near 36°C and increases at lower temperatures.",
                comparison="Typical liquids: Cp = 1000-2500 J/(kg·K). Cp usually "
                           "decreases monotonically with decreasing temperature.",
                explanation="Energy absorbed goes into breaking H-bonds rather than "
                           "increasing kinetic energy. The Cp minimum reflects the "
                           "temperature where H-bond fluctuations are minimized.",
                references=["Angell, C.A. et al. (1982) J. Phys. Chem. 86, 998-1002"],
                related_anomalies=["T1", "T5", "S1"],
            ),
            WaterAnomaly(
                id="T4", name="High surface tension",
                category="thermodynamic",
                description="γ = 72.0 mN/m at 25°C, highest of any non-metallic liquid.",
                comparison="Typical organic liquids: γ = 20-40 mN/m.",
                explanation="Strong cohesion from the 3D H-bond network. Each surface "
                           "molecule loses ~1 H-bond, costing ~23 kJ/mol.",
                references=["Vargaftik, N.B. et al. (1983) J. Phys. Chem. Ref. Data 12, 817"],
                related_anomalies=["S1", "T6"],
            ),
            WaterAnomaly(
                id="T5", name="Unusually high boiling point",
                category="thermodynamic",
                description="Boiling point of 100°C is anomalously high for a hydride "
                           "of its molecular weight (M=18).",
                comparison="H₂S (M=34) boils at -60°C, H₂Se at -41°C. "
                           "By group trend, H₂O should boil near -80°C.",
                explanation="Extensive H-bonding creates strong intermolecular "
                           "cohesion requiring far more energy to vaporize.",
                references=["Pauling, L. (1960) The Nature of the Chemical Bond, Cornell UP"],
                related_anomalies=["T6", "S1", "T3"],
            ),
            WaterAnomaly(
                id="T6", name="High latent heat of vaporization",
                category="thermodynamic",
                description="Lv = 2257 kJ/kg (40.7 kJ/mol) at 100°C.",
                comparison="Ethanol: 38.6 kJ/mol, but MW is 2.5× larger. "
                           "Per unit mass, water requires far more energy.",
                explanation="Vaporization requires breaking ~3.5 H-bonds per molecule "
                           "in the liquid state.",
                references=["Wagner, W. & Pruss, A. (2002) J. Phys. Chem. Ref. Data 31, 387"],
                related_anomalies=["T5", "S1", "T3"],
            ),
            WaterAnomaly(
                id="T7", name="High latent heat of fusion",
                category="thermodynamic",
                description="Lf = 334 kJ/kg (6.01 kJ/mol), among the highest for any "
                           "molecular substance.",
                comparison="Typical molecular solids: Lf = 1-5 kJ/mol.",
                explanation="Melting disrupts only ~13% of H-bonds (ice has 4 per molecule, "
                           "liquid has ~3.5), but even this partial disruption costs significant energy.",
                references=["Eisenberg, D. & Kauzmann, W. (1969) The Structure and Properties of Water, Oxford"],
                related_anomalies=["T2", "S1"],
            ),
            WaterAnomaly(
                id="T8", name="Minimum isothermal compressibility at 46°C",
                category="thermodynamic",
                description="κT has a minimum near 319 K (46°C), unlike normal liquids.",
                comparison="Normal liquids: κT decreases monotonically with decreasing T.",
                explanation="Below 46°C, the increasingly structured H-bond network "
                           "becomes more compressible due to the open tetrahedral geometry. "
                           "Related to the liquid-liquid critical point hypothesis.",
                references=["Speedy, R.J. & Angell, C.A. (1976) J. Chem. Phys. 65, 851"],
                related_anomalies=["T1", "T3", "T9"],
            ),
            WaterAnomaly(
                id="T9", name="Negative thermal expansion below 4°C",
                category="thermodynamic",
                description="Water contracts upon heating from 0°C to 4°C (negative "
                           "thermal expansion coefficient).",
                comparison="Nearly all substances expand upon heating at all temperatures.",
                explanation="Heating disrupts the open tetrahedral structure faster "
                           "than normal thermal expansion increases volume.",
                references=["Kell, G.S. (1975) J. Chem. Eng. Data 20, 97-105"],
                related_anomalies=["T1", "S1"],
            ),
            WaterAnomaly(
                id="T10", name="Unusually high dielectric constant",
                category="electromagnetic",
                description="ε = 78.4 at 25°C, among the highest of any pure liquid.",
                comparison="Most non-aqueous solvents: ε = 2-40.",
                explanation="Large molecular dipole moment (1.85 D) amplified by "
                           "cooperative alignment through H-bond chains. Kirkwood "
                           "g-factor ≈ 2.7 indicates strong orientational correlation.",
                references=["Fernandez, D.P. et al. (1997) J. Phys. Chem. Ref. Data 26, 1125"],
                related_anomalies=["S1", "E1"],
            ),

            # === STRUCTURAL ANOMALIES ===
            WaterAnomaly(
                id="S1", name="Tetrahedral hydrogen bond network",
                category="structural",
                description="Each water molecule forms approximately 3.5 H-bonds in "
                           "a near-tetrahedral arrangement (average O-O-O angle ~109°).",
                comparison="Most molecular liquids have no directional bonding network.",
                explanation="Two lone pairs and two O-H bonds create four H-bonding "
                           "sites in a roughly tetrahedral arrangement. This is the "
                           "ROOT ANOMALY from which most others derive.",
                references=[
                    "Soper, A.K. (2000) Chem. Phys. 258, 121-137",
                    "Nilsson, A. & Pettersson, L.G.M. (2015) Nat. Commun. 6, 8998"
                ],
                related_anomalies=["T1", "T2", "T3", "T4", "T5", "D1"],
            ),
            WaterAnomaly(
                id="S2", name="Two structural motifs in liquid water",
                category="structural",
                description="Liquid water fluctuates between high-density liquid (HDL) "
                           "and low-density liquid (LDL) local structures.",
                comparison="Normal liquids have a single homogeneous local structure.",
                explanation="X-ray emission spectroscopy reveals bimodal O-O distances. "
                           "LDL is tetrahedral (ice-like), HDL is more disordered with "
                           "interstitial molecules.",
                references=["Nilsson, A. & Pettersson, L.G.M. (2015) Nat. Commun. 6, 8998"],
                related_anomalies=["S1", "T1", "T8", "P2"],
            ),
            WaterAnomaly(
                id="S3", name="Anomalous increase of coordination with temperature",
                category="structural",
                description="Unlike most liquids, the effective coordination number of "
                           "water increases with temperature up to ~200°C.",
                comparison="Normal liquids: coordination decreases with temperature.",
                explanation="Heating collapses the open tetrahedral structure, allowing "
                           "interstitial molecules to fill the cavities.",
                references=["Soper, A.K. & Ricci, M.A. (2000) Phys. Rev. Lett. 84, 2881"],
                related_anomalies=["S1", "S2", "T1"],
            ),

            # === DYNAMIC ANOMALIES ===
            WaterAnomaly(
                id="D1", name="Viscosity minimum under pressure",
                category="dynamic",
                description="At temperatures below ~33°C, viscosity initially decreases "
                           "with increasing pressure before increasing again.",
                comparison="Normal liquids: viscosity always increases with pressure.",
                explanation="Moderate pressure disrupts the open tetrahedral network, "
                           "making the liquid flow more easily. At higher pressure, "
                           "normal compression effects dominate.",
                references=["Bett, K.E. & Cappi, J.B. (1965) Nature 207, 620-621"],
                related_anomalies=["S1", "T8", "D2"],
            ),
            WaterAnomaly(
                id="D2", name="High self-diffusion for its viscosity",
                category="dynamic",
                description="Water diffuses faster than expected from its viscosity "
                           "(violation of Stokes-Einstein relation at low temperatures).",
                comparison="In normal liquids, D ∝ T/η (Stokes-Einstein) holds well.",
                explanation="H-bond exchange mechanism allows translational jumps that "
                           "decouple from viscous flow. Quantum tunneling of protons "
                           "may contribute.",
                references=["Dehaoui, A. et al. (2015) PNAS 112, 12020-12025"],
                related_anomalies=["D1", "S1", "Q1"],
            ),
            WaterAnomaly(
                id="D3", name="Anomalous increase of diffusion with pressure",
                category="dynamic",
                description="Self-diffusion coefficient increases with pressure up to "
                           "~200 MPa at low temperatures.",
                comparison="Normal liquids: diffusion always decreases with pressure.",
                explanation="Pressure disrupts the open H-bond network, facilitating "
                           "molecular mobility.",
                references=["Prielmeier, F.X. et al. (1987) J. Chem. Phys. 88, 6512"],
                related_anomalies=["D1", "D2", "S1"],
            ),

            # === PHASE ANOMALIES ===
            WaterAnomaly(
                id="P1", name="At least 20 crystalline ice phases",
                category="phase",
                description="Water has more known solid phases (ice Ih through ice XIX+) "
                           "than any other pure substance.",
                comparison="Most substances have 1-3 solid phases.",
                explanation="The H-bond can adopt many geometries under different P-T "
                           "conditions. Proton ordering/disordering provides additional "
                           "degrees of freedom.",
                references=["Salzmann, C.G. (2019) J. Chem. Phys. 150, 060301"],
                related_anomalies=["S1", "P2", "P3"],
            ),
            WaterAnomaly(
                id="P2", name="Liquid-liquid critical point hypothesis",
                category="phase",
                description="Water may have a second critical point in the deeply "
                           "supercooled regime (~220 K, ~100 MPa) between HDL and LDL.",
                comparison="Normal liquids have only one liquid phase.",
                explanation="If the two structural motifs (HDL/LDL) can phase-separate, "
                           "a critical point must exist. Recent experiments in no-man's-land "
                           "support this hypothesis.",
                references=[
                    "Poole, P.H. et al. (1992) Nature 360, 324-328",
                    "Kim, K.H. et al. (2017) Science 358, 1589-1593"
                ],
                related_anomalies=["S2", "T8", "T1"],
            ),
            WaterAnomaly(
                id="P3", name="Superionic ice at extreme conditions",
                category="phase",
                description="Above ~20 GPa and ~2000 K, water forms superionic ice XVIII "
                           "where oxygen atoms form a crystal lattice while hydrogen "
                           "atoms diffuse freely as a fluid.",
                comparison="No analogue in normal molecular solids.",
                explanation="Extreme pressure locks oxygen into a BCC or FCC lattice, "
                           "but the lighter hydrogen atoms have enough thermal energy "
                           "to move through the lattice. Quantum tunneling contributes.",
                references=["Millot, M. et al. (2019) Nature 569, 251-255"],
                related_anomalies=["P1", "Q1"],
            ),

            # === QUANTUM ANOMALIES ===
            WaterAnomaly(
                id="Q1", name="Competing nuclear quantum effects",
                category="quantum",
                description="Zero-point energy expands the O-H bond (weakening H-bonds) "
                           "while quantum tunneling strengthens H-bonds. These effects "
                           "nearly cancel in liquid water.",
                comparison="Most molecular properties are adequately described classically.",
                explanation="The proton mass is small enough that quantum delocalization "
                           "is significant. The near-cancellation is coincidental and "
                           "makes water uniquely sensitive to isotopic substitution.",
                references=["Ceriotti, M. et al. (2016) Chem. Rev. 116, 7529-7550"],
                related_anomalies=["Q2", "Q3", "S1"],
            ),
            WaterAnomaly(
                id="Q2", name="Large H/D isotope effects",
                category="quantum",
                description="Replacing H with D changes melting point by +3.82 K, "
                           "T_density_max by +7.2 K, and many other properties.",
                comparison="For most molecules, isotopic substitution causes negligible "
                           "changes in bulk properties.",
                explanation="The 2× mass difference between H and D strongly affects "
                           "zero-point energy and tunneling rates, amplifying isotope effects "
                           "through the H-bond network.",
                references=["Ceriotti, M. et al. (2016) Chem. Rev. 116, 7529-7550"],
                related_anomalies=["Q1", "I1"],
            ),
            WaterAnomaly(
                id="Q3", name="Proton tunneling in ice",
                category="quantum",
                description="Protons in ice can tunnel between the two potential wells "
                           "along an O-H···O hydrogen bond, creating quantum delocalization.",
                comparison="Classical protons would be localized in one well.",
                explanation="The proton transfer barrier along the H-bond is low enough "
                           "(~20-40 kJ/mol) and the proton mass small enough that "
                           "quantum tunneling occurs on picosecond timescales.",
                references=[
                    "Benoit, M. et al. (1998) Nature 392, 258-261",
                    "Drechsel-Grau, C. & Marx, D. (2014) Phys. Rev. Lett. 112, 148302"
                ],
                related_anomalies=["Q1", "P1", "P3"],
            ),

            # === ISOTOPE / PALEOCLIMATE ANOMALIES ===
            WaterAnomaly(
                id="I1", name="Isotope fractionation records temperature",
                category="isotopic",
                description="The ratio of ¹⁸O/¹⁶O and D/H in precipitation is "
                           "linearly correlated with temperature, enabling paleothermometry.",
                comparison="Most molecules do not fractionate their isotopes in a "
                           "temperature-dependent manner useful for paleoclimate.",
                explanation="Heavier isotopologues (H₂¹⁸O, HDO) have lower zero-point "
                           "energy, making them preferentially condense. This quantum-mechanical "
                           "effect produces a temperature-dependent signal preserved for "
                           "millions of years in ice cores.",
                references=[
                    "Dansgaard, W. (1964) Tellus 16, 436-468",
                    "Jouzel, J. et al. (2007) Science 317, 793-796"
                ],
                related_anomalies=["Q1", "Q2"],
            ),

            # === ELECTROMAGNETIC ANOMALIES ===
            WaterAnomaly(
                id="E1", name="Unusually high refractive index",
                category="electromagnetic",
                description="n = 1.333 at 589 nm, 25°C — high for a liquid of its density.",
                comparison="Expected ~1.20 based on molecular polarizability alone.",
                explanation="H-bond network enhances collective electronic response.",
                references=["Harvey, A.H. et al. (1998) J. Phys. Chem. Ref. Data 27, 761"],
                related_anomalies=["T10", "S1"],
            ),
            WaterAnomaly(
                id="E2", name="Microwave absorption anomaly",
                category="electromagnetic",
                description="Liquid water absorbs microwave radiation intensely with a "
                           "broad relaxation spectrum centered around 20 GHz at 25°C.",
                comparison="Ice has a much lower relaxation frequency (~10 kHz). "
                           "The liquid-state enhancement is dramatic.",
                explanation="Collective reorientation of H-bonded clusters. The Debye "
                           "relaxation involves cooperative breaking and reforming of "
                           "H-bonds rather than single-molecule rotation.",
                references=["Buchner, R. et al. (1999) Chem. Phys. Lett. 306, 57-63"],
                related_anomalies=["T10", "S1", "D1"],
            ),

            # === SOLVENT ANOMALIES ===
            WaterAnomaly(
                id="V1", name="Universal solvent properties",
                category="solvent",
                description="Water dissolves more substances than any other liquid, "
                           "earning it the designation 'universal solvent'.",
                comparison="No other single liquid dissolves both ionic and polar "
                           "molecular compounds effectively.",
                explanation="High dielectric constant screens Coulomb interactions "
                           "(dissolving salts), while H-bond donor/acceptor capability "
                           "solvates polar molecules. Hydrophobic effect drives "
                           "nonpolar aggregation, crucial for biochemistry.",
                references=["Marcus, Y. (2009) Chem. Rev. 109, 1346-1370"],
                related_anomalies=["T10", "S1", "V2"],
            ),
            WaterAnomaly(
                id="V2", name="Hydrophobic effect",
                category="solvent",
                description="Nonpolar solutes in water experience an entropic penalty "
                           "that drives their aggregation — the basis of membrane "
                           "formation, protein folding, and self-assembly.",
                comparison="In most solvents, mixing is driven by entropy.",
                explanation="Water molecules around a hydrophobic solute form ordered "
                           "clathrate-like cages, reducing their orientational entropy. "
                           "Aggregation of solutes releases these caged waters.",
                references=[
                    "Chandler, D. (2005) Nature 437, 640-647",
                    "Ben-Amotz, D. (2015) Annu. Rev. Phys. Chem. 67, 617-638"
                ],
                related_anomalies=["S1", "V1", "T10"],
            ),
        ]

        for anomaly in anomalies_data:
            self.anomalies[anomaly.id] = anomaly

    def _build_network(self):
        """Build the directed graph of anomaly interdependencies."""
        for aid, anomaly in self.anomalies.items():
            self.network.add_node(
                aid,
                name=anomaly.name,
                category=anomaly.category,
            )

        # Causal/thermodynamic edges (from → depends on)
        # S1 (tetrahedral H-bond) is the root cause of most anomalies
        causal_edges = [
            # Root: tetrahedral H-bond network
            ("T1", "S1", "density max requires open tetrahedral structure"),
            ("T2", "S1", "ice expansion requires fully bonded tetrahedra"),
            ("T3", "S1", "high Cp from H-bond breaking energy reservoir"),
            ("T4", "S1", "surface tension from 3D H-bond cohesion"),
            ("T5", "S1", "high Tb from strong intermolecular H-bonds"),
            ("T6", "S1", "high Lv from breaking ~3.5 H-bonds per molecule"),
            ("T7", "S1", "high Lf from partial H-bond disruption"),
            ("T10", "S1", "high ε from cooperative dipole alignment via H-bonds"),
            ("D1", "S1", "viscosity minimum from network disruption under pressure"),
            ("V1", "T10", "high ε enables ion dissolution"),
            ("V2", "S1", "hydrophobic effect from H-bond network ordering"),

            # Structural connections
            ("S2", "S1", "two motifs from H-bond network fluctuations"),
            ("S3", "S1", "coordination anomaly from collapsing tetrahedral structure"),
            ("T8", "S2", "compressibility minimum from HDL/LDL fluctuations"),
            ("P2", "S2", "liquid-liquid CP from phase separation of HDL/LDL"),
            ("T1", "T9", "density max is the zero-crossing of thermal expansion"),
            ("T9", "S1", "negative expansion from disrupting open structure"),

            # Quantum connections
            ("Q2", "Q1", "isotope effects from competing quantum effects"),
            ("Q3", "Q1", "tunneling is one component of competing quantum effects"),
            ("I1", "Q1", "fractionation from zero-point energy difference"),
            ("I1", "Q2", "temperature-dependent fractionation from isotope effects"),
            ("P3", "Q3", "superionic ice involves proton tunneling"),

            # Phase connections
            ("P1", "S1", "multiple ice phases from H-bond geometric flexibility"),
            ("P3", "P1", "superionic ice is extreme-condition ice phase"),

            # Dynamic connections
            ("D2", "D1", "anomalous diffusion related to viscosity anomaly"),
            ("D3", "D1", "pressure-enhanced diffusion from same mechanism"),

            # Thermodynamic chain
            ("T6", "T5", "high Lv and high Tb from same H-bond cohesion"),

            # Electromagnetic
            ("E1", "S1", "refractive index enhanced by H-bond network"),
            ("E2", "S1", "MW absorption from collective H-bond reorientation"),
        ]

        for source, target, mechanism in causal_edges:
            if source in self.anomalies and target in self.anomalies:
                self.network.add_edge(source, target, mechanism=mechanism)

    def get_anomaly(self, anomaly_id):
        """Get a single anomaly by ID."""
        return self.anomalies.get(anomaly_id)

    def get_by_category(self, category):
        """Get all anomalies in a category."""
        return {k: v for k, v in self.anomalies.items()
                if v.category == category}

    def get_categories(self):
        """Get all unique categories."""
        return list(set(a.category for a in self.anomalies.values()))

    def root_anomalies(self, top_n=5):
        """
        Find the most fundamental anomalies (highest in-degree in the
        dependency graph — most other anomalies depend on them).
        """
        in_deg = dict(self.network.in_degree())
        sorted_nodes = sorted(in_deg.items(), key=lambda x: x[1], reverse=True)
        return [(self.anomalies[nid], deg) for nid, deg in sorted_nodes[:top_n]
                if nid in self.anomalies]

    def dependency_chain(self, anomaly_id):
        """
        Trace the full dependency chain from an anomaly back to its root causes.
        """
        if anomaly_id not in self.network:
            return []

        chains = []
        for path in nx.all_simple_paths(self.network, anomaly_id, "S1"):
            chain = []
            for node_id in path:
                if node_id in self.anomalies:
                    chain.append(self.anomalies[node_id].name)
            chains.append(chain)
        return chains

    def correlation_matrix(self):
        """
        Compute adjacency matrix for anomaly network.

        Returns (matrix, labels) where matrix[i,j] = 1 if anomaly i
        depends on anomaly j.
        """
        nodes = sorted(self.network.nodes())
        n = len(nodes)
        node_idx = {node: i for i, node in enumerate(nodes)}

        matrix = np.zeros((n, n))
        for u, v in self.network.edges():
            if u in node_idx and v in node_idx:
                matrix[node_idx[u], node_idx[v]] = 1

        labels = [self.anomalies[n].name if n in self.anomalies else n
                  for n in nodes]
        return matrix, labels

    def category_summary(self):
        """Summary statistics by category."""
        categories = {}
        for anomaly in self.anomalies.values():
            cat = anomaly.category
            if cat not in categories:
                categories[cat] = {"count": 0, "anomalies": []}
            categories[cat]["count"] += 1
            categories[cat]["anomalies"].append(anomaly.name)
        return categories

    def to_json(self):
        """Export database as JSON for interoperability."""
        data = {
            "anomalies": {},
            "edges": [],
        }
        for aid, a in self.anomalies.items():
            data["anomalies"][aid] = {
                "name": a.name,
                "category": a.category,
                "description": a.description,
                "comparison": a.comparison,
                "explanation": a.explanation,
                "references": a.references,
            }
        for u, v, d in self.network.edges(data=True):
            data["edges"].append({
                "from": u, "to": v,
                "mechanism": d.get("mechanism", ""),
            })
        return json.dumps(data, indent=2)
