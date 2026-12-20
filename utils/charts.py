from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from utils.data import SHIP_MODE_ORDER
from utils.theme import (
    FONT_SANS,
    MODE_PALETTE,
    PLOTLY_TEMPLATE_NAME,
    SEQUENTIAL_RAMP,
    TOKENS,
)

TIMELINE_MODE_COLORS: dict[str, str] = {
    "Same Day": "#1B7F6E",
    "First Class": "#2563EB",
    "Second Class": "#D97706",
    "Standard Class": "#9F1239",
}

TIMELINE_MODE_SYMBOLS: dict[str, str] = {
    "Same Day": "circle",
    "First Class": "diamond",
    "Second Class": "square",
    "Standard Class": "triangle-up",
}

FACTORY_LABEL_OFFSETS: dict[str, tuple[float, float]] = {
    "Lot's O' Nuts": (30.8, -113.8),
    "Wicked Choccy's": (31.6, -77.2),
    "Sugar Shack": (49.3, -96.2),
    "Secret Factory": (43.4, -88.2),
    "The Other Factory": (33.0, -92.3),
}


def _sequential_colorscale() -> list[list]:
    return [
        [0.0, SEQUENTIAL_RAMP[0]],
        [0.25, SEQUENTIAL_RAMP[1]],
        [0.5, SEQUENTIAL_RAMP[2]],
        [0.75, SEQUENTIAL_RAMP[3]],
        [1.0, SEQUENTIAL_RAMP[4]],
    ]


def chart_route_rank_bars(df_routes: pd.DataFrame, kind: str = "fastest") -> go.Figure:
    if kind == "fastest":
        sub = df_routes.sort_values(
            by=["avg_lead", "shipments", "Route"], ascending=[True, False, True]
        ).head(10)
        sub = sub.sort_values(by=["avg_lead", "Route"], ascending=[False, False])
        bar_color = TOKENS["fast"]
    else:
        sub = df_routes.sort_values(
            by=["avg_lead", "shipments", "Route"], ascending=[False, False, True]
        ).head(10)
        sub = sub.sort_values(by=["avg_lead", "Route"], ascending=[True, True])
        bar_color = TOKENS["slow"]

    fig = go.Figure(
        go.Bar(
            x=sub["avg_lead"],
            y=sub["Route"],
            orientation="h",
            width=0.6,
            marker_color=bar_color,
            text=[f"{v:.1f} d" for v in sub["avg_lead"]],
            textposition="outside",
            cliponaxis=False,
            customdata=sub[["shipments", "delay_freq", "Efficiency Score"]].to_numpy(),
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Avg Lead Time: %{x:.1f} days<br>"
                "Shipments: %{customdata[0]:,}<br>"
                "Delay Frequency: %{customdata[1]:.1f}%<br>"
                "Efficiency Score: %{customdata[2]:.1f}/100"
                "<extra></extra>"
            ),
        )
    )
    max_val = float(sub["avg_lead"].max()) if not sub.empty else 6.0
    x_max = 6.0 if max_val <= 5.5 else max_val * 1.18
    fig.update_layout(
        template=PLOTLY_TEMPLATE_NAME,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=340,
        margin=dict(l=24, r=42, t=8, b=40),
        xaxis=dict(
            title=dict(text="Average lead time (days)", standoff=10),
            range=[0, x_max],
            dtick=1 if x_max <= 7 else None,
            showgrid=True,
            gridcolor=TOKENS["grid_track"],
            linecolor=TOKENS["muted_ink"],
        ),
        yaxis=dict(
            title=None,
            showgrid=False,
            automargin=True,
            ticklabelstandoff=8,
        ),
        showlegend=False,
    )
    return fig


