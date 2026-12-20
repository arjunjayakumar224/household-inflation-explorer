# Tile map of the U.S.: each state is colored by its Census region's inflation gap.
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.colors import TwoSlopeNorm
import analysis as a

# (row, column) position of each state on the tile grid
GRID = {"AK": (0, 0), "ME": (0, 11), "VT": (1, 10), "NH": (1, 11),
        "WA": (2, 1), "ID": (2, 2), "MT": (2, 3), "ND": (2, 4), "MN": (2, 5), "IL": (2, 6),
        "WI": (2, 7), "MI": (2, 8), "NY": (2, 9), "RI": (2, 10), "MA": (2, 11),
        "OR": (3, 1), "NV": (3, 2), "WY": (3, 3), "SD": (3, 4), "IA": (3, 5), "IN": (3, 6),
        "OH": (3, 7), "PA": (3, 8), "NJ": (3, 9), "CT": (3, 10),
        "CA": (4, 1), "UT": (4, 2), "CO": (4, 3), "NE": (4, 4), "MO": (4, 5), "KY": (4, 6),
        "WV": (4, 7), "VA": (4, 8), "MD": (4, 9), "DE": (4, 10),
        "AZ": (5, 2), "NM": (5, 3), "KS": (5, 4), "AR": (5, 5), "TN": (5, 6), "NC": (5, 7),
        "SC": (5, 8), "DC": (5, 9),
        "OK": (6, 4), "LA": (6, 5), "MS": (6, 6), "AL": (6, 7), "GA": (6, 8),
        "HI": (7, 0), "TX": (7, 4), "FL": (7, 9)}

# Census region of each state
REGION_OF = {}
for s in "CT ME MA NH RI VT NJ NY PA".split():
    REGION_OF[s] = "Northeast"
for s in "IL IN MI OH WI IA KS MN MO NE ND SD".split():
    REGION_OF[s] = "Midwest"
for s in "DE DC FL GA MD NC SC VA WV AL KY MS TN AR LA OK TX".split():
    REGION_OF[s] = "South"
for s in "AZ CO ID MT NV NM UT WY AK CA HI OR WA".split():
    REGION_OF[s] = "West"


def region_map(income_group, since="2021-01-01"):
    """Map of each region's average gap vs. all households since a start date."""
    gaps = {r: a.inflation_gap(income_group, r).loc[since:].mean() for r in a.REGIONS}
    limit = max(0.1, max(abs(v) for v in gaps.values()))
    norm = TwoSlopeNorm(vmin=-limit, vcenter=0, vmax=limit)
    cmap = plt.get_cmap("RdBu_r")   # red = higher than average, blue = lower

    fig, ax = plt.subplots(figsize=(10, 6))
    for state, (row, col) in GRID.items():
        level = norm(gaps[REGION_OF[state]])
        ax.add_patch(FancyBboxPatch((col + 0.05, -row + 0.05), 0.9, 0.9,
                                    boxstyle="round,pad=0,rounding_size=0.12",
                                    fc=cmap(level), ec="white", lw=1.5))
        text_color = "white" if abs(level - 0.5) > 0.3 else "#1B1B1B"
        x = col + (0.4 if state == "TX" else 0.5)
        y = -row + (0.4 if state == "TX" else 0.5)
        ax.text(x, y, state, ha="center", va="center", fontsize=9, color=text_color)

    # Dallas-Fort Worth marked on Texas
    ax.plot(4.78, -6.22, marker="*", ms=14, mfc="#FFD23F", mec="#1B1B1B")

    sm = plt.cm.ScalarMappable(norm=norm, cmap=cmap)
    fig.colorbar(sm, ax=ax, shrink=0.7, label="Points")
    short = {"Northeast": "NE", "Midwest": "MW", "South": "S", "West": "W", "Dallas-Fort Worth": "DFW"}
    values = "   ".join(f"{short[r]} {gaps[r]:+.2f}" for r in short)
    ax.set_title(f"Gap vs. all households since {pd.Timestamp(since):%Y}: {income_group}\n{values}",
                 fontsize=10)
    ax.set_xlim(-0.1, 12.1)
    ax.set_ylim(-7.2, 1.1)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    return fig

def interactive_map(income_group, since="2021-01-01"):
    """Interactive map with real state shapes. Hover over a state to see its numbers."""
    import plotly.graph_objects as go

    gaps = {r: a.inflation_gap(income_group, r).loc[since:].mean() for r in a.REGIONS}
    limit = max(0.1, max(abs(v) for v in gaps.values()))
    states = list(REGION_OF)
    regions = [REGION_OF[s] for s in states]

    fig = go.Figure(go.Choropleth(
        locations=states, locationmode="USA-states",
        z=[gaps[r] for r in regions], zmin=-limit, zmax=limit, colorscale="RdBu_r",
        customdata=regions, marker_line_color="white", colorbar_title="Points",
        hovertemplate="<b>%{location}</b> (%{customdata})<br>Gap: %{z:+.3f} points<extra></extra>"))

    # Dallas-Fort Worth as a star
    fig.add_trace(go.Scattergeo(
        lon=[-96.80], lat=[32.78], mode="markers+text", text=["DFW"], textposition="top center",
        marker=dict(size=14, symbol="star", color="#FFD23F", line=dict(width=1, color="#1B1B1B")),
        hovertemplate=f"<b>Dallas-Fort Worth</b><br>Gap: {gaps['Dallas-Fort Worth']:+.3f} points<extra></extra>",
        showlegend=False))

    fig.update_layout(
        title=f"Inflation gap vs. all households since {pd.Timestamp(since):%Y}: {income_group}",
        geo_scope="usa", margin=dict(l=0, r=0, t=50, b=0))
    return fig
