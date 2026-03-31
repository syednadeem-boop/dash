"""
tabs/shift_incharge.py
Renders the Shift Incharge tab — Tab 1.
Data sources: t1 (table1_shift_level), t2 (table2_worker_level)
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

from utils.kpi_computations import compute_ser, compute_emi, compute_ces
from utils.chart_helpers import (
    kpi_card_html, apply_base_layout, line_chart, bar_chart,
    COLOR_GREEN, COLOR_AMBER, COLOR_RED, COLOR_BLUE, WH_PALETTE,
    color_for_ser, color_for_ces,
)


def render(t1: pd.DataFrame, t2: pd.DataFrame):
    # ── Tab header ───────────────────────────────────────────────
    st.markdown("""
    <div style='padding: 12px 0 4px 0;'>
        <h2 style='color: white; font-size: 20px; margin: 0;'>🔵 Shift Incharge View</h2>
        <p style='color: #9ca3af; font-size: 13px; margin: 4px 0 0 0;'>
            Monitors shift-level execution — attendance, throughput, error momentum, and crew balance.
            Designed for decisions within a single 8-hour shift window.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # ── Sidebar filters ──────────────────────────────────────────
    st.sidebar.markdown("### 🔵 Shift Incharge Filters")

    all_warehouses = sorted(t1["Warehouse_ID"].unique())
    sel_warehouse = st.sidebar.multiselect(
        "Warehouse ID", all_warehouses, default=all_warehouses, key="si_wh"
    )

    all_shifts = sorted(t1["Shift_Type"].unique())
    sel_shift = st.sidebar.multiselect(
        "Shift Type", all_shifts, default=all_shifts, key="si_shift"
    )

    min_date = t1["Date"].min().date()
    max_date = t1["Date"].max().date()
    date_range = st.sidebar.date_input(
        "Date Range", value=(min_date, max_date),
        min_value=min_date, max_value=max_date, key="si_date"
    )

    # ── Apply filters ────────────────────────────────────────────
    df = t1.copy()
    if sel_warehouse:
        df = df[df["Warehouse_ID"].isin(sel_warehouse)]
    if sel_shift:
        df = df[df["Shift_Type"].isin(sel_shift)]
    if len(date_range) == 2:
        df = df[(df["Date"].dt.date >= date_range[0]) & (df["Date"].dt.date <= date_range[1])]

    t2_filtered = t2[t2["Shift_ID"].isin(df["Shift_ID"])]

    if df.empty:
        st.warning("No data matches the selected filters.")
        return

    # ── Compute standard KPIs (aggregated over filter) ───────────
    total_scheduled  = df["Staff_Scheduled"].sum()
    total_present    = df["Staff_Present"].sum()
    total_picks      = df["Total_Picks"].sum()
    total_labor_hrs  = df["Total_Labor_Hours"].sum()
    total_errors     = df["Error_Picks"].sum()
    total_dispatched = df["Orders_Dispatched"].sum()
    total_ontime     = df["Orders_Dispatched_OnTime"].sum()
    total_units      = df["Units_Processed_Actual"].sum()
    total_overtime   = df["Overtime_Hours"].sum()
    total_incidents  = df["Incidents_Reported"].sum()
    total_equip_down = df["Equipment_Downtime_Hours"].sum()
    total_received   = df["Items_Received"].sum()
    total_recv_ok    = df["Items_Received_Correctly"].sum()
    avg_dock_stock   = df["Dock_to_Stock_Time_Mins"].mean()

    attendance_rate   = total_present / total_scheduled * 100 if total_scheduled else 0
    picks_per_hour    = total_picks / total_labor_hrs if total_labor_hrs else 0
    order_accuracy    = (total_picks - total_errors) / total_picks * 100 if total_picks else 0
    ontime_dispatch   = total_ontime / total_dispatched * 100 if total_dispatched else 0
    equip_downtime_pct= total_equip_down / total_labor_hrs * 100 if total_labor_hrs else 0
    recv_accuracy     = total_recv_ok / total_received * 100 if total_received else 0

    # ── Standard KPI cards ───────────────────────────────────────
    st.markdown("<div class='section-header'>Standard KPIs — Aggregated over Selection</div>", unsafe_allow_html=True)
    cols = st.columns(5)

    def pct_class(val, hi=90, lo=75):
        if val >= hi: return "green"
        if val >= lo: return "amber"
        return "red"

    kpis = [
        ("Attendance Rate",      f"{attendance_rate:.1f}%",    pct_class(attendance_rate, 95, 85)),
        ("Picks / Hour",         f"{picks_per_hour:.1f}",      "blue"),
        ("Order Accuracy",       f"{order_accuracy:.1f}%",     pct_class(order_accuracy, 99, 95)),
        ("On-Time Dispatch",     f"{ontime_dispatch:.1f}%",    pct_class(ontime_dispatch, 95, 85)),
        ("Shift Throughput",     f"{total_units:,.0f} units",  "blue"),
        ("Overtime Hours",       f"{total_overtime:.1f} hrs",  "amber" if total_overtime > 50 else "green"),
        ("Incident Count",       f"{total_incidents:.0f}",     "red" if total_incidents > 5 else "green"),
        ("Equip. Downtime",      f"{equip_downtime_pct:.1f}%", "red" if equip_downtime_pct > 10 else "amber" if equip_downtime_pct > 5 else "green"),
        ("Dock-to-Stock Time",   f"{avg_dock_stock:.0f} mins", "blue"),
        ("Receiving Accuracy",   f"{recv_accuracy:.1f}%",      pct_class(recv_accuracy, 98, 95)),
    ]

    for i, (label, val, cls) in enumerate(kpis):
        cols[i % 5].markdown(kpi_card_html(label, val, cls), unsafe_allow_html=True)

    # ── Novel KPI 1: SER ─────────────────────────────────────────
    st.markdown("<div class='section-header'>Novel KPI 1 — Shift Efficiency Ratio (SER)</div>", unsafe_allow_html=True)
    st.caption("SER = Units Processed Actual / Target × 100.  ≥100% 🟢  85–99% 🟡  <85% 🔴")

    df_ser = compute_ser(df)

    # Aggregate SER by date × warehouse
    ser_daily = (
        df_ser.groupby(["Date", "Warehouse_ID"])
        .agg(Units_Actual=("Units_Processed_Actual", "sum"),
             Units_Target=("Units_Processed_Target", "sum"))
        .reset_index()
    )
    ser_daily["SER"] = ser_daily["Units_Actual"] / ser_daily["Units_Target"] * 100

    fig_ser = go.Figure()
    for wh in ser_daily["Warehouse_ID"].unique():
        sub = ser_daily[ser_daily["Warehouse_ID"] == wh].sort_values("Date")
        fig_ser.add_trace(go.Scatter(
            x=sub["Date"], y=sub["SER"],
            mode="lines+markers", name=wh,
            line=dict(color=WH_PALETTE.get(wh, COLOR_BLUE), width=2),
            marker=dict(size=4),
        ))

    fig_ser.add_hline(y=100, line_dash="dash", line_color=COLOR_GREEN, annotation_text="Target 100%")
    fig_ser.add_hline(y=85,  line_dash="dot",  line_color=COLOR_RED,   annotation_text="Alert 85%")
    apply_base_layout(fig_ser, "Shift Efficiency Ratio Over Time")
    fig_ser.update_layout(yaxis_title="SER (%)")
    st.plotly_chart(fig_ser, use_container_width=True)

    # Latest SER per warehouse as small cards
    latest_ser = ser_daily.sort_values("Date").groupby("Warehouse_ID").last().reset_index()
    cols_ser = st.columns(len(latest_ser))
    for i, row in latest_ser.iterrows():
        c = "green" if row["SER"] >= 100 else "amber" if row["SER"] >= 85 else "red"
        cols_ser[i % len(cols_ser)].markdown(
            kpi_card_html(f"{row['Warehouse_ID']} Latest SER", f"{row['SER']:.1f}%", c),
            unsafe_allow_html=True
        )

    # ── Novel KPI 2: EMI ─────────────────────────────────────────
    st.markdown("<div class='section-header'>Novel KPI 2 — Error Momentum Index (EMI)</div>", unsafe_allow_html=True)
    st.caption("EWMA (λ=0.3) of daily error rate. Trending ↑ = concern 🔴, trending ↓ = improving 🟢")

    emi_df = compute_emi(df)

    fig_emi = go.Figure()
    fig_emi.add_trace(go.Bar(
        x=emi_df["Date"], y=emi_df["Error_Rate"],
        name="Daily Error Rate", marker_color=COLOR_BLUE, opacity=0.4,
    ))
    fig_emi.add_trace(go.Scatter(
        x=emi_df["Date"], y=emi_df["EMI"],
        mode="lines", name="EMI (EWMA)",
        line=dict(color=COLOR_RED, width=2.5),
    ))
    apply_base_layout(fig_emi, "Error Momentum Index — Daily Error Rate & EWMA Trend")
    fig_emi.update_layout(yaxis_title="Error Rate (%)", barmode="overlay")
    st.plotly_chart(fig_emi, use_container_width=True)

    # EMI trend indicator
    if len(emi_df) >= 5:
        recent_slope = np.polyfit(range(5), emi_df["EMI"].tail(5).values, 1)[0]
        trend_label  = "📈 Trending UP — Errors worsening" if recent_slope > 0 else "📉 Trending DOWN — Errors improving"
        trend_color  = "red" if recent_slope > 0 else "green"
        st.markdown(kpi_card_html("EMI 5-day Trend", trend_label, trend_color), unsafe_allow_html=True)

    # ── Novel KPI 3: CES ─────────────────────────────────────────
    st.markdown("<div class='section-header'>Novel KPI 3 — Crew Entropy Score (CES)</div>", unsafe_allow_html=True)
    st.caption("Shannon entropy of worker productivity distribution. >0.75 🟢  0.5–0.75 🟡  <0.5 🔴  (1 = perfectly balanced)")

    ces_df = compute_ces(df, t2_filtered)

    if ces_df.empty:
        st.info("Not enough worker-level data to compute CES for the selected filters.")
    else:
        ces_wh = ces_df.groupby(["Date", "Warehouse_ID"])["CES"].mean().reset_index()

        fig_ces = go.Figure()
        for wh in ces_wh["Warehouse_ID"].unique():
            sub = ces_wh[ces_wh["Warehouse_ID"] == wh].sort_values("Date")
            fig_ces.add_trace(go.Scatter(
                x=sub["Date"], y=sub["CES"],
                mode="lines+markers", name=wh,
                line=dict(color=WH_PALETTE.get(wh, COLOR_BLUE), width=2),
                marker=dict(size=4),
            ))

        fig_ces.add_hline(y=0.75, line_dash="dash", line_color=COLOR_GREEN, annotation_text="Good ≥0.75")
        fig_ces.add_hline(y=0.50, line_dash="dot",  line_color=COLOR_RED,   annotation_text="Alert <0.50")
        apply_base_layout(fig_ces, "Crew Entropy Score — Daily Mean per Warehouse")
        fig_ces.update_layout(yaxis_title="CES (0–1)", yaxis_range=[0, 1.05])
        st.plotly_chart(fig_ces, use_container_width=True)

        # Latest CES cards
        latest_ces = ces_wh.sort_values("Date").groupby("Warehouse_ID").last().reset_index()
        cols_ces = st.columns(len(latest_ces))
        for i, row in latest_ces.iterrows():
            c = "green" if row["CES"] > 0.75 else "amber" if row["CES"] >= 0.5 else "red"
            cols_ces[i % len(cols_ces)].markdown(
                kpi_card_html(f"{row['Warehouse_ID']} CES", f"{row['CES']:.3f}", c),
                unsafe_allow_html=True
            )
