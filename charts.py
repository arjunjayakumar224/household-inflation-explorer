# Charts for the Household Inflation Explorer. Each function returns a matplotlib figure.

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import analysis as a

RED, TEAL, DARK, AMBER = "#C8414F", "#2E7D7A", "#0F3D3E", "#E0A43A"
GROUP_COLORS = ["#C8414F", "#E0A43A", "#8AA05A", "#2E7D7A", "#4F5D75"]  # lowest -> highest


def _clean(ax):
    for side in ["top", "right"]:
        ax.spines[side].set_visible(False)


def line_chart(income_group, region, start="2019-01-01", end=None, custom_weights=None):
    """Household inflation vs. all households (same method) and official CPI."""
    end = end or a.latest_month(region)
    hh = a.household_inflation(income_group, region, custom_weights).loc[start:end].dropna()
    base = a.household_inflation("All households", region).loc[start:end].dropna()
    off = a.official_inflation(region).loc[start:end].dropna()
    label = "Your budget" if custom_weights else income_group

    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(hh.index, hh.values, color=RED, lw=2.2, label=label)
    ax.plot(base.index, base.values, color=TEAL, lw=2, label="All households (same method)")
    ax.plot(off.index, off.values, color=DARK, lw=1.5, ls=":", label="Official CPI")
    ax.axhline(0, color="#999999", lw=0.8)
    ax.set_title(f"12-month inflation: {label}, {region}")
    ax.set_ylabel("Percent")
    ax.legend(frameon=False)
    _clean(ax)
    fig.tight_layout()
    return fig

def contribution_chart(income_group, region, date=None, custom_weights=None):
    """How many points each category adds to the household rate on one date."""
    date = pd.Timestamp(date) if date else a.latest_month(region)
    c = a.contributions(income_group, region, date, custom_weights).sort_values()

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.barh(c.index, c.values, color=[TEAL if v >= 0 else AMBER for v in c.values])
    for i, v in enumerate(c.values):
        ax.text(v, i, f" {v:.2f} ", va="center", ha="left" if v >= 0 else "right", fontsize=9)
    ax.axvline(0, color="#999999", lw=0.8)
    label = "Your budget" if custom_weights else income_group
    ax.set_title(f"What makes up {c.sum():.2f}%: {label}, {region}, {date:%b %Y}")
    ax.set_xlabel("Percentage points")
    _clean(ax)
    fig.tight_layout()
    return fig

def regional_gap_chart(since="2021-01-01"):
    """Average gap from all households, by region and income group."""
    groups = [g for g in a.INCOME_GROUPS if g != "All households"]
    table = pd.DataFrame({r: {g: a.inflation_gap(g, r).loc[since:].mean() for g in groups}
                          for r in a.REGIONS})

    fig, ax = plt.subplots(figsize=(10, 4.5))
    table.T.plot(kind="bar", ax=ax, width=0.8, color=GROUP_COLORS)
    ax.axhline(0, color="#999999", lw=0.8)
    ax.set_title(f"Average inflation gap vs. all households since {pd.Timestamp(since):%Y}")
    ax.set_ylabel("Percentage points")
    ax.set_xlabel("")
    ax.tick_params(axis="x", rotation=0)
    ax.legend(frameon=False, ncol=5, fontsize=9, loc="upper center", bbox_to_anchor=(0.5, -0.1))
    _clean(ax)
    fig.tight_layout()
    return fig

def price_change_chart(start="2021-01-01", region="U.S."):
    """Total price rise by category since a start date."""
    raw = pd.read_csv(Path(__file__).parent / "data" / "raw" / "cpi_raw.csv", parse_dates=["date"])
    lv = raw[raw["area"] == region].pivot(index="date", columns="category", values="index")
    end = a.latest_month(region)
    change = ((lv.loc[end] / lv.loc[pd.Timestamp(start)] - 1) * 100).sort_values()

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.barh(change.index, change.values,
            color=[DARK if c == "All items" else TEAL for c in change.index])
    for i, v in enumerate(change.values):
        ax.text(v, i, f" +{v:.0f}%", va="center", fontsize=9)
    ax.set_title(f"Total price rise, {pd.Timestamp(start):%b %Y} to {end:%b %Y} ({region})")
    ax.set_xlabel("Percent")
    _clean(ax)
    fig.tight_layout()
    return fig