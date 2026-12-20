from __future__ import annotations

import html
import pandas as pd
import streamlit as st

from utils.charts import (
    chart_drilldown_timeline,
    chart_mode_avg_std,
    chart_mode_distribution,
    chart_region_bars,
    chart_route_rank_bars,
    chart_state_bottlenecks,
    chart_us_choropleth,
)
from utils.data import SHIP_MODE_ORDER, get_factory_locations, load_data
from utils.metrics import (
    compute_region_summary,
    compute_route_table,
    compute_ship_mode_summary,
    compute_state_summary,
)
from utils.theme import inject_css, register_plotly_template

st.set_page_config(
    page_title="Nassau Candy – Shipping Route Efficiency",
    layout="wide",
    initial_sidebar_state="collapsed",
)

LEAD_COL = "Lead Time Adj"
MIN_ROUTE_SHIPMENTS = 10


def _kpi_card(label: str, value: str, unit: str = "", is_delay: bool = False) -> None:
    cls = "nc-kpi-card nc-kpi-card--delay" if is_delay else "nc-kpi-card"
    unit_html = f'<span class="nc-kpi-unit">{html.escape(unit)}</span>' if unit else ""
    st.markdown(
        f"""
        <div class="{cls}">
            <div class="nc-kpi-label">{html.escape(label)}</div>
            <div class="nc-kpi-value">{html.escape(value)}{unit_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _empty_state(message: str) -> None:
    st.markdown(f'<div class="nc-empty-box">{html.escape(message)}</div>', unsafe_allow_html=True)


def main() -> None:
    inject_css()
    register_plotly_template()

    try:
        raw_df = load_data()
    except FileNotFoundError:
        _empty_state("Dataset file not found at data/Nassau_Candy_Distributor.csv.")
        return

    df = raw_df[raw_df["Country/Region"] == "United States"].copy()
    min_date = df["Order Date"].min().date()
    max_date = df["Order Date"].max().date()

    st.markdown(
        """
        <div class="nc-topbar">
            <div>
                <span class="nc-wordmark">Nassau Candy</span>
                <span class="nc-wordmark-sub">Shipping Route Efficiency</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        st.markdown('<span class="nc-filter-marker"></span>', unsafe_allow_html=True)
        fc1, fc2, fc3, fc4, fc5 = st.columns([1.2, 1.85, 2.25, 1.45, 1.35], gap="medium")

        with fc1:
            st.markdown('<div class="nc-filter-label">Order date range</div>', unsafe_allow_html=True)
            date_selection = st.date_input(
                "Order date range",
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date,
                label_visibility="collapsed",
            )
            if isinstance(date_selection, (list, tuple)) and len(date_selection) == 2:
                start_date, end_date = date_selection
            elif isinstance(date_selection, (list, tuple)) and len(date_selection) == 1:
                start_date = end_date = date_selection[0]
            else:
                start_date = end_date = date_selection

        with fc2:
            st.markdown('<div class="nc-filter-label">Region</div>', unsafe_allow_html=True)
            region_options = sorted(df["Region"].unique())
            selected_regions = st.pills(
                "Region",
                options=region_options,
                default=region_options,
                selection_mode="multi",
                label_visibility="collapsed",
            )

        with fc3:
            st.markdown('<div class="nc-filter-label">Ship mode</div>', unsafe_allow_html=True)
            mode_options = [m for m in SHIP_MODE_ORDER if m in df["Ship Mode"].unique()]
            selected_modes = st.pills(
                "Ship mode",
                options=mode_options,
                default=mode_options,
                selection_mode="multi",
                label_visibility="collapsed",
            )

        with fc4:
            st.markdown('<div class="nc-filter-label">State</div>', unsafe_allow_html=True)
            state_options = (
                sorted(df[df["Region"].isin(selected_regions)]["State/Province"].unique())
                if selected_regions
                else []
            )
            state_key = f"states_{'_'.join(selected_regions)}"
            if state_key not in st.session_state:
                st.session_state[state_key] = list(state_options)
            current_states = [s for s in st.session_state[state_key] if s in state_options]
            if len(current_states) == 0:
                state_btn_label = "No states selected"
            elif len(current_states) <= 2:
                state_btn_label = ", ".join(current_states)
            else:
                state_btn_label = f"{current_states[0]}, {current_states[1]}, {current_states[2]}… ({len(current_states)})"

            with st.popover(state_btn_label, width="stretch"):
                p1, p2 = st.columns(2)
                p1.button(
                    "Select all",
                    key=f"all_{state_key}",
                    width="stretch",
                    on_click=lambda k=state_key, opts=list(state_options): st.session_state.__setitem__(k, opts),
                )
                p2.button(
                    "Clear",
                    key=f"clr_{state_key}",
                    width="stretch",
                    on_click=lambda k=state_key: st.session_state.__setitem__(k, []),
                )
                with st.container(height=260, border=False):
                    selected_states = st.pills(
                        "State",
                        options=state_options,
                        selection_mode="multi",
                        key=state_key,
                        label_visibility="collapsed",
                    )

    mask = (
        (df["Order Date"].dt.date >= start_date)
        & (df["Order Date"].dt.date <= end_date)
        & (df["Region"].isin(selected_regions))
        & (df["State/Province"].isin(selected_states))
        & (df["Ship Mode"].isin(selected_modes))
    )
    fdf = df[mask].copy()

    max_lt = int(fdf[LEAD_COL].max()) if not fdf.empty else int(df[LEAD_COL].max())
    slider_min = 1 if max_lt >= 2 else 0
    slider_max = max(1, max_lt)
    if "thr_slider" not in st.session_state:
        st.session_state["thr_slider"] = min(6, slider_max)
    else:
        st.session_state["thr_slider"] = max(
            slider_min, min(int(st.session_state["thr_slider"]), slider_max)
        )

    with fc5:
        threshold_val = st.session_state["thr_slider"]
        unit_word = "day" if threshold_val == 1 else "days"
        st.markdown(
            f'<div class="nc-filter-label">Lead-time threshold: {threshold_val} {unit_word}</div>',
            unsafe_allow_html=True,
        )
        threshold = float(
            st.slider(
                "Lead-time threshold",
                min_value=slider_min,
                max_value=slider_max,
                key="thr_slider",
                label_visibility="collapsed",
            )
        )

    if fdf.empty:
        _empty_state("No shipments match the selected filters.")
        return

    _, valid_routes = compute_route_table(fdf, LEAD_COL, threshold, MIN_ROUTE_SHIPMENTS)
    state_df = compute_state_summary(fdf, LEAD_COL, threshold)
    region_df = compute_region_summary(fdf, LEAD_COL, threshold)
    mode_df = compute_ship_mode_summary(fdf, LEAD_COL, threshold)

    k1, k2, k3, k4 = st.columns(4, gap="medium")
    with k1:
        _kpi_card("Total shipments", f"{len(fdf):,}")
    with k2:
        _kpi_card("Average lead time", f"{fdf[LEAD_COL].mean():.1f}", unit="days")
    with k3:
        _kpi_card("Median lead time", f"{fdf[LEAD_COL].median():.1f}", unit="days")
    with k4:
        delay_pct = (fdf[LEAD_COL] > threshold).mean() * 100.0
        _kpi_card(f"Delay rate (> {threshold:g} days)", f"{delay_pct:.1f}%", is_delay=True)

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "Route Efficiency Overview",
            "Geographic Shipping Map",
            "Ship Mode Comparison",
            "Route Drill-Down",
        ]
    )

    with tab1:
        if valid_routes.empty:
            _empty_state(f"No routes have at least {MIN_ROUTE_SHIPMENTS} shipments under current filters.")
        else:
            col_fast, col_slow = st.columns(2, gap="large")
            with col_fast:
                with st.container(border=True):
                    st.markdown('<span class="nc-card-marker"></span>', unsafe_allow_html=True)
                    st.markdown('<div class="nc-card-h2">Top 10 fastest routes</div>', unsafe_allow_html=True)
                    st.markdown('<div class="nc-card-sub">Average lead time per route</div>', unsafe_allow_html=True)
                    st.plotly_chart(
                        chart_route_rank_bars(valid_routes, kind="fastest"),
                        width="stretch",
                        theme=None,
                        config={"displayModeBar": False},
                    )
            with col_slow:
                with st.container(border=True):
                    st.markdown('<span class="nc-card-marker"></span>', unsafe_allow_html=True)
                    st.markdown('<div class="nc-card-h2" style="margin-bottom:8px;">Bottom 10 slowest routes</div>', unsafe_allow_html=True)
                    st.plotly_chart(
                        chart_route_rank_bars(valid_routes, kind="slowest"),
                        width="stretch",
                        theme=None,
                        config={"displayModeBar": False},
                    )

            with st.container(border=True):
                st.markdown('<span class="nc-card-marker"></span>', unsafe_allow_html=True)
                st.markdown('<div class="nc-card-h2" style="margin-bottom:10px;">Route performance leaderboard</div>', unsafe_allow_html=True)
                leaderboard = valid_routes[
                    ["Rank", "Route", "Region", "shipments", "avg_lead", "std_lead", "delay_freq", "Efficiency Score"]
                ].rename(
                    columns={
                        "shipments": "Shipments",
                        "avg_lead": "Avg lead (d)",
                        "std_lead": "Std (d)",
                        "delay_freq": "Delay %",
                        "Efficiency Score": "Efficiency score",
                    }
                )
                st.dataframe(
                    leaderboard,
                    width="stretch",
                    hide_index=True,
                    column_config={
                        "Rank": st.column_config.NumberColumn("Rank", format="%d"),
                        "Shipments": st.column_config.NumberColumn("Shipments", format="%d"),
                        "Avg lead (d)": st.column_config.NumberColumn("Avg lead (d)", format="%.1f"),
                        "Std (d)": st.column_config.NumberColumn("Std (d)", format="%.1f"),
                        "Delay %": st.column_config.NumberColumn("Delay %", format="%.1f%%"),
                        "Efficiency score": st.column_config.ProgressColumn(
                            "Efficiency score",
                            min_value=0.0,
                            max_value=100.0,
                            format="%.1f",
                        ),
                    },
                )
                st.download_button(
                    "Download Leaderboard CSV",
                    data=leaderboard.to_csv(index=False).encode("utf-8"),
                    file_name="nassau_route_leaderboard.csv",
                    mime="text/csv",
                )

    with tab2:
        col_map, col_reg = st.columns([1.85, 1.15], gap="large")
        with col_map:
            with st.container(border=True):
                st.markdown('<span class="nc-card-marker"></span>', unsafe_allow_html=True)
                st.markdown('<div class="nc-card-h2">US Shipping Efficiency Heatmap</div>', unsafe_allow_html=True)
                st.plotly_chart(
                    chart_us_choropleth(state_df, get_factory_locations()),
                    width="stretch",
                    theme=None,
                    config={"displayModeBar": False},
                )
        with col_reg:
            with st.container(border=True):
                st.markdown('<span class="nc-card-marker"></span>', unsafe_allow_html=True)
                st.markdown('<div class="nc-card-h2">Regional Bottlenecks</div>', unsafe_allow_html=True)
                st.plotly_chart(
                    chart_region_bars(region_df),
                    width="stretch",
                    theme=None,
                    config={"displayModeBar": False},
                )

        with st.container(border=True):
            st.markdown('<span class="nc-card-marker"></span>', unsafe_allow_html=True)
            st.markdown('<div class="nc-card-h2">State Volume vs. Average Lead Time</div>', unsafe_allow_html=True)
            st.plotly_chart(
                chart_state_bottlenecks(state_df),
                width="stretch",
                theme=None,
                config={"displayModeBar": False},
            )

    with tab3:
        col_m1, col_m2 = st.columns([1.15, 1.25], gap="large")
        with col_m1:
            with st.container(border=True):
                st.markdown('<span class="nc-card-marker"></span>', unsafe_allow_html=True)
                st.markdown('<div class="nc-card-h2">Average Lead Time by Shipping Method</div>', unsafe_allow_html=True)
                st.plotly_chart(
                    chart_mode_avg_std(mode_df),
                    width="stretch",
                    theme=None,
                    config={"displayModeBar": False},
                )
        with col_m2:
            with st.container(border=True):
                st.markdown('<span class="nc-card-marker"></span>', unsafe_allow_html=True)
                st.markdown('<div class="nc-card-h2">Lead Time Distribution by Shipping Method</div>', unsafe_allow_html=True)
                st.plotly_chart(
                    chart_mode_distribution(fdf, LEAD_COL),
                    width="stretch",
                    theme=None,
                    config={"displayModeBar": False},
                )

        with st.container(border=True):
            st.markdown('<span class="nc-card-marker"></span>', unsafe_allow_html=True)
            st.markdown('<div class="nc-card-h2" style="margin-bottom:10px;">Ship Mode Performance Summary</div>', unsafe_allow_html=True)
            mode_tbl = mode_df[["Ship Mode", "shipments", "avg_lead", "std_lead", "delay_freq"]].rename(
                columns={
                    "shipments": "Shipments",
                    "avg_lead": "Avg lead (d)",
                    "std_lead": "Std (d)",
                    "delay_freq": "Delay %",
                }
            )
            st.dataframe(
                mode_tbl,
                width="stretch",
                hide_index=True,
                column_config={
                    "Shipments": st.column_config.NumberColumn("Shipments", format="%d"),
                    "Avg lead (d)": st.column_config.NumberColumn("Avg lead (d)", format="%.1f"),
                    "Std (d)": st.column_config.NumberColumn("Std (d)", format="%.1f"),
                    "Delay %": st.column_config.NumberColumn("Delay %", format="%.1f%%"),
                },
            )

    with tab4:
        sel_state = st.selectbox("Select State", options=sorted(fdf["State/Province"].unique()))
        state_sub = fdf[fdf["State/Province"] == sel_state].copy()

        s1, s2, s3, s4 = st.columns(4, gap="medium")
        with s1:
            _kpi_card("State shipments", f"{len(state_sub):,}")
        with s2:
            _kpi_card("State avg lead", f"{state_sub[LEAD_COL].mean():.1f}", unit="days")
        with s3:
            s_std = state_sub[LEAD_COL].std()
            _kpi_card("State std dev", f"{0.0 if pd.isna(s_std) else s_std:.1f}", unit="days")
        with s4:
            s_delay = (state_sub[LEAD_COL] > threshold).mean() * 100.0
            _kpi_card("State delay rate", f"{s_delay:.1f}%", is_delay=True)

        with st.container(border=True):
            st.markdown('<span class="nc-card-marker"></span>', unsafe_allow_html=True)
            st.markdown(f'<div class="nc-card-h2" style="margin-bottom:10px;">Factory Performance into {html.escape(sel_state)}</div>', unsafe_allow_html=True)
            factory_state_tbl = (
                state_sub.groupby("Factory", as_index=False)
                .agg(
                    Shipments=("Order ID", "count"),
                    Avg_Lead=(LEAD_COL, "mean"),
                    Std=(LEAD_COL, "std"),
                    Delay_Pct=(LEAD_COL, lambda s: (s > threshold).mean() * 100.0),
                )
                .sort_values("Avg_Lead")
                .rename(columns={"Avg_Lead": "Avg lead (d)", "Std": "Std (d)", "Delay_Pct": "Delay %"})
            )
            factory_state_tbl["Std (d)"] = factory_state_tbl["Std (d)"].fillna(0.0)
            st.dataframe(
                factory_state_tbl,
                width="stretch",
                hide_index=True,
                column_config={
                    "Shipments": st.column_config.NumberColumn("Shipments", format="%d"),
                    "Avg lead (d)": st.column_config.NumberColumn("Avg lead (d)", format="%.1f"),
                    "Std (d)": st.column_config.NumberColumn("Std (d)", format="%.1f"),
                    "Delay %": st.column_config.NumberColumn("Delay %", format="%.1f%%"),
                },
            )

        with st.container(border=True):
            st.markdown('<span class="nc-card-marker"></span>', unsafe_allow_html=True)
            st.markdown(f'<div class="nc-card-h2">Order-Level Shipment Timeline: {html.escape(sel_state)}</div>', unsafe_allow_html=True)
            st.plotly_chart(
                chart_drilldown_timeline(state_sub, LEAD_COL, threshold),
                width="stretch",
                theme=None,
                config={"displayModeBar": False},
            )

        with st.container(border=True):
            st.markdown('<span class="nc-card-marker"></span>', unsafe_allow_html=True)
            st.markdown('<div class="nc-card-h2" style="margin-bottom:10px;">Order Shipments</div>', unsafe_allow_html=True)
            order_tbl = (
                state_sub[
                    ["Order ID", "Order Date", "Ship Date", "Factory", "Ship Mode", "City", "Product Name", LEAD_COL, "Units", "Sales"]
                ]
                .sort_values("Order Date", ascending=False)
                .rename(columns={"Product Name": "Product", LEAD_COL: "Lead Time (d)"})
            )
            order_tbl["Order Date"] = order_tbl["Order Date"].dt.strftime("%Y-%m-%d")
            order_tbl["Ship Date"] = order_tbl["Ship Date"].dt.strftime("%Y-%m-%d")
            st.dataframe(
                order_tbl,
                width="stretch",
                hide_index=True,
                column_config={
                    "Lead Time (d)": st.column_config.NumberColumn("Lead Time (d)", format="%d"),
                    "Units": st.column_config.NumberColumn("Units", format="%d"),
                    "Sales": st.column_config.NumberColumn("Sales", format="$%.2f"),
                },
            )


if __name__ == "__main__":
    main()
