"""
tabs/cwm.py — Cluster Warehouse Manager View (Tab 3)
Every standard KPI card has a drill-down popover panel.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

from utils.kpi_computations import compute_cps, compute_nsi, compute_wms
from utils.chart_helpers import (
    kpi_card_html, novel_kpi_caption, apply_base_layout, bar_chart,
    kpi_definitions_expander,
    COLOR_GREEN, COLOR_AMBER, COLOR_RED, COLOR_BLUE, COLOR_AMBER, WH_PALETTE,
)
from utils.theme import STD_KPI_DEFINITIONS, COLOR_GREEN, COLOR_AMBER, COLOR_RED, COLOR_BLUE, COLOR_PURPLE


# ── Helper: mini scorecard strip ─────────────────────────────────────────
def _mini_strip(cols_list, wh, value_str, color_hex, sub_str):
    cols_list.markdown(f"""
    <div style='background:#0d1520;border:1px solid #1a2540;border-top:3px solid {color_hex};
                border-radius:10px;padding:12px 10px;text-align:center;margin-bottom:6px;'>
        <div style='font-size:10px;color:#64748b;letter-spacing:1.5px;font-family:monospace;
                    text-transform:uppercase;'>{wh}</div>
        <div style='font-size:24px;font-weight:800;color:{color_hex};
                    font-family:"Bebas Neue",sans-serif;letter-spacing:1px;'>{value_str}</div>
        <div style='font-size:10px;color:#64748b;margin-top:2px;'>{sub_str}</div>
    </div>
    """, unsafe_allow_html=True)


# ── Popover 1: Attrition Rate ─────────────────────────────────────────────
def _attrition_panel(df: pd.DataFrame):
    df = df.copy()
    df["Attrition_Rate_Calc"] = df["Workforce_Attrition_Count"] / df["Total_Headcount"] * 100
    all_warehouses = sorted(df["Warehouse_ID"].unique())

    st.markdown("#### 🏭 Attrition Drill-Down by Warehouse")
    st.caption("Cluster attrition broken out per site — select a warehouse to zoom in.")

    strip_cols = st.columns(len(all_warehouses))
    for i, wh in enumerate(all_warehouses):
        wh_df        = df[df["Warehouse_ID"] == wh]
        total_left   = wh_df["Workforce_Attrition_Count"].sum()
        total_hc     = wh_df["Total_Headcount"].sum()
        overall_rate = total_left / total_hc * 100 if total_hc else 0
        peak_row     = wh_df.loc[wh_df["Attrition_Rate_Calc"].idxmax()]
        c_hex        = COLOR_RED if overall_rate > 5 else COLOR_AMBER if overall_rate > 2 else COLOR_GREEN
        _mini_strip(strip_cols[i], wh, f"{overall_rate:.1f}%", c_hex,
                    f"{total_left} left · Peak Wk {int(peak_row['Week_Number'])}")

    st.markdown("---")
    sel_wh  = st.selectbox("Select warehouse", all_warehouses, key="attr_panel_wh")
    wh_data = df[df["Warehouse_ID"] == sel_wh].sort_values("Week_Number").copy()

    total_left   = wh_data["Workforce_Attrition_Count"].sum()
    overall_rate = total_left / wh_data["Total_Headcount"].sum() * 100
    peak_idx     = wh_data["Attrition_Rate_Calc"].idxmax()
    peak_wk      = int(wh_data.loc[peak_idx, "Week_Number"])
    peak_rate    = wh_data.loc[peak_idx, "Attrition_Rate_Calc"]
    zero_weeks   = (wh_data["Workforce_Attrition_Count"] == 0).sum()
    c_hex        = COLOR_RED if overall_rate > 5 else COLOR_AMBER if overall_rate > 2 else COLOR_GREEN

    mc = st.columns(4)
    for col, (lbl, val, hx) in zip(mc, [
        ("Overall Rate",  f"{overall_rate:.1f}%",             c_hex),
        ("Total Left",    f"{total_left} people",             COLOR_RED if total_left > 5 else COLOR_AMBER),
        ("Worst Week",    f"Wk {peak_wk} · {peak_rate:.1f}%", COLOR_RED),
        ("Clean Weeks",   f"{zero_weeks}/{len(wh_data)}",     COLOR_GREEN if zero_weeks > len(wh_data)*0.6 else COLOR_AMBER),
    ]):
        col.markdown(f"""
        <div style='background:#080c14;border:1px solid #1a2540;border-radius:8px;
                    padding:10px;text-align:center;'>
            <div style='font-size:9px;color:#64748b;letter-spacing:1.5px;font-family:monospace;
                        text-transform:uppercase;margin-bottom:4px;'>{lbl}</div>
            <div style='font-size:18px;font-weight:800;color:{hx};font-family:"Bebas Neue",sans-serif;'>{val}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    wh_color = WH_PALETTE.get(sel_wh, COLOR_BLUE)
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=wh_data["Week_Number"], y=wh_data["Workforce_Attrition_Count"],
        name="Staff left", yaxis="y2",
        marker_color=[COLOR_RED if v > 2 else COLOR_AMBER if v > 0 else "#1a2540"
                      for v in wh_data["Workforce_Attrition_Count"]], opacity=0.7,
    ))
    fig.add_trace(go.Scatter(
        x=wh_data["Week_Number"], y=wh_data["Attrition_Rate_Calc"],
        mode="lines+markers", name="Attrition Rate %", yaxis="y",
        line=dict(color=wh_color, width=2.5), marker=dict(size=7),
    ))
    fig.add_hline(y=5, line_dash="dash", line_color=COLOR_RED,
                  annotation_text="Danger >5%", yref="y")
    apply_base_layout(fig, f"{sel_wh} — Attrition Rate % & Headcount Lost")
    fig.update_layout(height=300,
        yaxis=dict(title="Rate (%)", gridcolor="#1a2540", zerolinecolor="#1a2540"),
        yaxis2=dict(title="Count", overlaying="y", side="right", showgrid=False, zeroline=False),
        barmode="overlay",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=40, r=40, t=48, b=32))
    st.plotly_chart(fig, use_container_width=True)

    with st.expander(f"📋 Week-by-week — {sel_wh}", expanded=False):
        tbl = wh_data[["Week_Number","Total_Headcount","Workforce_Attrition_Count","Attrition_Rate_Calc"]].copy()
        tbl.columns = ["Week","Headcount","Staff Left","Rate %"]
        tbl["Rate %"] = tbl["Rate %"].round(2).astype(str) + "%"
        tbl["Week"] = tbl["Week"].astype(int)
        st.dataframe(tbl.reset_index(drop=True), use_container_width=True, hide_index=True)


