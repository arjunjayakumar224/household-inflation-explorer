# Inflation calculations for the Household Inflation Explorer.
# The app imports this file:  import analysis

from pathlib import Path
import pandas as pd

DATA = Path(__file__).parent / "data" / "clean"

_long = pd.read_csv(DATA / "inflation.csv", parse_dates=["date"])
infl = _long.pivot(index="date", columns=["area", "category"], values="inflation").asfreq("MS")
weights = pd.read_csv(DATA / "weights.csv", index_col=0)

REGIONS = ["U.S.", "Northeast", "Midwest", "South", "West", "Dallas-Fort Worth"]
INCOME_GROUPS = list(weights.columns)
CATEGORIES = list(weights.index)


def latest_month(region="U.S."):
    return official_inflation(region).dropna().index[-1]


def official_inflation(region):
    return infl[(region, "All items")]


def household_inflation(income_group, region, custom_weights=None):
    w = weights[income_group] if custom_weights is None else pd.Series(custom_weights, dtype=float)
    w = w / w.sum()
    total = 0
    for category, share in w.items():
        col = "All items" if category == "Other" else category
        total = total + share * infl[(region, col)]
    return total


def inflation_gap(income_group, region, custom_weights=None):
    return (household_inflation(income_group, region, custom_weights)
            - household_inflation("All households", region))


def contributions(income_group, region, date, custom_weights=None):
    w = weights[income_group] if custom_weights is None else pd.Series(custom_weights, dtype=float)
    w = w / w.sum()
    date = pd.Timestamp(date)
    return pd.Series({cat: share * infl.loc[date, (region, "All items" if cat == "Other" else cat)]
                      for cat, share in w.items()})
