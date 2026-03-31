"""
tabs/warehouse_manager.py — Warehouse Manager View (Tab 2)
Fixed to WH-1 only. Standard KPIs have dropdown filter.
Novel KPI captions from theme.py — edit there.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

from utils.kpi_computations import compute_ivv, compute_opvar, compute_wedr
from utils.chart_helpers import (
    kpi_card_html, novel_kpi_caption, apply_base_layout, scatter_with_threshold,
    kpi_definitions_expander,
    COLOR_GREEN, COLOR_AMBER, COLOR_RED, COLOR_BLUE, WH_PALETTE,
)
from utils.theme import STD_KPI_DEFINITIONS

FIXED_WAREHOUSE = "WH-1"


def render(t3: pd.DataFrame):

    st.markdown(f"""
    <div style='padding:14px 0 8px 0;'>
        <div class='tab-header-title'>⬡ WAREHOUSE MANAGER VIEW</div>
        <div class='tab-header-sub'>
            Warehouse <strong style='color:#00b4d8;'>{FIXED_WAREHOUSE}</strong> only &nbsp;·&nbsp;
            Weekly operational health — OTIF, cost, inventory, and forward-looking risk signals.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Sidebar — lock warehouse ──────────────────────────────────
    st.sidebar.markdown("---")
    st.sidebar.markdown("### ⬡ WAREHOUSE MANAGER")

    df_wh = t3[t3["Warehouse_ID"] == FIXED_WAREHOUSE].copy()

    all_weeks  = sorted(df_wh["Week_Number"].unique())
    week_range = st.sidebar.select_slider(
        "Week Range", options=all_weeks,
        value=(all_weeks[0], all_weeks[-1]), key="wm_week",
    )

    df = df_wh[(df_wh["Week_Number"] >= week_range[0]) & (df_wh["Week_Number"] <= week_range[1])].copy()

    if df.empty:
        st.warning("No data matches the selected filters.")
        return

    # ── Standard KPIs ────────────────────────────────────────────
    total_orders   = df["Total_Orders"].sum()
    total_otif     = df["Orders_OnTime_InFull"].sum()
    total_cost     = df["Total_Operating_Cost"].sum()
    total_units    = df["Total_Units_Shipped"].sum()
    total_labor    = df["Total_Labor_Hours_Week"].sum()
    total_inv_val  = df["Inventory_Value_Total"].sum()
    total_damaged  = df["Inventory_Damaged_Lost"].sum()
    total_returns  = df["Total_Returns"].sum()
    total_carrying = df["Carrying_Cost"].sum()
    total_space    = df["Storage_Space_Total_sqft"].sum()
    total_used     = df["Storage_Space_Used_sqft"].sum()
    total_counted  = df["Items_Counted_Cycle"].sum()
    total_matching = df["Items_Matching_System"].sum()
    total_proc     = df["Units_Processed_Week"].sum()

    otif_pct       = total_otif / total_orders * 100        if total_orders else 0
    cost_per_order = total_cost / total_orders               if total_orders else 0
    labor_prod     = total_proc / total_labor                if total_labor else 0
    space_util     = total_used / total_space * 100          if total_space else 0
    inv_accuracy   = total_matching / total_counted * 100    if total_counted else 0
    shrinkage      = total_damaged / total_inv_val * 100     if total_inv_val else 0
    return_rate    = total_returns / total_orders * 100      if total_orders else 0
    carrying_pct   = total_carrying / total_inv_val * 100    if total_inv_val else 0

    def pct_class(v, hi, lo):
        return "green" if v >= hi else "amber" if v >= lo else "red"

    all_kpis = {
        "OTIF %":             (f"{otif_pct:.1f}%",          pct_class(otif_pct, 95, 85)),
        "Cost / Order":       (f"₹{cost_per_order:,.0f}",   "blue"),
        "Labor Productivity": (f"{labor_prod:.1f} u/hr",    "blue"),
        "Space Utilization":  (f"{space_util:.1f}%",        pct_class(100 - space_util, 30, 10)),
        "Inventory Accuracy": (f"{inv_accuracy:.1f}%",      pct_class(inv_accuracy, 98, 95)),
        "Shrinkage Rate":     (f"{shrinkage:.2f}%",         "red" if shrinkage > 1 else "amber" if shrinkage > 0.5 else "green"),
        "Return Rate":        (f"{return_rate:.1f}%",       "red" if return_rate > 5 else "amber" if return_rate > 2 else "green"),
        "Carrying Cost %":    (f"{carrying_pct:.1f}%",      "red" if carrying_pct > 25 else "amber" if carrying_pct > 15 else "green"),
    }

    st.markdown("<div class='section-header'>Standard KPIs — Aggregated over Selection</div>", unsafe_allow_html=True)

    with st.expander("⚙  Filter which KPIs to display", expanded=False):
        kpi_names = list(all_kpis.keys())
        sel_kpis  = st.multiselect("Select KPIs to show", kpi_names, default=kpi_names, key="wm_kpi_filter")

    shown_kpis = [(k, *all_kpis[k]) for k in (sel_kpis if sel_kpis else list(all_kpis.keys()))]
    n = len(shown_kpis)
    cols = st.columns(min(n, 4))
    for i, (label, val, cls) in enumerate(shown_kpis):
        with cols[i % min(n, 4)]:
            defn = STD_KPI_DEFINITIONS.get(label)
            if defn:
                with st.popover("ℹ️", use_container_width=False):
                    st.markdown(f"**{label}**")
                    st.caption(f"📐 {defn[0]}")
                    st.markdown("⚠️ **If this goes bad**")
                    st.caption(defn[1])
            st.markdown(kpi_card_html(label, val, cls), unsafe_allow_html=True)

    # ── Weekly OTIF trend ────────────────────────────────────────
    st.markdown("<div class='section-header'>OTIF % — Weekly Trend</div>", unsafe_allow_html=True)

    fig_otif = go.Figure()
    fig_otif.add_trace(go.Scatter(
        x=df["Week_Number"], y=df["OTIF %"],
        mode="lines+markers", name=FIXED_WAREHOUSE,
        line=dict(color=WH_PALETTE.get(FIXED_WAREHOUSE, COLOR_BLUE), width=2.5),
        marker=dict(size=6),
        fill="tozeroy", fillcolor="rgba(0,180,216,0.06)",
    ))
    fig_otif.add_hline(y=95, line_dash="dash", line_color=COLOR_GREEN, annotation_text="Target 95%")
    apply_base_layout(fig_otif, f"{FIXED_WAREHOUSE} — OTIF % Weekly")
    fig_otif.update_layout(yaxis_title="OTIF (%)")
    st.plotly_chart(fig_otif, use_container_width=True)

    # ── Novel KPI 1: IVV ─────────────────────────────────────────
    st.markdown("<div class='section-header'>Novel KPI 1 — IVV · Inventory Velocity Volatility</div>", unsafe_allow_html=True)
    st.markdown(novel_kpi_caption("IVV"), unsafe_allow_html=True)

    ivv_df   = compute_ivv(df_wh)
    ivv_filt = ivv_df[(ivv_df["Week_Number"] >= week_range[0]) & (ivv_df["Week_Number"] <= week_range[1])].dropna(subset=["IVV"])

    if ivv_filt.empty:
        st.info("IVV requires at least 8 weeks of data. Expand your week range.")
    else:
        fig_ivv = go.Figure()
        fig_ivv.add_trace(go.Scatter(
            x=ivv_filt["Week_Number"], y=ivv_filt["IVV"],
            mode="lines+markers", name="IVV",
            line=dict(color=WH_PALETTE.get(FIXED_WAREHOUSE, COLOR_BLUE), width=2.5),
            marker=dict(size=6),
        ))
        fig_ivv.add_hline(y=15, line_dash="dash", line_color=COLOR_GREEN, annotation_text="Good <15%")
        fig_ivv.add_hline(y=40, line_dash="dot",  line_color=COLOR_RED,   annotation_text="Alert >40%")
        apply_base_layout(fig_ivv, f"{FIXED_WAREHOUSE} — Inventory Velocity Volatility (Rolling 8-Week CV)")
        fig_ivv.update_layout(yaxis_title="IVV (%)")
        st.plotly_chart(fig_ivv, use_container_width=True)

        latest_ivv = ivv_filt["IVV"].iloc[-1]
        c_ivv = "green" if latest_ivv < 15 else "amber" if latest_ivv <= 40 else "red"
        st.markdown(kpi_card_html(f"{FIXED_WAREHOUSE} Latest IVV", f"{latest_ivv:.1f}%", c_ivv), unsafe_allow_html=True)

    # ── Novel KPI 2: Op-VaR ──────────────────────────────────────
    st.markdown("<div class='section-header'>Novel KPI 2 — Op-VaR · Operational Value at Risk</div>", unsafe_allow_html=True)
    st.markdown(novel_kpi_caption("OpVaR"), unsafe_allow_html=True)

    opvar_df   = compute_opvar(df_wh)
    opvar_filt = opvar_df[
        (opvar_df["Week_Number"] >= week_range[0]) &
        (opvar_df["Week_Number"] <= week_range[1])
    ].dropna(subset=["OpVaR"])

    if opvar_filt.empty:
        st.info("Op-VaR requires at least 4 weeks of data. Expand your week range.")
    else:
        fig_opvar = scatter_with_threshold(
            opvar_filt, "Week_Number", "Orders_Delayed", "OpVaR",
            title=f"{FIXED_WAREHOUSE} — Delayed Orders vs Op-VaR Threshold",
        )
        fig_opvar.update_layout(yaxis_title="Orders Delayed")
        st.plotly_chart(fig_opvar, use_container_width=True)

    # ── Novel KPI 3: WEDR ────────────────────────────────────────
    st.markdown("<div class='section-header'>Novel KPI 3 — WEDR · Workforce Efficiency Decay Rate</div>", unsafe_allow_html=True)
    st.markdown(novel_kpi_caption("WEDR"), unsafe_allow_html=True)

    wedr_results = compute_wedr(df_wh)

    if wedr_results.empty:
        st.info("WEDR needs ≥5 data points. Expand the week range.")
    else:
        df_prod = df_wh.copy()
        df_prod["Productivity"] = df_prod["Units_Processed_Week"] / df_prod["Total_Labor_Hours_Week"]
        df_prod_filt = df_prod[
            (df_prod["Week_Number"] >= week_range[0]) &
            (df_prod["Week_Number"] <= week_range[1])
        ]

        fig_wedr = go.Figure()
        for _, row in wedr_results.iterrows():
            wh = row["Warehouse_ID"]
            sub = df_prod_filt[df_prod_filt["Warehouse_ID"] == wh].sort_values("Week_Number")
            if sub.empty:
                continue
            slope = row["WEDR_slope"]
            col   = WH_PALETTE.get(wh, COLOR_BLUE)

            fig_wedr.add_trace(go.Scatter(
                x=sub["Week_Number"], y=sub["Productivity"],
                mode="markers", name=f"{wh} data",
                marker=dict(color=col, size=7, opacity=0.7),
            ))
            x_arr = sub["Week_Number"].values
            y_hat = slope * x_arr + (sub["Productivity"].mean() - slope * x_arr.mean())
            fig_wedr.add_trace(go.Scatter(
                x=x_arr, y=y_hat, mode="lines",
                name=f"Trend (β={slope:+.3f})",
                line=dict(color=col, width=2, dash="dash"),
            ))

        apply_base_layout(fig_wedr, f"{FIXED_WAREHOUSE} — Labor Productivity Trend (OLS Regression)")
        fig_wedr.update_layout(yaxis_title="Units / Labor Hour")
        st.plotly_chart(fig_wedr, use_container_width=True)

        for _, row in wedr_results.iterrows():
            slope = row["WEDR_slope"]
            c = "green" if slope > 0 else "red"
            direction = "↑ Improving" if slope > 0 else "↓ Declining"
            st.markdown(
                kpi_card_html(f"{row['Warehouse_ID']} WEDR β", f"{slope:+.4f}", c, sub=direction),
                unsafe_allow_html=True,
            )