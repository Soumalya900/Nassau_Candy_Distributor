from __future__ import annotations

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

TOKENS: dict[str, str] = {
    "bg_page": "#FAF6F0",
    "bg_card": "#FFFFFF",
    "border_card": "#E8DDCF",
    "primary": "#4A2C1A",
    "ink": "#2B1B12",
    "muted_ink": "#6B5A4E",
    "grid_track": "#E3D6C5",
    "input_border": "#D9CBB9",
    "fast": "#2F6F5E",
    "slow": "#B4532A",
    "delay_bg": "#FFF4EC",
    "delay_border": "#EBC9B3",
    "delay_label": "#8A3B18",
    "delay_number": "#A8421C",
    "table_head": "#FBF7F1",
    "table_row": "#F0E7DB",
    "score_track": "#F3EADF",
}

SEQUENTIAL_RAMP: list[str] = [
    "#F3EADF",
    "#DFC7B8",
    "#B98B6F",
    "#825137",
    "#4A2C1A",
]

MODE_PALETTE: dict[str, str] = {
    "Same Day": "#2F6F5E",
    "First Class": "#B98B6F",
    "Second Class": "#825137",
    "Standard Class": "#4A2C1A",
}

FONT_SERIF = "'Fraunces', Georgia, serif"
FONT_SANS = "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif"
PLOTLY_TEMPLATE_NAME = "nassau_cream_brown"


def register_plotly_template() -> str:
    colorscale = [
        [0.0, SEQUENTIAL_RAMP[0]],
        [0.25, SEQUENTIAL_RAMP[1]],
        [0.5, SEQUENTIAL_RAMP[2]],
        [0.75, SEQUENTIAL_RAMP[3]],
        [1.0, SEQUENTIAL_RAMP[4]],
    ]
    template = go.layout.Template(
        layout=go.Layout(
            font=dict(family=FONT_SANS, size=13, color=TOKENS["ink"]),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            colorway=[
                TOKENS["fast"],
                TOKENS["slow"],
                TOKENS["primary"],
                SEQUENTIAL_RAMP[2],
            ],
            colorscale=dict(sequential=colorscale),
            xaxis=dict(
                showgrid=False,
                showline=True,
                linecolor=TOKENS["muted_ink"],
                linewidth=1,
                zeroline=False,
                tickfont=dict(color=TOKENS["muted_ink"], size=12),
                title=dict(font=dict(color=TOKENS["muted_ink"], size=12)),
            ),
            yaxis=dict(
                showgrid=True,
                gridcolor=TOKENS["grid_track"],
                gridwidth=1,
                showline=False,
                zeroline=False,
                automargin=True,
                ticklabelstandoff=8,
                tickfont=dict(color=TOKENS["muted_ink"], size=12),
                title=dict(font=dict(color=TOKENS["muted_ink"], size=12), standoff=14),
            ),
            legend=dict(
                bgcolor="rgba(0,0,0,0)",
                borderwidth=0,
                font=dict(color=TOKENS["muted_ink"], size=12),
            ),
            hoverlabel=dict(
                bgcolor=TOKENS["bg_card"],
                bordercolor=TOKENS["border_card"],
                font=dict(family=FONT_SANS, size=12, color=TOKENS["ink"]),
            ),
            margin=dict(l=16, r=20, t=16, b=24),
        )
    )
    pio.templates[PLOTLY_TEMPLATE_NAME] = template
    pio.templates.default = PLOTLY_TEMPLATE_NAME
    return PLOTLY_TEMPLATE_NAME


def inject_css() -> None:
    t = TOKENS
    css = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Inter:wght@400;500;600&display=swap');

:root {{
    --nc-bg: {t['bg_page']};
    --nc-card: {t['bg_card']};
    --nc-border: {t['border_card']};
    --nc-primary: {t['primary']};
    --nc-ink: {t['ink']};
    --nc-muted: {t['muted_ink']};
    --nc-grid: {t['grid_track']};
    --nc-input: {t['input_border']};
    --nc-fast: {t['fast']};
    --nc-slow: {t['slow']};
    --nc-delay-bg: {t['delay_bg']};
    --nc-delay-border: {t['delay_border']};
    --nc-delay-label: {t['delay_label']};
    --nc-delay-number: {t['delay_number']};
    --nc-serif: {FONT_SERIF};
    --nc-sans: {FONT_SANS};
}}

