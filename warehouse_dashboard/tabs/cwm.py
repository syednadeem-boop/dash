"""
tabs/cwm.py
Renders the Cluster Warehouse Manager tab — Tab 3.
Data source: t4 (table4_cwm_cluster)
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

from utils.kpi_computations import compute_cps, compute_nsi, compute_wms
from utils.chart_helpers import (
    kpi_card_html, apply_base_layout, bar_chart,
    COLOR_GREEN, COLOR_AMBER, COLOR_RED, COLOR_BLUE, WH_PALETTE,
    color_for_cps, color_for_wms,
)


def render(t4: pd.DataFrame):
    # ── Tab header ───────────────────────────────────────────────
    st.markdown("""
    <div style='padding: 12px 0 4px 0;'>
        <h2 style='color: white; font-size: 20px; margin: 0;'>🟣 Cluster Warehouse Manager View</h2>
        <p style='color: #9ca3af; font-size: 13px; margin: 4px 0 0 0;'>
            Cross-warehouse portfolio intelligence — cluster OTIF, network stress, momentum signals,
            and sustainability. All warehouses shown side by side for benchmarking.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # ── Sidebar filters ──────────────────────────────────────────
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🟣 CWM Filters")

    all_weeks = sorted(t4["Week_Number"].unique())
    week_range = st.sidebar.select_slider(
        "Week Range", options=all_weeks,
        value=(all_weeks[0], all_weeks[-1]), key="cwm_week"
    )

    df = t4[(t4["Week_Number"] >= week_range[0]) & (t4["Week_Number"] <= week_range[1])].copy()

    if df.empty:
        st.warning("No data matches the selected filters.")
        return

    # ── Standard KPIs — cluster-level aggregated ─────────────────
    # Cluster-wide OTIF: weighted average
    weighted_otif = (df["OTIF_Actual"] * df["Total_Orders_Week"]).sum() / df["Total_Orders_Week"].sum()
    attrition_rate = df["Workforce_Attrition_Count"].sum() / df["Total_Headcount"].sum() * 100
    total_orders   = df["Total_Orders_Week"].sum()
    total_breaches = df["SLA_Breaches"].sum()
    sla_compliance = (1 - total_breaches / total_orders) * 100 if total_orders else 0
    sustainability = df["Energy_Consumed_kWh"].sum() / df["Units_Shipped_Week"].sum()
    cost_per_unit  = df["Total_Operating_Cost_Week"].sum() / df["Units_Shipped_Week"].sum()

    st.markdown("<div class='section-header'>Standard KPIs — Cluster Aggregate</div>", unsafe_allow_html=True)
    cols = st.columns(5)
    std_kpis = [
        ("Cluster OTIF %",      f"{weighted_otif:.1f}%",     "green" if weighted_otif >= 95 else "amber" if weighted_otif >= 85 else "red"),
        ("Attrition Rate",      f"{attrition_rate:.1f}%",    "red" if attrition_rate > 5 else "amber" if attrition_rate > 2 else "green"),
        ("SLA Compliance",      f"{sla_compliance:.1f}%",    "green" if sla_compliance >= 98 else "amber" if sla_compliance >= 95 else "red"),
        ("Sustainability Index", f"{sustainability:.2f} kWh/u", "blue"),
        ("Cost Per Unit",       f"₹{cost_per_unit:.2f}",     "blue"),
    ]
    for i, (label, val, cls) in enumerate(std_kpis):
        cols[i].markdown(kpi_card_html(label, val, cls), unsafe_allow_html=True)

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

    # ── Novel KPI 1: CPS ────────────────────────────────────────
    st.markdown("<div class='section-header'>Novel KPI 1 — Cluster Pulse Score (CPS)</div>", unsafe_allow_html=True)
    st.caption("CPS = 100 − [0.6 × OTIF_Gap² + 0.4 × Acc_Gap²].  ≥85 🟢  60–84 🟡  <60 🔴")

    cps_df = compute_cps(df)
    latest_cps = cps_df.sort_values("Week_Number").groupby("Warehouse_ID").last().reset_index()

    # Scorecard tiles
    cols_cps = st.columns(len(latest_cps))
    for i, row in latest_cps.iterrows():
        cps_val = row["CPS"]
        c = "green" if cps_val >= 85 else "amber" if cps_val >= 60 else "red"
        cols_cps[i % len(cols_cps)].markdown(
            kpi_card_html(
                row["Warehouse_ID"],
                f"{cps_val:.1f}",
                c,
                sub=f"Week {int(row['Week_Number'])}",
            ),
            unsafe_allow_html=True
        )

    # CPS trend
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

    # ── Novel KPI 2: NSI ────────────────────────────────────────
    st.markdown("<div class='section-header'>Novel KPI 2 — Network Stress Index (NSI)</div>", unsafe_allow_html=True)
    st.caption("NSI shows each warehouse's share of total cluster stress. Higher = bigger intervention priority.")

    nsi_df = compute_nsi(df)
    latest_nsi = nsi_df.sort_values("Week_Number").groupby("Warehouse_ID").last().reset_index()
    latest_nsi = latest_nsi.sort_values("NSI", ascending=False)

    bar_colors = [WH_PALETTE.get(wh, COLOR_BLUE) for wh in latest_nsi["Warehouse_ID"]]
    fig_nsi = go.Figure(go.Bar(
        x=latest_nsi["Warehouse_ID"],
        y=latest_nsi["NSI"],
        marker_color=bar_colors,
        text=latest_nsi["NSI"].apply(lambda v: f"{v:.1f}%"),
        textposition="outside",
    ))
    apply_base_layout(fig_nsi, f"Network Stress Index — Latest Week ({int(latest_nsi['Week_Number'].iloc[0])})")
    fig_nsi.update_layout(yaxis_title="NSI (%)", yaxis_range=[0, latest_nsi["NSI"].max() * 1.2])
    st.plotly_chart(fig_nsi, use_container_width=True)

    top_wh = latest_nsi.iloc[0]["Warehouse_ID"]
    top_nsi = latest_nsi.iloc[0]["NSI"]
    st.markdown(
        kpi_card_html("🚨 Highest Intervention Priority", f"{top_wh}  ({top_nsi:.1f}% of stress)", "red"),
        unsafe_allow_html=True
    )

    # ── Novel KPI 3: WMS ────────────────────────────────────────
    st.markdown("<div class='section-header'>Novel KPI 3 — Warehouse Momentum Score (WMS)</div>", unsafe_allow_html=True)
    st.caption("Sigmoid-transformed EWMA of 4-week OTIF rate-of-change. >60 🟢  40–60 🟡  <40 🔴")

    wms_df = compute_wms(t4)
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

        # Latest WMS cards
        latest_wms = wms_filt.sort_values("Week_Number").groupby("Warehouse_ID").last().reset_index()
        cols_wms = st.columns(len(latest_wms))
        for i, row in latest_wms.iterrows():
            wms_val = row["WMS"]
            c = "green" if wms_val > 60 else "amber" if wms_val >= 40 else "red"
            direction = "↑ Improving" if wms_val > 60 else "→ Flat" if wms_val >= 40 else "↓ Deteriorating"
            cols_wms[i % len(cols_wms)].markdown(
                kpi_card_html(f"{row['Warehouse_ID']} WMS", f"{wms_val:.1f}", c, sub=direction),
                unsafe_allow_html=True
            )

    # ── Attrition trend ──────────────────────────────────────────
    st.markdown("<div class='section-header'>Attrition Rate % — Weekly per Warehouse</div>", unsafe_allow_html=True)

    df["Attrition_Rate_Calc"] = df["Workforce_Attrition_Count"] / df["Total_Headcount"] * 100
    fig_attr = go.Figure()
    for wh in sorted(df["Warehouse_ID"].unique()):
        sub = df[df["Warehouse_ID"] == wh].sort_values("Week_Number")
        fig_attr.add_trace(go.Scatter(
            x=sub["Week_Number"], y=sub["Attrition_Rate_Calc"],
            mode="lines+markers", name=wh,
            line=dict(color=WH_PALETTE.get(wh, COLOR_BLUE), width=2),
            marker=dict(size=5),
        ))
    apply_base_layout(fig_attr, "Workforce Attrition Rate (%) per Warehouse")
    fig_attr.update_layout(yaxis_title="Attrition Rate (%)")
    st.plotly_chart(fig_attr, use_container_width=True)

    # ── Sustainability index trend ───────────────────────────────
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
