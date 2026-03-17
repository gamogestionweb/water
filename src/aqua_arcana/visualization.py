"""
Publication-quality visualization styling for the Hydrogen Bond Continuum.

Provides consistent matplotlib styling, color palettes, and helper
functions for generating figures across all notebooks and chapters.
"""

import matplotlib.pyplot as plt
import matplotlib as mpl
import numpy as np
from matplotlib.colors import LinearSegmentedColormap


# === COLOR PALETTES ===

# Primary palette: water-inspired scientific colors
WATER_COLORS = {
    "deep_ocean": "#0C4A6E",      # Deep blue
    "ocean": "#0369A1",            # Medium blue
    "surface": "#38BDF8",          # Light blue
    "ice": "#BAE6FD",             # Pale ice blue
    "glacier": "#E0F2FE",         # Near-white blue
    "hydrothermal": "#DC2626",    # Vent red
    "magma": "#F97316",           # Deep Earth orange
    "quantum": "#7C3AED",         # Quantum violet
    "organic": "#059669",          # Life green
    "mineral": "#78716C",          # Rock gray
    "gold": "#D97706",            # Highlight gold
    "dark": "#1E293B",            # Near-black for text
}

# Sequential palette for temperature scales
TEMP_CMAP = LinearSegmentedColormap.from_list(
    "water_temp",
    ["#0C4A6E", "#0369A1", "#38BDF8", "#FCD34D", "#F97316", "#DC2626"],
    N=256,
)

# Diverging palette for isotope anomalies (cold-warm)
ISOTOPE_CMAP = LinearSegmentedColormap.from_list(
    "isotope_div",
    ["#0C4A6E", "#38BDF8", "#F8FAFC", "#FCD34D", "#DC2626"],
    N=256,
)

# Categorical palette for anomaly categories
CATEGORY_COLORS = {
    "thermodynamic": "#0369A1",
    "structural": "#7C3AED",
    "dynamic": "#059669",
    "phase": "#DC2626",
    "quantum": "#D97706",
    "electromagnetic": "#0891B2",
    "isotopic": "#4F46E5",
    "solvent": "#16A34A",
}

# Scale-bridging color sequence (quantum → planetary)
SCALE_COLORS = [
    "#7C3AED",  # Quantum (violet)
    "#4F46E5",  # Molecular (indigo)
    "#0369A1",  # Network (blue)
    "#059669",  # Biological (green)
    "#D97706",  # Geological (amber)
    "#DC2626",  # Planetary (red)
]

SCALE_LABELS = [
    "Quantum\n(10⁻¹⁵ m)",
    "Molecular\n(10⁻¹⁰ m)",
    "Network\n(10⁻⁹ m)",
    "Biological\n(10⁻⁶ m)",
    "Geological\n(10³ m)",
    "Planetary\n(10⁷ m)",
]


def set_publication_style():
    """
    Set matplotlib rcParams for publication-quality figures.

    Follows guidelines from:
    - Nature figure preparation guidelines
    - ACS style for Chemical Reviews
    """
    plt.rcParams.update({
        # Font
        "font.family": "sans-serif",
        "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"],
        "font.size": 10,
        "axes.labelsize": 11,
        "axes.titlesize": 12,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "legend.fontsize": 9,

        # Figure
        "figure.figsize": (7.0, 5.0),
        "figure.dpi": 150,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.1,

        # Axes
        "axes.linewidth": 0.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": False,
        "axes.prop_cycle": mpl.cycler(color=[
            WATER_COLORS["deep_ocean"],
            WATER_COLORS["hydrothermal"],
            WATER_COLORS["quantum"],
            WATER_COLORS["organic"],
            WATER_COLORS["gold"],
            WATER_COLORS["surface"],
        ]),

        # Lines
        "lines.linewidth": 1.5,
        "lines.markersize": 5,

        # Ticks
        "xtick.direction": "out",
        "ytick.direction": "out",
        "xtick.major.size": 4,
        "ytick.major.size": 4,
        "xtick.minor.size": 2,
        "ytick.minor.size": 2,
        "xtick.major.width": 0.8,
        "ytick.major.width": 0.8,

        # Legend
        "legend.frameon": False,
        "legend.loc": "best",

        # Grid (when used)
        "grid.alpha": 0.3,
        "grid.linewidth": 0.5,

        # Math text
        "mathtext.fontset": "dejavusans",
    })