#MainMenu {{visibility: hidden;}}
footer {{visibility: hidden;}}
[data-testid="stToolbar"] [data-testid="stAppDeployButton"],
.stDeployButton {{display: none !important;}}
[data-testid="stHeader"] {{
    background: transparent;
    border-bottom: none;
}}

html, body, [class*="css"], .stApp {{
    font-family: var(--nc-sans);
    color: var(--nc-ink);
    background-color: var(--nc-bg);
}}

.block-container {{
    max-width: 1840px;
    padding-top: 1.25rem !important;
    padding-bottom: 2rem !important;
    padding-left: 2.5rem !important;
    padding-right: 2.5rem !important;
}}

@media (max-width: 640px) {{
    .block-container {{
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }}
}}

/* Header */
.nc-topbar {{
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    justify-content: space-between;
    gap: 8px 16px;
    margin-bottom: 12px;
}}
.nc-wordmark {{
    font-family: var(--nc-serif);
    font-size: 34px;
    font-weight: 700;
    color: var(--nc-primary);
    line-height: 1.1;
}}
.nc-wordmark-sub {{
    font-family: var(--nc-sans);
    font-size: 16px;
    color: var(--nc-muted);
    margin-left: 12px;
}}
.nc-period {{
    font-size: 13px;
    color: var(--nc-muted);
}}

/* Filter bar card styling */
div[data-testid="stVerticalBlockBorderWrapper"]:has(.nc-filter-marker) {{
    background: var(--nc-card);
    border: 1px solid var(--nc-border);
    border-radius: 14px;
    padding: 12px 20px;
    margin-bottom: 4px;
}}

.nc-filter-label {{
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--nc-muted);
    margin-bottom: 4px;
}}

/* Style multiselect tags as brand brown pill chips */
[data-baseweb="tag"] {{
    background-color: var(--nc-primary) !important;
    color: #FFFFFF !important;
    border-radius: 22px !important;
    padding: 2px 10px !important;
}}
[data-baseweb="tag"] span {{
    color: #FFFFFF !important;
    font-size: 13px !important;
    font-weight: 500 !important;
}}
[data-baseweb="select"] > div {{
    border-color: var(--nc-input) !important;
    border-radius: 10px !important;
    min-height: 44px;
    background-color: var(--nc-card) !important;
}}
[data-testid="stDateInput"] > div > div {{
    border-color: var(--nc-input) !important;
    border-radius: 10px !important;
    min-height: 44px;
    background-color: var(--nc-card) !important;
}}
[data-testid="stPopover"] button {{
    min-height: 44px !important;
    border-radius: 10px !important;
    border: 1px solid var(--nc-input) !important;
    background-color: var(--nc-card) !important;
    color: var(--nc-ink) !important;
    font-size: 14px !important;
    font-weight: 400 !important;
    justify-content: space-between !important;
    padding: 0 14px !important;
}}
[data-testid="stPopover"] button:hover {{
    background-color: #FAF6F0 !important;
    border-color: var(--nc-primary) !important;
}}

/* Style st.pills as brand brown pill chips */
button[data-variant="pills"],
[data-testid="stPills"] button {{
    min-height: 40px !important;
    border-radius: 22px !important;
    border: 1px solid var(--nc-primary) !important;
    background-color: #FFFFFF !important;
    color: var(--nc-primary) !important;
    font-size: 14px !important;
    font-weight: 500 !important;
    padding: 0 14px !important;
    box-shadow: none !important;
}}
button[data-variant="pills"] *,
[data-testid="stPills"] button * {{
    color: var(--nc-primary) !important;
}}
button[data-variant="pills"]:hover,
[data-testid="stPills"] button:hover {{
    background-color: {t['score_track']} !important;
    border-color: var(--nc-primary) !important;
}}
button[data-variant="pills"][aria-pressed="true"],
button[data-variant="pills"][data-selected="true"],
[data-testid="stPills"] button[aria-pressed="true"],
[data-testid="stPills"] button[data-selected="true"] {{
    background-color: var(--nc-primary) !important;
    color: #FFFFFF !important;
    border-color: var(--nc-primary) !important;
}}
button[data-variant="pills"][aria-pressed="true"] *,
button[data-variant="pills"][data-selected="true"] *,
[data-testid="stPills"] button[aria-pressed="true"] *,
[data-testid="stPills"] button[data-selected="true"] * {{
    color: #FFFFFF !important;
}}
button[data-variant="pills"][aria-pressed="true"]:hover,
button[data-variant="pills"][data-selected="true"]:hover,
[data-testid="stPills"] button[aria-pressed="true"]:hover,
[data-testid="stPills"] button[data-selected="true"]:hover {{
    background-color: #382012 !important;
    border-color: #382012 !important;
}}

