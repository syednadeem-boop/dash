"""
tabs/warehouse_manager.py
Renders the Warehouse Manager tab — Tab 2.
Data source: t3 (table3_weekly_warehouse)
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

from utils.kpi_computations import compute_ivv, compute_opvar, compute_wedr
from utils.chart_helpers import (
    kpi_card_html, apply_base_layout, scatter_with_threshold,
    COLOR_GREEN, COLOR_AMBER, COLOR_RED, COLOR_BLUE, COLOR_PURPLE, WH_PALETTE,
    color_for_ivv,
)


def render(t3: pd.DataFrame):
    # ── Tab header ───────────────────────────────────────────────
    st.markdown("""
    <div style='padding: 12px 0 4px 0;'>
        <h2 style='color: white; font-size: 20px; margin: 0;'>🟢 Warehouse Manager View</h2>
        <p style='color: #9ca3af; font-size: 13px; margin: 4px 0 0 0;'>
            Weekly operational health — OTIF, cost, inventory, and forward-looking risk signals.
            Designed for week-over-week planning and resource allocation decisions.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # ── Sidebar filters ──────────────────────────────────────────
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🟢 Warehouse Manager Filters")

    all_wh = sorted(t3["Warehouse_ID"].unique())
    sel_wh = st.sidebar.multiselect("Warehouse ID", all_wh, default=all_wh, key="wm_wh")

    all_weeks = sorted(t3["Week_Number"].unique())
    week_range = st.sidebar.select_slider(
        "Week Range", options=all_weeks,
        value=(all_weeks[0], all_weeks[-1]), key="wm_week"
    )

    # ── Apply filters ────────────────────────────────────────────
    df = t3.copy()
    if sel_wh:
        df = df[df["Warehouse_ID"].isin(sel_wh)]
    df = df[(df["Week_Number"] >= week_range[0]) & (df["Week_Number"] <= week_range[1])]

    if df.empty:
        st.warning("No data matches the selected filters.")
        return

    # ── Standard KPIs — aggregated ───────────────────────────────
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

    otif_pct       = total_otif / total_orders * 100 if total_orders else 0
    cost_per_order = total_cost / total_orders if total_orders else 0
    labor_prod     = total_proc / total_labor if total_labor else 0
    space_util     = total_used / total_space * 100 if total_space else 0
    inv_accuracy   = total_matching / total_counted * 100 if total_counted else 0
    shrinkage      = total_damaged / total_inv_val * 100 if total_inv_val else 0
    return_rate    = total_returns / total_orders * 100 if total_orders else 0
    carrying_pct   = total_carrying / total_inv_val * 100 if total_inv_val else 0

    def pct_class(v, hi, lo):
        if v >= hi: return "green"
        if v >= lo: return "amber"
        return "red"

    st.markdown("<div class='section-header'>Standard KPIs — Aggregated over Selection</div>", unsafe_allow_html=True)
    cols = st.columns(4)

    kpis = [
        ("OTIF %",              f"{otif_pct:.1f}%",          pct_class(otif_pct, 95, 85)),
        ("Cost / Order",        f"₹{cost_per_order:,.0f}",   "blue"),
        ("Labor Productivity",  f"{labor_prod:.1f} u/hr",    "blue"),
        ("Space Utilization",   f"{space_util:.1f}%",        pct_class(100 - space_util, 30, 10)),
        ("Inventory Accuracy",  f"{inv_accuracy:.1f}%",      pct_class(inv_accuracy, 98, 95)),
        ("Shrinkage Rate",      f"{shrinkage:.2f}%",         "red" if shrinkage > 1 else "amber" if shrinkage > 0.5 else "green"),
        ("Return Rate",         f"{return_rate:.1f}%",       "red" if return_rate > 5 else "amber" if return_rate > 2 else "green"),
        ("Carrying Cost %",     f"{carrying_pct:.1f}%",      "red" if carrying_pct > 25 else "amber" if carrying_pct > 15 else "green"),
    ]

    for i, (label, val, cls) in enumerate(kpis):
        cols[i % 4].markdown(kpi_card_html(label, val, cls), unsafe_allow_html=True)

    # ── Weekly OTIF trend ────────────────────────────────────────
    st.markdown("<div class='section-header'>OTIF % — Weekly Trend by Warehouse</div>", unsafe_allow_html=True)
    otif_trend = df.groupby(["Week_Number", "Warehouse_ID"])["OTIF %"].mean().reset_index()

    fig_otif = go.Figure()
    for wh in otif_trend["Warehouse_ID"].unique():
        sub = otif_trend[otif_trend["Warehouse_ID"] == wh].sort_values("Week_Number")
        fig_otif.add_trace(go.Scatter(
            x=sub["Week_Number"], y=sub["OTIF %"],
            mode="lines+markers", name=wh,
            line=dict(color=WH_PALETTE.get(wh, COLOR_BLUE), width=2),
            marker=dict(size=5),
        ))
    fig_otif.add_hline(y=95, line_dash="dash", line_color=COLOR_GREEN, annotation_text="Target 95%")
    apply_base_layout(fig_otif, "OTIF % by Warehouse (Weekly)")
    fig_otif.update_layout(yaxis_title="OTIF (%)")
    st.plotly_chart(fig_otif, use_container_width=True)

    # ── Novel KPI 1: IVV ─────────────────────────────────────────
    st.markdown("<div class='section-header'>Novel KPI 1 — Inventory Velocity Volatility (IVV)</div>", unsafe_allow_html=True)
    st.caption("Rolling 8-week CV of inventory turnover. <15% 🟢  15–40% 🟡  >40% 🔴  (lower = more stable)")

    ivv_df = compute_ivv(t3[t3["Warehouse_ID"].isin(sel_wh)])
    ivv_filtered = ivv_df[(ivv_df["Week_Number"] >= week_range[0]) & (ivv_df["Week_Number"] <= week_range[1])]
    ivv_valid = ivv_filtered.dropna(subset=["IVV"])

    if ivv_valid.empty:
        st.info("IVV requires at least 8 weeks of data per warehouse. Expand your week range.")
    else:
        fig_ivv = go.Figure()
        for wh in ivv_valid["Warehouse_ID"].unique():
            sub = ivv_valid[ivv_valid["Warehouse_ID"] == wh].sort_values("Week_Number")
            fig_ivv.add_trace(go.Scatter(
                x=sub["Week_Number"], y=sub["IVV"],
                mode="lines+markers", name=wh,
                line=dict(color=WH_PALETTE.get(wh, COLOR_BLUE), width=2),
                marker=dict(size=5),
            ))
        fig_ivv.add_hline(y=15, line_dash="dash", line_color=COLOR_GREEN, annotation_text="Good <15%")
        fig_ivv.add_hline(y=40, line_dash="dot",  line_color=COLOR_RED,   annotation_text="Alert >40%")
        apply_base_layout(fig_ivv, "Inventory Velocity Volatility (Rolling 8-Week CV)")
        fig_ivv.update_layout(yaxis_title="IVV (%)")
        st.plotly_chart(fig_ivv, use_container_width=True)

        # Latest IVV per warehouse
        latest_ivv = ivv_valid.sort_values("Week_Number").groupby("Warehouse_ID").last().reset_index()
        cols_ivv = st.columns(len(latest_ivv))
        for i, row in latest_ivv.iterrows():
            c = "green" if row["IVV"] < 15 else "amber" if row["IVV"] <= 40 else "red"
            cols_ivv[i % len(cols_ivv)].markdown(
                kpi_card_html(f"{row['Warehouse_ID']} IVV", f"{row['IVV']:.1f}%", c),
                unsafe_allow_html=True
            )

    # ── Novel KPI 2: Op-VaR ──────────────────────────────────────
    st.markdown("<div class='section-header'>Novel KPI 2 — Operational Value at Risk (Op-VaR)</div>", unsafe_allow_html=True)
    st.caption("Rolling 4-week µ + 1.645σ of delayed orders. Red bars exceed Op-VaR threshold — elevated risk.")

    opvar_df = compute_opvar(t3[t3["Warehouse_ID"].isin(sel_wh)])
    opvar_filt = opvar_df[
        (opvar_df["Week_Number"] >= week_range[0]) &
        (opvar_df["Week_Number"] <= week_range[1])
    ].dropna(subset=["OpVaR"])

    if opvar_filt.empty:
        st.info("Op-VaR requires at least 4 weeks of data per warehouse. Expand your week range.")
    else:
        wh_tabs = st.tabs(list(opvar_filt["Warehouse_ID"].unique()))
        for wh_tab, wh in zip(wh_tabs, opvar_filt["Warehouse_ID"].unique()):
            with wh_tab:
                sub = opvar_filt[opvar_filt["Warehouse_ID"] == wh].sort_values("Week_Number")
                fig_opvar = scatter_with_threshold(sub, "Week_Number", "Orders_Delayed", "OpVaR",
                                                   title=f"{wh} — Delayed Orders vs Op-VaR Threshold")
                fig_opvar.update_layout(yaxis_title="Orders Delayed")
                st.plotly_chart(fig_opvar, use_container_width=True)

    # ── Novel KPI 3: WEDR ────────────────────────────────────────
    st.markdown("<div class='section-header'>Novel KPI 3 — Workforce Efficiency Decay Rate (WEDR)</div>", unsafe_allow_html=True)
    st.caption("OLS regression slope of weekly labor productivity vs time. β > 0 = improving 🟢, β < 0 = declining 🔴")

    wedr_results = compute_wedr(t3[t3["Warehouse_ID"].isin(sel_wh)])

    if wedr_results.empty:
        st.info("WEDR needs ≥5 data points per warehouse. Expand the week range.")
    else:
        # Show trend lines per warehouse
        df_prod = t3[t3["Warehouse_ID"].isin(sel_wh)].copy()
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
            col = WH_PALETTE.get(wh, COLOR_BLUE)

            fig_wedr.add_trace(go.Scatter(
                x=sub["Week_Number"], y=sub["Productivity"],
                mode="markers", name=f"{wh} data",
                marker=dict(color=col, size=6, opacity=0.6),
                showlegend=True,
            ))

            # OLS trend line
            x_arr = sub["Week_Number"].values
            y_hat = row["WEDR_slope"] * x_arr + (sub["Productivity"].mean() - row["WEDR_slope"] * x_arr.mean())
            fig_wedr.add_trace(go.Scatter(
                x=x_arr, y=y_hat,
                mode="lines", name=f"{wh} trend (β={slope:+.3f})",
                line=dict(color=col, width=2, dash="dash"),
            ))

        apply_base_layout(fig_wedr, "Labor Productivity Trend (WEDR) — OLS Regression per Warehouse")
        fig_wedr.update_layout(yaxis_title="Units / Labor Hour")
        st.plotly_chart(fig_wedr, use_container_width=True)

        # WEDR summary cards
        cols_wedr = st.columns(len(wedr_results))
        for i, row in wedr_results.iterrows():
            slope = row["WEDR_slope"]
            c = "green" if slope > 0 else "red"
            direction = "↑ Improving" if slope > 0 else "↓ Declining"
            cols_wedr[i % len(cols_wedr)].markdown(
                kpi_card_html(
                    f"{row['Warehouse_ID']} WEDR β",
                    f"{slope:+.4f}",
                    c,
                    sub=direction,
                ),
                unsafe_allow_html=True
            )