def chart_us_choropleth(state_df: pd.DataFrame, factory_locs: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    if not state_df.empty:
        fig.add_trace(
            go.Choropleth(
                locations=state_df["State Code"],
                z=state_df["avg_lead"],
                locationmode="USA-states",
                colorscale=_sequential_colorscale(),
                marker_line_color=TOKENS["bg_card"],
                marker_line_width=1.0,
                colorbar=dict(
                    title=dict(text="Avg Lead (Days)", font=dict(size=12, color=TOKENS["muted_ink"])),
                    thickness=12,
                    len=0.72,
                    tickfont=dict(size=11, color=TOKENS["muted_ink"]),
                ),
                customdata=state_df[["State/Province", "shipments", "avg_lead", "delay_freq"]].to_numpy(),
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "Shipments: %{customdata[1]:,}<br>"
                    "Avg Lead Time: %{customdata[2]:.1f} days<br>"
                    "Delay Frequency: %{customdata[3]:.1f}%"
                    "<extra></extra>"
                ),
                name="US States",
            )
        )

    for _, row in factory_locs.iterrows():
        name = str(row["Factory"])
        lat, lon = float(row["lat"]), float(row["lon"])
        lbl_lat, lbl_lon = FACTORY_LABEL_OFFSETS.get(name, (lat + 1.4, lon))
        fig.add_trace(
            go.Scattergeo(
                lon=[lon, lbl_lon],
                lat=[lat, lbl_lat],
                mode="lines",
                line=dict(width=1.1, color=TOKENS["ink"]),
                hoverinfo="skip",
                showlegend=False,
            )
        )

    fig.add_trace(
        go.Scattergeo(
            lon=factory_locs["lon"],
            lat=factory_locs["lat"],
            text=factory_locs["Factory"],
            mode="markers",
            marker=dict(
                size=10,
                color=TOKENS["slow"],
                symbol="diamond",
                line=dict(width=1.5, color=TOKENS["bg_page"]),
            ),
            hovertemplate="<b>Factory: %{text}</b><br>Lat: %{lat:.3f}, Lon: %{lon:.3f}<extra></extra>",
            name="Factories",
        )
    )

    label_lats = [FACTORY_LABEL_OFFSETS.get(str(r["Factory"]), (float(r["lat"]) + 1.4, float(r["lon"])))[0] for _, r in factory_locs.iterrows()]
    label_lons = [FACTORY_LABEL_OFFSETS.get(str(r["Factory"]), (float(r["lat"]) + 1.4, float(r["lon"])))[1] for _, r in factory_locs.iterrows()]
    fig.add_trace(
        go.Scattergeo(
            lon=label_lons,
            lat=label_lats,
            text=factory_locs["Factory"],
            mode="text",
            textposition="middle center",
            textfont=dict(
                family=FONT_SANS,
                size=11,
                weight="bold",
                color=TOKENS["ink"],
                shadow="0 0 6px #FAF6F0, 0 0 6px #FAF6F0, 1px 1px 0 #FAF6F0, -1px -1px 0 #FAF6F0",
            ),
            hoverinfo="skip",
            name="Factory Labels",
        )
    )

    fig.update_layout(
        template=PLOTLY_TEMPLATE_NAME,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=420,
        margin=dict(l=0, r=0, t=8, b=8),
        geo=dict(
            scope="usa",
            projection_type="albers usa",
            bgcolor="rgba(0,0,0,0)",
            lakecolor=TOKENS["bg_card"],
            landcolor=TOKENS["bg_page"],
            showlakes=True,
            subunitcolor=TOKENS["grid_track"],
        ),
        showlegend=False,
    )
    return fig


