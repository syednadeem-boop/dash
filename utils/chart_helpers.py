"""
utils/chart_helpers.py
Reusable Plotly chart builders. All styling pulled from theme.py.
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from utils.theme import (
    DARK_BG, CARD_BG, GRID_COLOR, TEXT_COLOR, MUTED_COLOR, CARD_BORDER,
    COLOR_GREEN, COLOR_AMBER, COLOR_RED, COLOR_BLUE, COLOR_PURPLE,
    WH_PALETTE, FONT, KPI_CAPTIONS, STD_KPI_DEFINITIONS,
)


BASE_LAYOUT = dict(
    paper_bgcolor=DARK_BG,
    plot_bgcolor=CARD_BG,
    font=dict(color=TEXT_COLOR, family=FONT["body_family"], size=FONT["chart_font_size"]),
    margin=dict(l=48, r=24, t=48, b=40),
    xaxis=dict(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR, linecolor=CARD_BORDER),
    yaxis=dict(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR, linecolor=CARD_BORDER),
    legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor=GRID_COLOR, font=dict(size=11)),
)


def apply_base_layout(fig: go.Figure, title: str = "") -> go.Figure:
    layout = dict(BASE_LAYOUT)
    if title:
        layout["title"] = dict(
            text=title,
            font=dict(size=FONT["chart_title_size"], color=MUTED_COLOR, family=FONT["mono_family"]),
        )
    fig.update_layout(**layout)
    return fig


def kpi_card_html(label: str, value: str, color_class: str = "blue", sub: str = "") -> str:
    """Clean KPI card — no tooltip HTML, definitions shown via expander below the row."""
    sub_html = f'<div class="kpi-sub">{sub}</div>' if sub else ""
    return f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value {color_class}">{value}</div>
        {sub_html}
    </div>
    """


def kpi_definitions_expander(kpi_labels: list, key: str = "kpi_def"):
    """
    Renders a Streamlit expander showing definition + effect for each
    KPI label passed in. Call this once right after the KPI card row.
    Only shows KPIs that exist in STD_KPI_DEFINITIONS.
    key must be unique per tab — pass key="si_def", "wm_def", "cwm_def".
    """
    relevant = [(k, STD_KPI_DEFINITIONS[k]) for k in kpi_labels if k in STD_KPI_DEFINITIONS]
    if not relevant:
        return

    with st.expander("ℹ️  What do these KPIs mean?", expanded=False):
        for label, (definition, effect) in relevant:
            col1, col2 = st.columns([1, 2])
            with col1:
                st.markdown(f"**{label}**")
                st.caption(definition)
            with col2:
                st.markdown("⚠️ **If this goes bad**")
                st.caption(effect)
            st.divider()


def novel_kpi_caption(kpi_key: str) -> str:
    cap      = KPI_CAPTIONS.get(kpi_key, {})
    headline = cap.get("headline", "")
    action   = cap.get("action", "")
    return f"""
    <div class="kpi-caption-box">
        <div class="kpi-caption-headline">📊 {headline}</div>
        <div class="kpi-caption-action-label">What to do →</div>
        <div class="kpi-caption-action">{action}</div>
    </div>
    """


def color_for_ser(val):
    return COLOR_GREEN if val >= 100 else COLOR_AMBER if val >= 85 else COLOR_RED

def color_for_ces(val):
    return COLOR_GREEN if val > 0.75 else COLOR_AMBER if val >= 0.5 else COLOR_RED

def color_for_ivv(val):
    return COLOR_GREEN if val < 15 else COLOR_AMBER if val <= 40 else COLOR_RED

def color_for_cps(val):
    return COLOR_GREEN if val >= 85 else COLOR_AMBER if val >= 60 else COLOR_RED

def color_for_wms(val):
    return COLOR_GREEN if val > 60 else COLOR_AMBER if val >= 40 else COLOR_RED

def color_class_from_val(val, thresholds_colors):
    for threshold, cls in sorted(thresholds_colors, reverse=True):
        if val >= threshold:
            return cls
    return "red"


def line_chart(df, x, y, title="", yaxis_title="", colors=None):
    fig     = go.Figure()
    ys      = [y] if isinstance(y, str) else y
    palette = colors or [COLOR_BLUE, COLOR_GREEN, COLOR_AMBER, COLOR_RED, COLOR_PURPLE]
    for i, col in enumerate(ys):
        fig.add_trace(go.Scatter(
            x=df[x], y=df[col], mode="lines+markers", name=col,
            line=dict(color=palette[i % len(palette)], width=2), marker=dict(size=5),
        ))
    apply_base_layout(fig, title)
    fig.update_layout(yaxis_title=yaxis_title)
    return fig


def bar_chart(df, x, y, title="", color=COLOR_BLUE, color_map=None, orientation="v"):
    colors_list = [color_map.get(v, color) for v in df[x]] if color_map else None
    fig = go.Figure(go.Bar(
        x=df[x] if orientation == "v" else df[y],
        y=df[y] if orientation == "v" else df[x],
        marker_color=colors_list or color, orientation=orientation,
    ))
    apply_base_layout(fig, title)
    return fig


def scatter_with_threshold(df, x, y, threshold_col, title=""):
    fig        = go.Figure()
    bar_colors = [
        COLOR_RED if (not pd.isna(t) and v > t) else COLOR_BLUE
        for v, t in zip(df[y], df[threshold_col])
    ]
    fig.add_trace(go.Bar(x=df[x], y=df[y], marker_color=bar_colors, name=y))
    fig.add_trace(go.Scatter(
        x=df[x], y=df[threshold_col], mode="lines", name="OpVaR threshold",
        line=dict(color=COLOR_RED, width=2, dash="dash"),
    ))
    apply_base_layout(fig, title)
    return fig