/* KPI cards */
.nc-kpi-card {{
    background: var(--nc-card);
    border: 1px solid var(--nc-border);
    border-radius: 14px;
    padding: 14px 24px;
}}
.nc-kpi-card--delay {{
    background: var(--nc-delay-bg);
    border-color: var(--nc-delay-border);
}}
.nc-kpi-label {{
    font-size: 12px;
    font-weight: 600;
    color: var(--nc-muted);
    text-transform: uppercase;
    letter-spacing: 0.06em;
}}
.nc-kpi-card--delay .nc-kpi-label {{
    color: var(--nc-delay-label);
}}
.nc-kpi-value {{
    font-family: var(--nc-serif);
    font-size: 38px;
    font-weight: 700;
    color: var(--nc-primary);
    line-height: 1.1;
    margin-top: 4px;
    font-variant-numeric: tabular-nums;
}}
.nc-kpi-card--delay .nc-kpi-value {{
    color: var(--nc-delay-number);
}}
.nc-kpi-unit {{
    font-family: var(--nc-sans);
    font-size: 17px;
    font-weight: 600;
    margin-left: 4px;
}}

/* Underline tabs */
.stTabs [data-baseweb="tab-list"] {{
    gap: 24px;
    border-bottom: 1px solid var(--nc-border);
    padding-bottom: 0;
    margin-top: 12px;
    margin-bottom: 16px;
    overflow-x: auto;
    scrollbar-width: none;
}}
.stTabs [data-baseweb="tab-list"]::-webkit-scrollbar {{
    display: none;
}}
.stTabs [data-baseweb="tab"] {{
    height: 44px;
    padding: 0 4px;
    background: transparent !important;
    border: none !important;
    color: var(--nc-muted) !important;
    font-family: var(--nc-sans);
    font-size: 15px;
    font-weight: 500;
    white-space: nowrap;
}}
.stTabs [aria-selected="true"] {{
    color: var(--nc-ink) !important;
    font-weight: 600 !important;
    border-bottom: 2px solid var(--nc-primary) !important;
}}
.stTabs [data-baseweb="tab-highlight"],
.stTabs [data-baseweb="tab-border"] {{
    display: none !important;
}}

/* Chart & Leaderboard white cards */
div[data-testid="stVerticalBlockBorderWrapper"]:has(.nc-card-marker) {{
    background: var(--nc-card);
    border: 1px solid var(--nc-border);
    border-radius: 14px;
    padding: 16px 24px;
}}
[data-testid="stPlotlyChart"],
[data-testid="stPlotlyChart"] > div,
.js-plotly-plot .plotly .main-svg {{
    background: transparent !important;
}}
.geolayer .scattergeo text {{
    paint-order: stroke fill;
    stroke: #FAF6F0;
    stroke-width: 6px;
    stroke-linejoin: round;
}}
.nc-card-h2 {{
    font-family: var(--nc-sans);
    font-size: 18px;
    font-weight: 600;
    color: var(--nc-ink);
    margin: 0;
}}
.nc-card-sub {{
    font-size: 13px;
    color: var(--nc-muted);
    margin: 2px 0 8px 0;
}}

.nc-empty-box {{
    background: var(--nc-card);
    border: 1px solid var(--nc-border);
    border-radius: 14px;
    padding: 18px 24px;
    color: var(--nc-ink);
    font-size: 14px;
    margin: 12px 0;
}}

.stDownloadButton button, .stButton button {{
    background-color: var(--nc-card) !important;
    color: var(--nc-primary) !important;
    border: 1px solid var(--nc-primary) !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 13px !important;
}}
</style>
"""
    st.markdown(css, unsafe_allow_html=True)
