from __future__ import annotations

import pandas as pd

from utils.data import SHIP_MODE_ORDER


def compute_route_table(
    fdf: pd.DataFrame,
    lead_col: str,
    threshold: float,
    min_shipments: int,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    if fdf.empty:
        empty = pd.DataFrame(
            columns=[
                "Rank", "Route", "Factory", "State/Province", "Region",
                "shipments", "avg_lead", "median_lead", "std_lead",
                "delay_freq", "Efficiency Score",
            ]
        )
        return empty, empty.copy()

    all_routes = (
        fdf.groupby(["Route", "Factory", "State/Province", "Region"], as_index=False)
        .agg(
            shipments=("Order ID", "count"),
            avg_lead=(lead_col, "mean"),
            median_lead=(lead_col, "median"),
            std_lead=(lead_col, "std"),
            delay_freq=(lead_col, lambda s: (s > threshold).mean() * 100.0),
        )
    )
    all_routes["std_lead"] = all_routes["std_lead"].fillna(0.0)

    valid_routes = all_routes[all_routes["shipments"] >= min_shipments].copy()
    if valid_routes.empty:
        valid_routes["Efficiency Score"] = pd.Series(dtype=float)
        valid_routes["Rank"] = pd.Series(dtype=int)
        return all_routes, valid_routes

    mn = valid_routes["avg_lead"].min()
    mx = valid_routes["avg_lead"].max()
    if mx == mn:
        valid_routes["Efficiency Score"] = 100.0
    else:
        valid_routes["Efficiency Score"] = 100.0 * (mx - valid_routes["avg_lead"]) / (mx - mn)

    valid_routes = valid_routes.sort_values(
        by=["avg_lead", "shipments", "Route"],
        ascending=[True, False, True],
    ).reset_index(drop=True)
    valid_routes["Rank"] = range(1, len(valid_routes) + 1)
    return all_routes, valid_routes


def compute_state_summary(fdf: pd.DataFrame, lead_col: str, threshold: float) -> pd.DataFrame:
    us_df = fdf[fdf["Country/Region"] == "United States"]
    if us_df.empty:
        return pd.DataFrame(
            columns=["State/Province", "State Code", "Region", "shipments", "avg_lead", "delay_freq"]
        )
    return (
        us_df.groupby(["State/Province", "State Code", "Region"], as_index=False)
        .agg(
            shipments=("Order ID", "count"),
            avg_lead=(lead_col, "mean"),
            delay_freq=(lead_col, lambda s: (s > threshold).mean() * 100.0),
        )
        .sort_values("avg_lead", ascending=False)
        .reset_index(drop=True)
    )


def compute_region_summary(fdf: pd.DataFrame, lead_col: str, threshold: float) -> pd.DataFrame:
    if fdf.empty:
        return pd.DataFrame(columns=["Region", "shipments", "avg_lead", "delay_freq"])
    return (
        fdf.groupby("Region", as_index=False)
        .agg(
            shipments=("Order ID", "count"),
            avg_lead=(lead_col, "mean"),
            delay_freq=(lead_col, lambda s: (s > threshold).mean() * 100.0),
        )
        .sort_values("avg_lead", ascending=True)
        .reset_index(drop=True)
    )


def compute_ship_mode_summary(fdf: pd.DataFrame, lead_col: str, threshold: float) -> pd.DataFrame:
    if fdf.empty:
        return pd.DataFrame(columns=["Ship Mode", "shipments", "avg_lead", "std_lead", "delay_freq"])
    out = (
        fdf.groupby("Ship Mode", as_index=False)
        .agg(
            shipments=("Order ID", "count"),
            avg_lead=(lead_col, "mean"),
            std_lead=(lead_col, "std"),
            delay_freq=(lead_col, lambda s: (s > threshold).mean() * 100.0),
        )
    )
    out["std_lead"] = out["std_lead"].fillna(0.0)
    order_map = {m: i for i, m in enumerate(SHIP_MODE_ORDER)}
    out["_order"] = out["Ship Mode"].map(order_map).fillna(99)
    return out.sort_values("_order").drop(columns=["_order"]).reset_index(drop=True)