# ── Popover 2: Cluster OTIF % ─────────────────────────────────────────────
def _otif_panel(df: pd.DataFrame):
    all_warehouses = sorted(df["Warehouse_ID"].unique())

    st.markdown("#### 📦 OTIF Drill-Down by Warehouse")
    st.caption("On-Time In-Full delivery rate per site vs the 95% target.")

    strip_cols = st.columns(len(all_warehouses))
    for i, wh in enumerate(all_warehouses):
        wh_df       = df[df["Warehouse_ID"] == wh]
        avg_otif    = (wh_df["OTIF_Actual"] * wh_df["Total_Orders_Week"]).sum() / wh_df["Total_Orders_Week"].sum()
        weeks_below = (wh_df["OTIF_Actual"] < 95).sum()
        c_hex       = COLOR_GREEN if avg_otif >= 95 else COLOR_AMBER if avg_otif >= 85 else COLOR_RED
        _mini_strip(strip_cols[i], wh, f"{avg_otif:.1f}%", c_hex, f"{weeks_below} wks below 95%")

    st.markdown("---")
    sel_wh  = st.selectbox("Select warehouse", all_warehouses, key="otif_panel_wh")
    wh_data = df[df["Warehouse_ID"] == sel_wh].sort_values("Week_Number").copy()

    avg_otif    = (wh_data["OTIF_Actual"] * wh_data["Total_Orders_Week"]).sum() / wh_data["Total_Orders_Week"].sum()
    best_wk     = wh_data.loc[wh_data["OTIF_Actual"].idxmax()]
    worst_wk    = wh_data.loc[wh_data["OTIF_Actual"].idxmin()]
    weeks_above = (wh_data["OTIF_Actual"] >= 95).sum()
    c_hex       = COLOR_GREEN if avg_otif >= 95 else COLOR_AMBER if avg_otif >= 85 else COLOR_RED

    mc = st.columns(4)
    for col, (lbl, val, hx) in zip(mc, [
        ("Avg OTIF",      f"{avg_otif:.1f}%",                                  c_hex),
        ("Best Week",     f"Wk {int(best_wk['Week_Number'])} · {best_wk['OTIF_Actual']:.1f}%",  COLOR_GREEN),
        ("Worst Week",    f"Wk {int(worst_wk['Week_Number'])} · {worst_wk['OTIF_Actual']:.1f}%", COLOR_RED),
        ("Weeks ≥ 95%",   f"{weeks_above}/{len(wh_data)}",                     COLOR_GREEN if weeks_above > len(wh_data)*0.7 else COLOR_AMBER),
    ]):
        col.markdown(f"""
        <div style='background:#080c14;border:1px solid #1a2540;border-radius:8px;
                    padding:10px;text-align:center;'>
            <div style='font-size:9px;color:#64748b;letter-spacing:1.5px;font-family:monospace;
                        text-transform:uppercase;margin-bottom:4px;'>{lbl}</div>
            <div style='font-size:18px;font-weight:800;color:{hx};font-family:"Bebas Neue",sans-serif;'>{val}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    wh_color = WH_PALETTE.get(sel_wh, COLOR_BLUE)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=wh_data["Week_Number"], y=wh_data["OTIF_Actual"],
        mode="lines+markers", name="OTIF %",
        line=dict(color=wh_color, width=2.5), marker=dict(size=7),
        fill="tozeroy", fillcolor=f"rgba({int(wh_color[1:3],16)},{int(wh_color[3:5],16)},{int(wh_color[5:7],16)},0.06)",
    ))
    fig.add_hline(y=95, line_dash="dash", line_color=COLOR_GREEN, annotation_text="Target 95%")
    fig.add_hline(y=85, line_dash="dot",  line_color=COLOR_RED,   annotation_text="Alert 85%")
    apply_base_layout(fig, f"{sel_wh} — OTIF % Weekly")
    fig.update_layout(height=300, yaxis_title="OTIF (%)", margin=dict(l=40, r=40, t=48, b=32))
    st.plotly_chart(fig, use_container_width=True)


# ── Popover 3: SLA Compliance ─────────────────────────────────────────────
def _sla_panel(df: pd.DataFrame):
    all_warehouses = sorted(df["Warehouse_ID"].unique())

    st.markdown("#### 📋 SLA Compliance Drill-Down")
    st.caption("SLA breaches and compliance rate per warehouse.")

    strip_cols = st.columns(len(all_warehouses))
    for i, wh in enumerate(all_warehouses):
        wh_df      = df[df["Warehouse_ID"] == wh]
        total_ord  = wh_df["Total_Orders_Week"].sum()
        total_br   = wh_df["SLA_Breaches"].sum()
        compliance = (1 - total_br / total_ord) * 100 if total_ord else 0
        c_hex      = COLOR_GREEN if compliance >= 98 else COLOR_AMBER if compliance >= 95 else COLOR_RED
        _mini_strip(strip_cols[i], wh, f"{compliance:.1f}%", c_hex, f"{total_br} breaches")

    st.markdown("---")
    sel_wh  = st.selectbox("Select warehouse", all_warehouses, key="sla_panel_wh")
    wh_data = df[df["Warehouse_ID"] == sel_wh].sort_values("Week_Number").copy()
    wh_data["Compliance_Calc"] = (1 - wh_data["SLA_Breaches"] / wh_data["Total_Orders_Week"]) * 100

    total_breaches = wh_data["SLA_Breaches"].sum()
    avg_compliance = wh_data["Compliance_Calc"].mean()
    worst_wk       = wh_data.loc[wh_data["SLA_Breaches"].idxmax()]
    clean_weeks    = (wh_data["SLA_Breaches"] == 0).sum()
    c_hex          = COLOR_GREEN if avg_compliance >= 98 else COLOR_AMBER if avg_compliance >= 95 else COLOR_RED

    mc = st.columns(4)
    for col, (lbl, val, hx) in zip(mc, [
        ("Avg Compliance",  f"{avg_compliance:.1f}%",                                      c_hex),
        ("Total Breaches",  f"{total_breaches}",                                           COLOR_RED if total_breaches > 20 else COLOR_AMBER),
        ("Worst Week",      f"Wk {int(worst_wk['Week_Number'])} · {int(worst_wk['SLA_Breaches'])} breaches", COLOR_RED),
        ("Zero-Breach Wks", f"{clean_weeks}/{len(wh_data)}",                               COLOR_GREEN if clean_weeks > len(wh_data)*0.5 else COLOR_AMBER),
    ]):
        col.markdown(f"""
        <div style='background:#080c14;border:1px solid #1a2540;border-radius:8px;
                    padding:10px;text-align:center;'>
            <div style='font-size:9px;color:#64748b;letter-spacing:1.5px;font-family:monospace;
                        text-transform:uppercase;margin-bottom:4px;'>{lbl}</div>
            <div style='font-size:18px;font-weight:800;color:{hx};font-family:"Bebas Neue",sans-serif;'>{val}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    wh_color = WH_PALETTE.get(sel_wh, COLOR_BLUE)
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=wh_data["Week_Number"], y=wh_data["SLA_Breaches"],
        name="Breaches",
        marker_color=[COLOR_RED if v > 5 else COLOR_AMBER if v > 0 else "#1a2540"
                      for v in wh_data["SLA_Breaches"]],
        yaxis="y2", opacity=0.75,
    ))
    fig.add_trace(go.Scatter(
        x=wh_data["Week_Number"], y=wh_data["Compliance_Calc"],
        mode="lines+markers", name="Compliance %", yaxis="y",
        line=dict(color=wh_color, width=2.5), marker=dict(size=7),
    ))
    fig.add_hline(y=98, line_dash="dash", line_color=COLOR_GREEN, annotation_text="Target 98%", yref="y")
    apply_base_layout(fig, f"{sel_wh} — SLA Compliance % & Weekly Breaches")
    fig.update_layout(height=300, barmode="overlay",
        yaxis=dict(title="Compliance (%)", gridcolor="#1a2540", zerolinecolor="#1a2540"),
        yaxis2=dict(title="Breaches", overlaying="y", side="right", showgrid=False, zeroline=False),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=40, r=40, t=48, b=32))
    st.plotly_chart(fig, use_container_width=True)


