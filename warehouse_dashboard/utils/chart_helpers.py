"""
utils/chart_helpers.py
Reusable Plotly chart builders with a consistent dark theme.
Import these in each tab to keep chart styling uniform.
"""

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

# ── Theme constants ───────────────────────────────────────────────
DARK_BG    = "#0f1117"
CARD_BG    = "#1e2130"
GRID_COLOR = "#2d3348"
TEXT_COLOR = "#e5e7eb"
MUTED_COLOR= "#6b7280"

COLOR_GREEN = "#22c55e"
COLOR_AMBER = "#f59e0b"
COLOR_RED   = "#ef4444"
COLOR_BLUE  = "#3b82f6"
COLOR_PURPLE= "#a855f7"

WH_PALETTE = {
    "WH-1": "#3b82f6",
    "WH-2": "#22c55e",
    "WH-3": "#f59e0b",
    "WH-4": "#a855f7",
    "WH-5": "#ec4899",
}

BASE_LAYOUT = dict(
    paper_bgcolor=DARK_BG,
    plot_bgcolor=CARD_BG,
    font=dict(color=TEXT_COLOR, family="monospace"),
    margin=dict(l=40, r=20, t=40, b=40),
    xaxis=dict(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR),
    yaxis=dict(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR),
    legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor=GRID_COLOR),
)


def apply_base_layout(fig: go.Figure, title: str = "") -> go.Figure:
    layout = dict(BASE_LAYOUT)
    if title:
        layout["title"] = dict(text=title, font=dict(size=13, color=MUTED_COLOR))
    fig.update_layout(**layout)
    return fig


def kpi_card_html(label: str, value: str, color_class: str = "blue", sub: str = "") -> str:
    """Return an HTML string for a KPI metric card."""
    return f"""
    <div class='kpi-card'>
        <div class='kpi-label'>{label}</div>
        <div class='kpi-value {color_class}'>{value}</div>
        {'<div class="kpi-sub">' + sub + '</div>' if sub else ''}
    </div>
    """


def color_for_ser(val):
    if val >= 100: return COLOR_GREEN
    if val >= 85:  return COLOR_AMBER
    return COLOR_RED


def color_for_ces(val):
    if val > 0.75: return COLOR_GREEN
    if val >= 0.5: return COLOR_AMBER
    return COLOR_RED


def color_for_ivv(val):
    if val < 15:  return COLOR_GREEN
    if val <= 40: return COLOR_AMBER
    return COLOR_RED


def color_for_cps(val):
    if val >= 85: return COLOR_GREEN
    if val >= 60: return COLOR_AMBER
    return COLOR_RED


def color_for_wms(val):
    if val > 60:  return COLOR_GREEN
    if val >= 40: return COLOR_AMBER
    return COLOR_RED


def color_class_from_val(val, thresholds_colors):
    """
    thresholds_colors: list of (threshold, color_class) sorted ascending.
    Returns the color class for the first threshold exceeded.
    e.g. [(85,'green'),(60,'amber')] means ≥85→green, ≥60→amber, else red
    """
    for threshold, cls in sorted(thresholds_colors, reverse=True):
        if val >= threshold:
            return cls
    return "red"


# ── Chart builders ────────────────────────────────────────────────

def line_chart(df: pd.DataFrame, x: str, y: str | list,
               title: str = "", yaxis_title: str = "",
               colors: list = None) -> go.Figure:
    """Simple multi-line chart."""
    fig = go.Figure()
    ys = [y] if isinstance(y, str) else y
    palette = colors or [COLOR_BLUE, COLOR_GREEN, COLOR_AMBER, COLOR_RED, COLOR_PURPLE]

    for i, col in enumerate(ys):
        fig.add_trace(go.Scatter(
            x=df[x], y=df[col],
            mode="lines+markers",
            name=col,
            line=dict(color=palette[i % len(palette)], width=2),
            marker=dict(size=4),
        ))

    apply_base_layout(fig, title)
    fig.update_layout(yaxis_title=yaxis_title)
    return fig


def bar_chart(df: pd.DataFrame, x: str, y: str,
              title: str = "", color: str = COLOR_BLUE,
              color_map: dict = None, orientation: str = "v") -> go.Figure:
    """Simple bar chart; optionally colour each bar differently via color_map={x_val: hex}."""
    colors_list = None
    if color_map:
        colors_list = [color_map.get(v, color) for v in df[x]]

    fig = go.Figure(go.Bar(
        x=df[x] if orientation == "v" else df[y],
        y=df[y] if orientation == "v" else df[x],
        marker_color=colors_list or color,
        orientation=orientation,
    ))
    apply_base_layout(fig, title)
    return fig


def multi_bar_chart(df: pd.DataFrame, x: str, y_cols: list,
                    title: str = "", colors: list = None) -> go.Figure:
    fig = go.Figure()
    palette = colors or list(WH_PALETTE.values())
    for i, col in enumerate(y_cols):
        fig.add_trace(go.Bar(
            name=col, x=df[x], y=df[col],
            marker_color=palette[i % len(palette)],
        ))
    apply_base_layout(fig, title)
    fig.update_layout(barmode="group")
    return fig


def scatter_with_threshold(df: pd.DataFrame, x: str, y: str, threshold_col: str,
                            title: str = "") -> go.Figure:
    """Bar chart of y with a threshold line from threshold_col."""
    fig = go.Figure()

    # Colour bars red where y > threshold
    bar_colors = [
        COLOR_RED if (not pd.isna(t) and v > t) else COLOR_BLUE
        for v, t in zip(df[y], df[threshold_col])
    ]

    fig.add_trace(go.Bar(x=df[x], y=df[y], marker_color=bar_colors, name=y))
    fig.add_trace(go.Scatter(
        x=df[x], y=df[threshold_col],
        mode="lines", name="OpVaR threshold",
        line=dict(color=COLOR_RED, width=2, dash="dash"),
    ))
    apply_base_layout(fig, title)
    return fig