def chart_region_bars(region_df: pd.DataFrame) -> go.Figure:
    sub = region_df.sort_values("avg_lead", ascending=True)
    fig = make_subplots(
        rows=1,
        cols=2,
        shared_yaxes=True,
        horizontal_spacing=0.14,
        subplot_titles=("Avg Lead Time (Days)", "Delay Frequency (%)"),
    )

    fig.add_trace(
        go.Bar(
            x=sub["avg_lead"],
            y=sub["Region"],
            orientation="h",
            marker_color=TOKENS["fast"],
            text=[f"{v:.1f} d" for v in sub["avg_lead"]],
            textposition="outside",
            cliponaxis=False,
            customdata=sub[["shipments"]].to_numpy(),
            hovertemplate="<b>%{y}</b><br>Avg Lead: %{x:.1f} days<br>Shipments: %{customdata[0]:,}<extra></extra>",
            showlegend=False,
        ),
        row=1,
        col=1,
    )

    fig.add_trace(
        go.Bar(
            x=sub["delay_freq"],
            y=sub["Region"],
            orientation="h",
            marker_color=TOKENS["slow"],
            text=[f"{v:.1f}%" for v in sub["delay_freq"]],
            textposition="outside",
            cliponaxis=False,
            customdata=sub[["shipments"]].to_numpy(),
            hovertemplate="<b>%{y}</b><br>Delay Frequency: %{x:.1f}%<br>Shipments: %{customdata[0]:,}<extra></extra>",
            showlegend=False,
        ),
        row=1,
        col=2,
    )

    max_lt = float(sub["avg_lead"].max()) if not sub.empty else 1.0
    max_dl = float(sub["delay_freq"].max()) if not sub.empty else 10.0
    fig.update_layout(
        template=PLOTLY_TEMPLATE_NAME,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=280,
        margin=dict(l=24, r=42, t=34, b=36),
    )
    fig.update_xaxes(range=[0, max_lt * 1.28], showgrid=True, gridcolor=TOKENS["grid_track"], row=1, col=1)
    fig.update_xaxes(range=[0, max(max_dl * 1.32, 5.0)], showgrid=True, gridcolor=TOKENS["grid_track"], row=1, col=2)
    fig.update_yaxes(showgrid=False, automargin=True, ticklabelstandoff=8)
    return fig


def chart_state_bottlenecks(state_df: pd.DataFrame) -> go.Figure:
    med_x = float(state_df["shipments"].median())
    med_y = float(state_df["avg_lead"].median())
    sub = state_df.copy()
    sub["Status"] = (
        (sub["shipments"] > med_x) & (sub["avg_lead"] > med_y)
    ).map({True: "Congestion-Prone", False: "Other States"})

    fig = px.scatter(
        sub,
        x="shipments",
        y="avg_lead",
        size="shipments",
        color="Status",
        text="State Code",
        color_discrete_map={
            "Congestion-Prone": TOKENS["slow"],
            "Other States": TOKENS["fast"],
        },
        size_max=28,
        log_x=True,
        hover_name="State/Province",
        custom_data=["Region", "delay_freq"],
    )
    fig.update_traces(
        textposition="top center",
        textfont=dict(size=10, color=TOKENS["ink"]),
        marker=dict(line=dict(width=1, color=TOKENS["primary"]), opacity=0.88),
        hovertemplate=(
            "<b>%{hovertext}</b> (%{customdata[0]})<br>"
            "Shipments: %{x:,}<br>"
            "Avg Lead Time: %{y:.1f} days<br>"
            "Delay Frequency: %{customdata[1]:.1f}%"
            "<extra></extra>"
        ),
    )
    fig.add_vline(x=med_x, line_dash="dot", line_color=TOKENS["muted_ink"], line_width=1)
    fig.add_hline(y=med_y, line_dash="dot", line_color=TOKENS["muted_ink"], line_width=1)
    fig.update_layout(
        template=PLOTLY_TEMPLATE_NAME,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=340,
        margin=dict(l=64, r=20, t=12, b=40),
        xaxis=dict(title=dict(text="Shipments (Log Scale)", standoff=10), showgrid=False),
        yaxis=dict(
            title=dict(text="Average Lead Time (Days)", standoff=14),
            showgrid=True,
            gridcolor=TOKENS["grid_track"],
            automargin=True,
            ticklabelstandoff=8,
        ),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title=None),
    )
    return fig


