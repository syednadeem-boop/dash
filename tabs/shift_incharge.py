"""
tabs/shift_incharge.py — Shift Incharge View (Tab 1)
Fixed to Warehouse 1 only. Standard KPIs have dropdown filter.
Novel KPI captions from theme.py — edit there.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

from utils.kpi_computations import compute_ser, compute_emi, compute_ces
from utils.chart_helpers import (
    kpi_card_html, novel_kpi_caption, apply_base_layout,
    kpi_definitions_expander,
    COLOR_GREEN, COLOR_AMBER, COLOR_RED, COLOR_BLUE, WH_PALETTE,
)
from utils.theme import MUTED_COLOR, TEXT_COLOR, STD_KPI_DEFINITIONS

# ── Warehouse locked for this role ────────────────────────────────────────
FIXED_WAREHOUSE = "WH-1"


def render(t1: pd.DataFrame, t2: pd.DataFrame):

    # ── Tab header ───────────────────────────────────────────────
    st.markdown(f"""
    <div style='padding:14px 0 8px 0;'>
        <div class='tab-header-title'>⬡ SHIFT INCHARGE VIEW</div>
        <div class='tab-header-sub'>
            Warehouse <strong style='color:#00b4d8;'>{FIXED_WAREHOUSE}</strong> only &nbsp;·&nbsp;
            Monitors shift-level execution — attendance, throughput, error momentum, and crew balance.
            Decisions within a single 8-hour shift window.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Sidebar — lock warehouse, expose only shift + date ───────
    st.sidebar.markdown("### ⬡ SHIFT INCHARGE")

    # Pre-filter to WH-1
    df_wh = t1[t1["Warehouse_ID"] == FIXED_WAREHOUSE].copy()

    all_shifts = sorted(df_wh["Shift_Type"].unique())
    sel_shift  = st.sidebar.multiselect("Shift Type", all_shifts, default=all_shifts, key="si_shift")

    min_date = df_wh["Date"].min().date()
    max_date = df_wh["Date"].max().date()
    date_range = st.sidebar.date_input(
        "Date Range", value=(min_date, max_date),
        min_value=min_date, max_value=max_date, key="si_date",
    )

    # ── Apply filters ────────────────────────────────────────────
    df = df_wh.copy()
    if sel_shift:
        df = df[df["Shift_Type"].isin(sel_shift)]
    if len(date_range) == 2:
        df = df[(df["Date"].dt.date >= date_range[0]) & (df["Date"].dt.date <= date_range[1])]

    t2_filtered = t2[t2["Shift_ID"].isin(df["Shift_ID"])]

    if df.empty:
        st.warning("No data matches the selected filters.")
        return

    # ── Compute standard KPIs ────────────────────────────────────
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

    attendance_rate    = total_present / total_scheduled * 100  if total_scheduled else 0
    picks_per_hour     = total_picks / total_labor_hrs           if total_labor_hrs else 0
    order_accuracy     = (total_picks - total_errors) / total_picks * 100 if total_picks else 0
    ontime_dispatch    = total_ontime / total_dispatched * 100   if total_dispatched else 0
    equip_downtime_pct = total_equip_down / total_labor_hrs * 100 if total_labor_hrs else 0
    recv_accuracy      = total_recv_ok / total_received * 100    if total_received else 0

    def pct_class(val, hi=90, lo=75):
        if val >= hi: return "green"
        if val >= lo: return "amber"
        return "red"

    all_kpis = {
        "Attendance Rate":    (f"{attendance_rate:.1f}%",    pct_class(attendance_rate, 95, 85)),
        "Picks / Hour":       (f"{picks_per_hour:.1f}",      "blue"),
        "Order Accuracy":     (f"{order_accuracy:.1f}%",     pct_class(order_accuracy, 99, 95)),
        "On-Time Dispatch":   (f"{ontime_dispatch:.1f}%",    pct_class(ontime_dispatch, 95, 85)),
        "Shift Throughput":   (f"{total_units:,.0f} units",  "blue"),
        "Overtime Hours":     (f"{total_overtime:.1f} hrs",  "amber" if total_overtime > 50 else "green"),
        "Incident Count":     (f"{total_incidents:.0f}",     "red" if total_incidents > 5 else "green"),
        "Equip. Downtime":    (f"{equip_downtime_pct:.1f}%", "red" if equip_downtime_pct > 10 else "amber" if equip_downtime_pct > 5 else "green"),
        "Dock-to-Stock Time": (f"{avg_dock_stock:.0f} mins", "blue"),
        "Receiving Accuracy": (f"{recv_accuracy:.1f}%",      pct_class(recv_accuracy, 98, 95)),
    }

    # ── Standard KPIs — with dropdown filter ─────────────────────
    st.markdown("<div class='section-header'>Standard KPIs — Aggregated over Selection</div>", unsafe_allow_html=True)

    with st.expander("⚙  Filter which KPIs to display", expanded=False):
        kpi_names = list(all_kpis.keys())
        sel_kpis = st.multiselect("Select KPIs to show", kpi_names, default=kpi_names, key="si_kpi_filter")

    shown_kpis = [(k, *all_kpis[k]) for k in (sel_kpis if sel_kpis else list(all_kpis.keys()))]
    n = len(shown_kpis)
    cols = st.columns(min(n, 5))
    for i, (label, val, cls) in enumerate(shown_kpis):
        with cols[i % min(n, 5)]:
            defn = STD_KPI_DEFINITIONS.get(label)
            if defn:
                with st.popover("ℹ️", use_container_width=False):
                    st.markdown(f"**{label}**")
                    st.caption(f"📐 {defn[0]}")
                    st.markdown("⚠️ **If this goes bad**")
                    st.caption(defn[1])
            st.markdown(kpi_card_html(label, val, cls), unsafe_allow_html=True)

    # ── Novel KPI 1: SER ─────────────────────────────────────────
    st.markdown("<div class='section-header'>Novel KPI 1 — SER · Shift Efficiency Ratio</div>", unsafe_allow_html=True)
    st.markdown(novel_kpi_caption("SER"), unsafe_allow_html=True)

    df_ser = compute_ser(df)
    ser_daily = (
        df_ser.groupby("Date")
        .agg(Units_Actual=("Units_Processed_Actual", "sum"),
             Units_Target=("Units_Processed_Target", "sum"))
        .reset_index()
    )
    ser_daily["SER"] = ser_daily["Units_Actual"] / ser_daily["Units_Target"] * 100

    fig_ser = go.Figure()
    fig_ser.add_trace(go.Scatter(
        x=ser_daily["Date"], y=ser_daily["SER"],
        mode="lines+markers", name="SER",
        line=dict(color=WH_PALETTE.get(FIXED_WAREHOUSE, COLOR_BLUE), width=2.5),
        marker=dict(size=6),
        fill="tozeroy",
        fillcolor="rgba(0,180,216,0.06)",
    ))
    fig_ser.add_hline(y=100, line_dash="dash", line_color=COLOR_GREEN, annotation_text="Target 100%")
    fig_ser.add_hline(y=85,  line_dash="dot",  line_color=COLOR_RED,   annotation_text="Alert 85%")
    apply_base_layout(fig_ser, f"{FIXED_WAREHOUSE} — Shift Efficiency Ratio over Time")
    fig_ser.update_layout(yaxis_title="SER (%)")
    st.plotly_chart(fig_ser, use_container_width=True)

    latest_ser = ser_daily["SER"].iloc[-1] if not ser_daily.empty else 0
    c_ser = "green" if latest_ser >= 100 else "amber" if latest_ser >= 85 else "red"
    st.markdown(kpi_card_html(f"{FIXED_WAREHOUSE} Latest SER", f"{latest_ser:.1f}%", c_ser), unsafe_allow_html=True)

    # ── Novel KPI 2: EMI ─────────────────────────────────────────
    st.markdown("<div class='section-header'>Novel KPI 2 — EMI · Error Momentum Index</div>", unsafe_allow_html=True)
    st.markdown(novel_kpi_caption("EMI"), unsafe_allow_html=True)

    emi_df = compute_emi(df)

    fig_emi = go.Figure()
    fig_emi.add_trace(go.Bar(
        x=emi_df["Date"], y=emi_df["Error_Rate"],
        name="Daily Error Rate", marker_color=COLOR_BLUE, opacity=0.35,
    ))
    fig_emi.add_trace(go.Scatter(
        x=emi_df["Date"], y=emi_df["EMI"],
        mode="lines", name="EMI (EWMA)",
        line=dict(color=COLOR_RED, width=2.5),
    ))
    apply_base_layout(fig_emi, f"{FIXED_WAREHOUSE} — Error Momentum Index")
    fig_emi.update_layout(yaxis_title="Error Rate (%)", barmode="overlay")
    st.plotly_chart(fig_emi, use_container_width=True)

    if len(emi_df) >= 5:
        recent_slope = np.polyfit(range(5), emi_df["EMI"].tail(5).values, 1)[0]
        trend_label  = "📈 Trending UP — Errors worsening" if recent_slope > 0 else "📉 Trending DOWN — Errors improving"
        trend_color  = "red" if recent_slope > 0 else "green"
        st.markdown(kpi_card_html("EMI 5-Day Trend", trend_label, trend_color), unsafe_allow_html=True)

    # ── Novel KPI 3: CES ─────────────────────────────────────────
    st.markdown("<div class='section-header'>Novel KPI 3 — CES · Crew Entropy Score</div>", unsafe_allow_html=True)
    st.markdown(novel_kpi_caption("CES"), unsafe_allow_html=True)

    ces_df = compute_ces(df, t2_filtered)

    if ces_df.empty:
        st.info("Not enough worker-level data to compute CES for the selected filters.")
    else:
        ces_daily = ces_df.groupby("Date")["CES"].mean().reset_index()

        fig_ces = go.Figure()
        fig_ces.add_trace(go.Scatter(
            x=ces_daily["Date"], y=ces_daily["CES"],
            mode="lines+markers", name="CES",
            line=dict(color=WH_PALETTE.get(FIXED_WAREHOUSE, COLOR_BLUE), width=2.5),
            marker=dict(size=6),
            fill="tozeroy",
            fillcolor="rgba(0,180,216,0.06)",
        ))
        fig_ces.add_hline(y=0.75, line_dash="dash", line_color=COLOR_GREEN, annotation_text="Good ≥0.75")
        fig_ces.add_hline(y=0.50, line_dash="dot",  line_color=COLOR_RED,   annotation_text="Alert <0.50")
        apply_base_layout(fig_ces, f"{FIXED_WAREHOUSE} — Crew Entropy Score (Daily Mean)")
        fig_ces.update_layout(yaxis_title="CES (0–1)", yaxis_range=[0, 1.05])
        st.plotly_chart(fig_ces, use_container_width=True)

        latest_ces = ces_daily["CES"].iloc[-1]
        c_ces = "green" if latest_ces > 0.75 else "amber" if latest_ces >= 0.5 else "red"
        st.markdown(kpi_card_html(f"{FIXED_WAREHOUSE} Latest CES", f"{latest_ces:.3f}", c_ces), unsafe_allow_html=True)