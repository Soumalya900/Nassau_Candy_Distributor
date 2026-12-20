"""Data loading, cleaning, factory mapping, and feature engineering."""

from __future__ import annotations

from pathlib import Path
import pandas as pd
import streamlit as st

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "Nassau_Candy_Distributor.csv"

FACTORY_MAP: dict[str, str] = {
    "Wonka Bar - Nutty Crunch Surprise": "Lot's O' Nuts",
    "Wonka Bar - Fudge Mallows": "Lot's O' Nuts",
    "Wonka Bar -Scrumdiddlyumptious": "Lot's O' Nuts",
    "Wonka Bar - Milk Chocolate": "Wicked Choccy's",
    "Wonka Bar - Triple Dazzle Caramel": "Wicked Choccy's",
    "Laffy Taffy": "Sugar Shack",
    "SweeTARTS": "Sugar Shack",
    "Nerds": "Sugar Shack",
    "Fun Dip": "Sugar Shack",
    "Fizzy Lifting Drinks": "Sugar Shack",
    "Everlasting Gobstopper": "Secret Factory",
    "Lickable Wallpaper": "Secret Factory",
    "Wonka Gum": "Secret Factory",
    "Hair Toffee": "The Other Factory",
    "Kazookles": "The Other Factory",
}

FACTORY_COORDS: dict[str, tuple[float, float]] = {
    "Lot's O' Nuts": (32.881893, -111.768036),
    "Wicked Choccy's": (32.076176, -81.088371),
    "Sugar Shack": (48.11914, -96.18115),
    "Secret Factory": (41.446333, -90.565487),
    "The Other Factory": (35.1175, -89.971107),
}

US_STATE_CODES: dict[str, str] = {
    "Alabama": "AL",
    "Alaska": "AK",
    "Arizona": "AZ",
    "Arkansas": "AR",
    "California": "CA",
    "Colorado": "CO",
    "Connecticut": "CT",
    "Delaware": "DE",
    "District of Columbia": "DC",
    "Florida": "FL",
    "Georgia": "GA",
    "Hawaii": "HI",
    "Idaho": "ID",
    "Illinois": "IL",
    "Indiana": "IN",
    "Iowa": "IA",
    "Kansas": "KS",
    "Kentucky": "KY",
    "Louisiana": "LA",
    "Maine": "ME",
    "Maryland": "MD",
    "Massachusetts": "MA",
    "Michigan": "MI",
    "Minnesota": "MN",
    "Mississippi": "MS",
    "Missouri": "MO",
    "Montana": "MT",
    "Nebraska": "NE",
    "Nevada": "NV",
    "New Hampshire": "NH",
    "New Jersey": "NJ",
    "New Mexico": "NM",
    "New York": "NY",
    "North Carolina": "NC",
    "North Dakota": "ND",
    "Ohio": "OH",
    "Oklahoma": "OK",
    "Oregon": "OR",
    "Pennsylvania": "PA",
    "Rhode Island": "RI",
    "South Carolina": "SC",
    "South Dakota": "SD",
    "Tennessee": "TN",
    "Texas": "TX",
    "Utah": "UT",
    "Vermont": "VT",
    "Virginia": "VA",
    "Washington": "WA",
    "West Virginia": "WV",
    "Wisconsin": "WI",
    "Wyoming": "WY",
}

SHIP_MODE_ORDER: list[str] = ["Same Day", "First Class", "Second Class", "Standard Class"]


def _parse_dd_mm_dates(series: pd.Series) -> pd.Series:
    """Parse dd-mm-yyyy dates, falling back to dd-mm-yy when two-digit years are used."""
    parsed = pd.to_datetime(series, format="%d-%m-%Y", errors="coerce")
    fallback = pd.to_datetime(series, format="%d-%m-%y", errors="coerce")
    return parsed.fillna(fallback)


def clean_shipments_df(raw_df: pd.DataFrame) -> pd.DataFrame:
    """Clean raw distributor records and derive lead times, factories, and route keys."""
    df = raw_df.copy()

    # Strip whitespace on all text columns
    text_cols = df.select_dtypes(include=["object", "string"]).columns
    for col in text_cols:
        df[col] = df[col].astype(str).str.strip()

    # Zero-pad US postal codes to 5 digits while leaving Canadian postal prefixes intact
    us_mask = df["Country/Region"] == "United States"
    df.loc[us_mask, "Postal Code"] = df.loc[us_mask, "Postal Code"].str.zfill(5)

    # Parse dates and compute raw lead time
    df["Order Date"] = _parse_dd_mm_dates(df["Order Date"])
    df["Ship Date"] = _parse_dd_mm_dates(df["Ship Date"])
    df = df.dropna(subset=["Order Date", "Ship Date"]).copy()

    df["Lead Time"] = (df["Ship Date"] - df["Order Date"]).dt.days
    df = df[df["Lead Time"] >= 0].copy()

    # Adjust lead time per original Order ID year to remove multi-year date-shift offset
    df["ID Year"] = df["Order ID"].str.split("-").str[1].astype(int)
    df["Lead Time Adj"] = df["Lead Time"] - df.groupby("ID Year")["Lead Time"].transform("min")

    # Factory and route attributes
    df["Factory"] = df["Product Name"].map(FACTORY_MAP)
    df = df.dropna(subset=["Factory"]).copy()
    df["Route"] = df["Factory"] + " \u2192 " + df["State/Province"]

    df["Mode Group"] = df["Ship Mode"].apply(
        lambda m: "Standard" if m == "Standard Class" else "Expedited"
    )
    df["State Code"] = df["State/Province"].map(US_STATE_CODES)
    return df


@st.cache_data
def load_data(path: str | Path = DATA_PATH) -> pd.DataFrame:
    """Load and cache cleaned shipment line items from CSV."""
    raw = pd.read_csv(path, dtype={"Postal Code": str})
    return clean_shipments_df(raw)


def get_factory_locations() -> pd.DataFrame:
    """Return a DataFrame of the five factories and their geographic coordinates."""
    rows = [
        {"Factory": name, "lat": coords[0], "lon": coords[1]}
        for name, coords in FACTORY_COORDS.items()
    ]
    return pd.DataFrame(rows)