def chart_mode_avg_std(mode_df: pd.DataFrame) -> go.Figure:
    sub = mode_df.sort_values("avg_lead", ascending=True)
    fig = go.Figure(
        go.Bar(
            x=sub["Ship Mode"],
            y=sub["avg_lead"],
            marker_color=[MODE_PALETTE.get(m, TOKENS["primary"]) for m in sub["Ship Mode"]],
            text=[f"{v:.1f} d" for v in sub["avg_lead"]],
            textposition="outside",
            cliponaxis=False,
            customdata=sub[["shipments", "std_lead", "delay_freq"]].to_numpy(),
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Avg Lead Time: %{y:.1f} days<br>"
                "Std Dev: %{customdata[1]:.1f} days<br>"
                "Shipments: %{customdata[0]:,}<br>"
                "Delay Frequency: %{customdata[2]:.1f}%"
                "<extra></extra>"
            ),
        )
    )
    max_y = float(sub["avg_lead"].max()) if not sub.empty else 1.0
    fig.update_layout(
        template=PLOTLY_TEMPLATE_NAME,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=340,
        margin=dict(l=64, r=16, t=20, b=40),
        xaxis=dict(title=dict(text="Ship Mode", standoff=10), showgrid=False),
        yaxis=dict(
            title=dict(text="Average Lead Time (Days)", standoff=14),
            range=[0, max_y * 1.2],
            showgrid=True,
            gridcolor=TOKENS["grid_track"],
            automargin=True,
            ticklabelstandoff=8,
        ),
        showlegend=False,
    )
    return fig


def chart_mode_distribution(fdf: pd.DataFrame, lead_col: str) -> go.Figure:
    ordered = [m for m in SHIP_MODE_ORDER if m in fdf["Ship Mode"].unique()]
    fig = go.Figure()
    for mode in ordered:
        vals = fdf.loc[fdf["Ship Mode"] == mode, lead_col]
        fig.add_trace(
            go.Box(
                y=vals,
                name=mode,
                marker_color=MODE_PALETTE.get(mode, TOKENS["primary"]),
                line=dict(color=TOKENS["ink"], width=1.2),
                fillcolor=MODE_PALETTE.get(mode, TOKENS["primary"]),
                boxmean=True,
            )
        )
    fig.update_layout(
        template=PLOTLY_TEMPLATE_NAME,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=340,
        margin=dict(l=64, r=16, t=12, b=40),
        xaxis=dict(title=dict(text="Ship Mode", standoff=10), showgrid=False),
        yaxis=dict(
            title=dict(text="Lead Time (Days)", standoff=14),
            showgrid=True,
            gridcolor=TOKENS["grid_track"],
            automargin=True,
            ticklabelstandoff=8,
        ),
        showlegend=False,
    )
    return fig


def chart_drilldown_timeline(route_df: pd.DataFrame, lead_col: str, threshold: float) -> go.Figure:
    ordered = [m for m in SHIP_MODE_ORDER if m in route_df["Ship Mode"].unique()]
    fig = px.scatter(
        route_df.sort_values("Order Date"),
        x="Order Date",
        y=lead_col,
        color="Ship Mode",
        symbol="Ship Mode",
        category_orders={"Ship Mode": ordered},
        color_discrete_map=TIMELINE_MODE_COLORS,
        symbol_map=TIMELINE_MODE_SYMBOLS,
        custom_data=["Order ID", "City", "Product Name", "Units", "Sales"],
    )
    fig.update_traces(
        marker=dict(size=9, line=dict(width=0.9, color="#FFFFFF"), opacity=0.9),
        hovertemplate=(
            "<b>Order %{customdata[0]}</b><br>"
            "Order Date: %{x|%Y-%m-%d}<br>"
            "Lead Time: %{y} days<br>"
            "City: %{customdata[1]}<br>"
            "Product: %{customdata[2]}<br>"
            "Units: %{customdata[3]:,} · Sales: $%{customdata[4]:,.2f}"
            "<extra></extra>"
        ),
    )
    fig.add_hline(
        y=threshold,
        line_dash="dash",
        line_color=TOKENS["slow"],
        line_width=1.5,
        annotation_text=f"Threshold ({threshold:g} d)",
        annotation_position="top left",
        annotation_font=dict(size=11, color=TOKENS["slow"]),
    )
    fig.update_layout(
        template=PLOTLY_TEMPLATE_NAME,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=340,
        margin=dict(l=64, r=16, t=12, b=40),
        xaxis=dict(title=dict(text="Order Date", standoff=10), showgrid=False),
        yaxis=dict(
            title=dict(text="Lead Time (Days)", standoff=14),
            showgrid=True,
            gridcolor=TOKENS["grid_track"],
            automargin=True,
            ticklabelstandoff=8,
        ),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title=None),
    )
    return fig