# ── Popover 4: Sustainability Index ──────────────────────────────────────
def _sustainability_panel(df: pd.DataFrame):
    all_warehouses = sorted(df["Warehouse_ID"].unique())

    st.markdown("#### 🌱 Sustainability Drill-Down")
    st.caption("Energy consumed per unit shipped — lower is better.")

    df = df.copy()
    df["Sust_Calc"] = df["Energy_Consumed_kWh"] / df["Units_Shipped_Week"]

    strip_cols = st.columns(len(all_warehouses))
    for i, wh in enumerate(all_warehouses):
        wh_df    = df[df["Warehouse_ID"] == wh]
        avg_sust = wh_df["Sust_Calc"].mean()
        trend    = wh_df.sort_values("Week_Number")["Sust_Calc"].iloc[-1] - wh_df.sort_values("Week_Number")["Sust_Calc"].iloc[0]
        c_hex    = COLOR_GREEN if avg_sust < 1.5 else COLOR_AMBER if avg_sust < 2.5 else COLOR_RED
        arrow    = "↓ improving" if trend < 0 else "↑ worsening"
        _mini_strip(strip_cols[i], wh, f"{avg_sust:.2f}", c_hex, f"kWh/u · {arrow}")

    st.markdown("---")
    sel_wh  = st.selectbox("Select warehouse", all_warehouses, key="sust_panel_wh")
    wh_data = df[df["Warehouse_ID"] == sel_wh].sort_values("Week_Number").copy()

    avg_sust  = wh_data["Sust_Calc"].mean()
    best_wk   = wh_data.loc[wh_data["Sust_Calc"].idxmin()]
    worst_wk  = wh_data.loc[wh_data["Sust_Calc"].idxmax()]
    total_kwh = wh_data["Energy_Consumed_kWh"].sum()
    c_hex     = COLOR_GREEN if avg_sust < 1.5 else COLOR_AMBER if avg_sust < 2.5 else COLOR_RED

    mc = st.columns(4)
    for col, (lbl, val, hx) in zip(mc, [
        ("Avg kWh/Unit",   f"{avg_sust:.2f}",                                               c_hex),
        ("Best Week",      f"Wk {int(best_wk['Week_Number'])} · {best_wk['Sust_Calc']:.2f}", COLOR_GREEN),
        ("Worst Week",     f"Wk {int(worst_wk['Week_Number'])} · {worst_wk['Sust_Calc']:.2f}", COLOR_RED),
        ("Total kWh Used", f"{total_kwh:,.0f}",                                             COLOR_BLUE),
    ]):
        col.markdown(f"""
        <div style='background:#080c14;border:1px solid #1a2540;border-radius:8px;
                    padding:10px;text-align:center;'>
            <div style='font-size:9px;color:#64748b;letter-spacing:1.5px;font-family:monospace;
                        text-transform:uppercase;margin-bottom:4px;'>{lbl}</div>
            <div style='font-size:18px;font-weight:800;color:{hx};font-family:"Bebas Neue",sans-serif;'>{val}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    wh_color = WH_PALETTE.get(sel_wh, COLOR_BLUE)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=wh_data["Week_Number"], y=wh_data["Sust_Calc"],
        mode="lines+markers", name="kWh / Unit",
        line=dict(color=wh_color, width=2.5), marker=dict(size=7),
        fill="tozeroy", fillcolor=f"rgba({int(wh_color[1:3],16)},{int(wh_color[3:5],16)},{int(wh_color[5:7],16)},0.06)",
    ))
    apply_base_layout(fig, f"{sel_wh} — Sustainability Index Weekly")
    fig.update_layout(height=300, yaxis_title="kWh / Unit", margin=dict(l=40, r=40, t=48, b=32))
    st.plotly_chart(fig, use_container_width=True)


# ── Popover 5: Cost Per Unit — unique viz ────────────────────────────────
def _cost_panel(df: pd.DataFrame):
    all_warehouses = sorted(df["Warehouse_ID"].unique())

    st.markdown("#### 💰 Cost Per Unit — Cluster Breakdown")
    st.caption("Operating cost per unit shipped. The lower the bar the more efficient the warehouse.")

    df = df.copy()
    df["CPU_Calc"] = df["Total_Operating_Cost_Week"] / df["Units_Shipped_Week"]

    # ── Unique viz: horizontal ranked bar — warehouse vs cluster average ──
    avg_by_wh    = df.groupby("Warehouse_ID")["CPU_Calc"].mean().reset_index()
    cluster_avg  = avg_by_wh["CPU_Calc"].mean()
    avg_by_wh    = avg_by_wh.sort_values("CPU_Calc", ascending=True)  # best at top
    avg_by_wh["Delta"] = avg_by_wh["CPU_Calc"] - cluster_avg          # + = worse than avg

    bar_colors = [COLOR_GREEN if d <= 0 else COLOR_RED for d in avg_by_wh["Delta"]]

    fig_bar = go.Figure()
    fig_bar.add_trace(go.Bar(
        y=avg_by_wh["Warehouse_ID"],
        x=avg_by_wh["CPU_Calc"],
        orientation="h",
        marker_color=bar_colors,
        text=[f"₹{v:.1f}" for v in avg_by_wh["CPU_Calc"]],
        textposition="outside",
        name="Avg Cost/Unit",
    ))
    fig_bar.add_vline(
        x=cluster_avg, line_dash="dash", line_color=COLOR_BLUE,
        annotation_text=f"Cluster avg ₹{cluster_avg:.1f}",
        annotation_position="top right",
    )
    apply_base_layout(fig_bar, "Avg Cost Per Unit — Green = below cluster average")
    fig_bar.update_layout(
        height=260,
        xaxis_title="₹ per Unit",
        yaxis=dict(autorange="reversed"),
        margin=dict(l=20, r=60, t=48, b=32),
        showlegend=False,
    )
    st.plotly_chart(fig_bar, use_container_width=True)

    st.markdown("---")

    # ── Week-over-week trend for selected warehouse ───────────────
    sel_wh  = st.selectbox("Drill into weekly trend", all_warehouses, key="cpu_panel_wh")
    wh_data = df[df["Warehouse_ID"] == sel_wh].sort_values("Week_Number").copy()

    avg_cpu   = wh_data["CPU_Calc"].mean()
    best_wk   = wh_data.loc[wh_data["CPU_Calc"].idxmin()]
    worst_wk  = wh_data.loc[wh_data["CPU_Calc"].idxmax()]
    last_wk   = wh_data.iloc[-1]["CPU_Calc"]
    prev_wk   = wh_data.iloc[-2]["CPU_Calc"] if len(wh_data) > 1 else last_wk
    wow_delta = last_wk - prev_wk
    c_wow     = COLOR_GREEN if wow_delta <= 0 else COLOR_RED

    mc = st.columns(4)
    for col, (lbl, val, hx) in zip(mc, [
        ("Avg Cost/Unit",  f"₹{avg_cpu:.1f}",                                                   COLOR_BLUE),
        ("Cheapest Week",  f"Wk {int(best_wk['Week_Number'])} · ₹{best_wk['CPU_Calc']:.1f}",   COLOR_GREEN),
        ("Costliest Week", f"Wk {int(worst_wk['Week_Number'])} · ₹{worst_wk['CPU_Calc']:.1f}", COLOR_RED),
        ("WoW Change",     f"{'↓' if wow_delta<=0 else '↑'} ₹{abs(wow_delta):.1f}",            c_wow),
    ]):
        col.markdown(f"""
        <div style='background:#080c14;border:1px solid #1a2540;border-radius:8px;
                    padding:10px;text-align:center;'>
            <div style='font-size:9px;color:#64748b;letter-spacing:1.5px;font-family:monospace;
                        text-transform:uppercase;margin-bottom:4px;'>{lbl}</div>
            <div style='font-size:18px;font-weight:800;color:{hx};font-family:"Bebas Neue",sans-serif;'>{val}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    wh_color = WH_PALETTE.get(sel_wh, COLOR_BLUE)
    fig_trend = go.Figure()
    fig_trend.add_trace(go.Scatter(
        x=wh_data["Week_Number"], y=wh_data["CPU_Calc"],
        mode="lines+markers", name="Cost/Unit",
        line=dict(color=wh_color, width=2.5), marker=dict(size=7),
    ))
    fig_trend.add_hline(y=cluster_avg, line_dash="dash", line_color=COLOR_BLUE,
                        annotation_text=f"Cluster avg ₹{cluster_avg:.1f}")
    apply_base_layout(fig_trend, f"{sel_wh} — Cost Per Unit Weekly Trend")
    fig_trend.update_layout(height=280, yaxis_title="₹ / Unit", margin=dict(l=40, r=40, t=48, b=32))
    st.plotly_chart(fig_trend, use_container_width=True)


# ── Panel dispatch map ────────────────────────────────────────────────────
DRILL_PANELS = {
    "Cluster OTIF %":      ("📦 Drill down by warehouse", _otif_panel),
    "Attrition Rate":      ("🏭 Drill down by warehouse", _attrition_panel),
    "SLA Compliance":      ("📋 Drill down by warehouse", _sla_panel),
    "Sustainability Index": ("🌱 Drill down by warehouse", _sustainability_panel),
    "Cost Per Unit":       ("💰 Drill down by warehouse", _cost_panel),
}


# ── Main render ───────────────────────────────────────────────────────────
def render(t4: pd.DataFrame):

    st.markdown("""
    <div style='padding:14px 0 8px 0;'>
        <div class='tab-header-title'>⬡ CLUSTER WAREHOUSE MANAGER VIEW</div>
        <div class='tab-header-sub'>
            All warehouses · Cross-cluster intelligence — OTIF portfolio, network stress,
            momentum signals, and sustainability. Side-by-side benchmarking.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Sidebar ───────────────────────────────────────────────────
    st.sidebar.markdown("---")
    st.sidebar.markdown("### ⬡ CLUSTER MANAGER")

    all_weeks  = sorted(t4["Week_Number"].unique())
    week_range = st.sidebar.select_slider(
        "Week Range", options=all_weeks,
        value=(all_weeks[0], all_weeks[-1]), key="cwm_week",
    )

    df = t4[(t4["Week_Number"] >= week_range[0]) & (t4["Week_Number"] <= week_range[1])].copy()

    if df.empty:
        st.warning("No data matches the selected filters.")
        return

    # ── Standard KPIs ────────────────────────────────────────────
    weighted_otif  = (df["OTIF_Actual"] * df["Total_Orders_Week"]).sum() / df["Total_Orders_Week"].sum()
    attrition_rate = df["Workforce_Attrition_Count"].sum() / df["Total_Headcount"].sum() * 100
    total_orders   = df["Total_Orders_Week"].sum()
    total_breaches = df["SLA_Breaches"].sum()
    sla_compliance = (1 - total_breaches / total_orders) * 100 if total_orders else 0
    sustainability = df["Energy_Consumed_kWh"].sum() / df["Units_Shipped_Week"].sum()
    cost_per_unit  = df["Total_Operating_Cost_Week"].sum() / df["Units_Shipped_Week"].sum()

    all_kpis = {
        "Cluster OTIF %":       (f"{weighted_otif:.1f}%",       "green" if weighted_otif >= 95 else "amber" if weighted_otif >= 85 else "red"),
        "Attrition Rate":       (f"{attrition_rate:.1f}%",      "red" if attrition_rate > 5 else "amber" if attrition_rate > 2 else "green"),
        "SLA Compliance":       (f"{sla_compliance:.1f}%",      "green" if sla_compliance >= 98 else "amber" if sla_compliance >= 95 else "red"),
        "Sustainability Index":  (f"{sustainability:.2f} kWh/u", "blue"),
        "Cost Per Unit":        (f"₹{cost_per_unit:.2f}",       "blue"),
    }

    st.markdown("<div class='section-header'>Standard KPIs — Cluster Aggregate</div>", unsafe_allow_html=True)

    with st.expander("⚙  Filter which KPIs to display", expanded=False):
        kpi_names = list(all_kpis.keys())
        sel_kpis  = st.multiselect("Select KPIs to show", kpi_names, default=kpi_names, key="cwm_kpi_filter")

    shown_kpis = [(k, *all_kpis[k]) for k in (sel_kpis if sel_kpis else list(all_kpis.keys()))]
    n          = len(shown_kpis)
    kpi_cols   = st.columns(min(n, 5))

    for i, (label, val, cls) in enumerate(shown_kpis):
        with kpi_cols[i % min(n, 5)]:
            # ℹ️ definition popover
            defn = STD_KPI_DEFINITIONS.get(label)
            if defn:
                with st.popover("ℹ️", use_container_width=False):
                    st.markdown(f"**{label}**")
                    st.caption(f"📐 {defn[0]}")
                    st.markdown("⚠️ **If this goes bad**")
                    st.caption(defn[1])

            # KPI card
            st.markdown(kpi_card_html(label, val, cls), unsafe_allow_html=True)

            # 🔍 drill-down popover (all 5 KPIs)
            if label in DRILL_PANELS:
                btn_label, panel_fn = DRILL_PANELS[label]
                with st.popover(btn_label, use_container_width=True):
                    panel_fn(df)

    # ── Cluster OTIF trend ───────────────────────────────────────
    st.markdown("<div class='section-header'>Cluster-Wide OTIF % — Weekly Trend per Warehouse</div>", unsafe_allow_html=True)

    fig_otif = go.Figure()
    for wh in sorted(df["Warehouse_ID"].unique()):
        sub = df[df["Warehouse_ID"] == wh].sort_values("Week_Number")
        fig_otif.add_trace(go.Scatter(
            x=sub["Week_Number"], y=sub["OTIF_Actual"],
            mode="lines+markers", name=wh,
            line=dict(color=WH_PALETTE.get(wh, COLOR_BLUE), width=2),
            marker=dict(size=5),
        ))
    fig_otif.add_hline(y=95, line_dash="dash", line_color=COLOR_GREEN, annotation_text="Target 95%")
    apply_base_layout(fig_otif, "OTIF Actual by Warehouse (Weekly)")
    fig_otif.update_layout(yaxis_title="OTIF (%)")
    st.plotly_chart(fig_otif, use_container_width=True)

    # ── Novel KPI 1: CPS ─────────────────────────────────────────
    st.markdown("<div class='section-header'>Novel KPI 1 — CPS · Cluster Pulse Score</div>", unsafe_allow_html=True)
    st.markdown(novel_kpi_caption("CPS"), unsafe_allow_html=True)

    cps_df     = compute_cps(df)
    latest_cps = cps_df.sort_values("Week_Number").groupby("Warehouse_ID").last().reset_index()

    cols_cps = st.columns(len(latest_cps))
    for i, row in latest_cps.iterrows():
        cps_val = row["CPS"]
        c = "green" if cps_val >= 85 else "amber" if cps_val >= 60 else "red"
        cols_cps[i % len(cols_cps)].markdown(
            kpi_card_html(row["Warehouse_ID"], f"{cps_val:.1f}", c, sub=f"Week {int(row['Week_Number'])}"),
            unsafe_allow_html=True,
        )

    fig_cps = go.Figure()
    for wh in sorted(cps_df["Warehouse_ID"].unique()):
        sub = cps_df[cps_df["Warehouse_ID"] == wh].sort_values("Week_Number")
        fig_cps.add_trace(go.Scatter(
            x=sub["Week_Number"], y=sub["CPS"],
            mode="lines+markers", name=wh,
            line=dict(color=WH_PALETTE.get(wh, COLOR_BLUE), width=2),
            marker=dict(size=5),
        ))
    fig_cps.add_hline(y=85, line_dash="dash", line_color=COLOR_GREEN, annotation_text="Good ≥85")
    fig_cps.add_hline(y=60, line_dash="dot",  line_color=COLOR_RED,   annotation_text="Alert <60")
    apply_base_layout(fig_cps, "Cluster Pulse Score — Weekly Trend per Warehouse")
    fig_cps.update_layout(yaxis_title="CPS (0–100)", yaxis_range=[0, 105])
    st.plotly_chart(fig_cps, use_container_width=True)

    # ── Novel KPI 2: NSI ─────────────────────────────────────────
    st.markdown("<div class='section-header'>Novel KPI 2 — NSI · Network Stress Index</div>", unsafe_allow_html=True)
    st.markdown(novel_kpi_caption("NSI"), unsafe_allow_html=True)

    nsi_df     = compute_nsi(df)
    latest_nsi = nsi_df.sort_values("Week_Number").groupby("Warehouse_ID").last().reset_index()
    latest_nsi = latest_nsi.sort_values("NSI", ascending=False)

    bar_colors = [WH_PALETTE.get(wh, COLOR_BLUE) for wh in latest_nsi["Warehouse_ID"]]
    fig_nsi = go.Figure(go.Bar(
        x=latest_nsi["Warehouse_ID"], y=latest_nsi["NSI"],
        marker_color=bar_colors,
        text=latest_nsi["NSI"].apply(lambda v: f"{v:.1f}%"),
        textposition="outside",
    ))
    apply_base_layout(fig_nsi, f"Network Stress Index — Latest Week ({int(latest_nsi['Week_Number'].iloc[0])})")
    fig_nsi.update_layout(yaxis_title="NSI (%)", yaxis_range=[0, latest_nsi["NSI"].max() * 1.25])
    st.plotly_chart(fig_nsi, use_container_width=True)

    top_wh  = latest_nsi.iloc[0]["Warehouse_ID"]
    top_nsi = latest_nsi.iloc[0]["NSI"]
    st.markdown(
        kpi_card_html("🚨 Highest Intervention Priority", f"{top_wh}  ({top_nsi:.1f}% of cluster stress)", "red"),
        unsafe_allow_html=True,
    )

    # ── Novel KPI 3: WMS ─────────────────────────────────────────
    st.markdown("<div class='section-header'>Novel KPI 3 — WMS · Warehouse Momentum Score</div>", unsafe_allow_html=True)
    st.markdown(novel_kpi_caption("WMS"), unsafe_allow_html=True)

    wms_df   = compute_wms(t4)
    wms_filt = wms_df[
        (wms_df["Week_Number"] >= week_range[0]) &
        (wms_df["Week_Number"] <= week_range[1])
    ].dropna(subset=["WMS"])

    if wms_filt.empty:
        st.info("WMS needs at least 5 weeks of data. Expand your week range.")
    else:
        fig_wms = go.Figure()
        for wh in sorted(wms_filt["Warehouse_ID"].unique()):
            sub = wms_filt[wms_filt["Warehouse_ID"] == wh].sort_values("Week_Number")
            fig_wms.add_trace(go.Scatter(
                x=sub["Week_Number"], y=sub["WMS"],
                mode="lines+markers", name=wh,
                line=dict(color=WH_PALETTE.get(wh, COLOR_BLUE), width=2),
                marker=dict(size=5),
            ))
        fig_wms.add_hline(y=60, line_dash="dash", line_color=COLOR_GREEN, annotation_text="Improving >60")
        fig_wms.add_hline(y=40, line_dash="dot",  line_color=COLOR_RED,   annotation_text="Deteriorating <40")
        apply_base_layout(fig_wms, "Warehouse Momentum Score — Weekly per Warehouse")
        fig_wms.update_layout(yaxis_title="WMS (0–100)", yaxis_range=[0, 105])
        st.plotly_chart(fig_wms, use_container_width=True)

        latest_wms = wms_filt.sort_values("Week_Number").groupby("Warehouse_ID").last().reset_index()
        cols_wms   = st.columns(len(latest_wms))
        for i, row in latest_wms.iterrows():
            wms_val   = row["WMS"]
            c         = "green" if wms_val > 60 else "amber" if wms_val >= 40 else "red"
            direction = "↑ Improving" if wms_val > 60 else "→ Flat" if wms_val >= 40 else "↓ Deteriorating"
            cols_wms[i % len(cols_wms)].markdown(
                kpi_card_html(f"{row['Warehouse_ID']} WMS", f"{wms_val:.1f}", c, sub=direction),
                unsafe_allow_html=True,
            )

    # ── Sustainability index ──────────────────────────────────────
    st.markdown("<div class='section-header'>Sustainability Index — Energy per Unit Shipped</div>", unsafe_allow_html=True)
    df["Sustainability_Calc"] = df["Energy_Consumed_kWh"] / df["Units_Shipped_Week"]
    fig_sust = go.Figure()
    for wh in sorted(df["Warehouse_ID"].unique()):
        sub = df[df["Warehouse_ID"] == wh].sort_values("Week_Number")
        fig_sust.add_trace(go.Scatter(
            x=sub["Week_Number"], y=sub["Sustainability_Calc"],
            mode="lines+markers", name=wh,
            line=dict(color=WH_PALETTE.get(wh, COLOR_BLUE), width=2),
            marker=dict(size=5),
        ))
    apply_base_layout(fig_sust, "Sustainability Index (kWh per Unit Shipped)")
    fig_sust.update_layout(yaxis_title="kWh / Unit")
    st.plotly_chart(fig_sust, use_container_width=True)