def figure_single(width=3.5, height=2.8):
    """Create a single-column figure (Nature/Science width)."""
    fig, ax = plt.subplots(figsize=(width, height))
    return fig, ax


def figure_double(width=7.0, height=3.5):
    """Create a double-column figure."""
    fig, ax = plt.subplots(figsize=(width, height))
    return fig, ax


def figure_panel(nrows, ncols, width=7.0, height=None, **kwargs):
    """Create a multi-panel figure with consistent styling."""
    if height is None:
        height = 2.5 * nrows
    fig, axes = plt.subplots(nrows, ncols, figsize=(width, height), **kwargs)
    fig.subplots_adjust(hspace=0.35, wspace=0.3)
    return fig, axes


def add_scale_bar(ax, x, y, length, label, color=WATER_COLORS["dark"]):
    """Add a scale bar to an axis."""
    ax.plot([x, x + length], [y, y], color=color, linewidth=2,
            solid_capstyle="butt")
    ax.text(x + length / 2, y, label, ha="center", va="bottom",
            fontsize=8, color=color)


def annotate_with_arrow(ax, text, xy, xytext, **kwargs):
    """Add an annotation with a clean arrow."""
    default_kwargs = {
        "fontsize": 9,
        "arrowprops": dict(arrowstyle="->", color=WATER_COLORS["dark"],
                          lw=0.8),
        "color": WATER_COLORS["dark"],
    }
    default_kwargs.update(kwargs)
    ax.annotate(text, xy=xy, xytext=xytext, **default_kwargs)


def save_figure(fig, name, formats=("png", "pdf"), output_dir="../figures"):
    """Save figure in multiple formats for publication."""
    import os
    os.makedirs(output_dir, exist_ok=True)
    for fmt in formats:
        filepath = os.path.join(output_dir, f"{name}.{fmt}")
        fig.savefig(filepath, dpi=300, bbox_inches="tight",
                    facecolor="white", edgecolor="none")


def plot_scale_bridge_diagram(ax=None):
    """
    Create the central scale-bridging diagram showing how the hydrogen
    bond connects phenomena across 15 orders of magnitude.
    """
    if ax is None:
        fig, ax = plt.subplots(figsize=(10, 6))

    scales = np.array([-15, -10, -9, -6, 3, 7])
    phenomena = [
        "Proton tunneling\n& zero-point energy",
        "Isotope fractionation\n& H-bond geometry",
        "H-bond network\n& cooperativity",
        "Hydration shells\n& protein folding",
        "Ice cores & ocean\nsediment records",
        "Water cycle\n& climate regulation",
    ]
    connections = [
        "Nuclear quantum\neffects",
        "Molecular\nvibrations",
        "Network\ntopology",
        "Biological\nfunction",
        "Geological\nrecord",
        "",
    ]

    for i, (s, label, color) in enumerate(zip(scales, phenomena, SCALE_COLORS)):
        # Node
        ax.scatter(s, 0, s=300, c=color, zorder=5, edgecolors="white",
                   linewidth=2)
        # Label above
        ax.text(s, 0.5, label, ha="center", va="bottom", fontsize=8,
                fontweight="bold", color=color)
        # Scale label below
        ax.text(s, -0.5, f"10$^{{{s}}}$ m", ha="center", va="top",
                fontsize=8, color=WATER_COLORS["mineral"])

    # Connecting arrows
    for i in range(len(scales) - 1):
        ax.annotate(
            "", xy=(scales[i + 1], 0), xytext=(scales[i], 0),
            arrowprops=dict(arrowstyle="->", color=WATER_COLORS["dark"],
                          lw=1.5, connectionstyle="arc3,rad=0.2"),
        )
        # Connection label
        mid_x = (scales[i] + scales[i + 1]) / 2
        if connections[i]:
            ax.text(mid_x, 0.15, connections[i], ha="center", va="bottom",
                    fontsize=7, style="italic", color=WATER_COLORS["mineral"])

    # Title arc
    ax.text(np.mean(scales), 1.8,
            "THE HYDROGEN BOND CONTINUUM",
            ha="center", va="center", fontsize=14, fontweight="bold",
            color=WATER_COLORS["deep_ocean"])
    ax.text(np.mean(scales), 1.4,
            "One molecular interaction — fifteen orders of magnitude",
            ha="center", va="center", fontsize=10, style="italic",
            color=WATER_COLORS["ocean"])

    ax.set_xlim(scales[0] - 3, scales[-1] + 3)
    ax.set_ylim(-1.5, 2.5)
    ax.axis("off")

    return ax
