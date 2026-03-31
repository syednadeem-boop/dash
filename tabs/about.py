"""
tabs/about.py — About & Methodology Tab
Role personas, novel KPI mathematics, and data sources.
"""

import streamlit as st


def render():

    st.markdown("""
    <div style='padding:14px 0 8px 0;'>
        <div class='tab-header-title'>⬡ ABOUT & METHODOLOGY</div>
        <div class='tab-header-sub'>
            Role personas · Novel KPI mathematics · Data sources
        </div>
    </div>
    """, unsafe_allow_html=True)

    sec1, sec2, sec3 = st.tabs([
        "👤  Role Personas",
        "🧮  Novel KPI Mathematics",
        "🗄️  Data Sources",
    ])

    # ══════════════════════════════════════════════════════════════
    # SECTION 1 — ROLE PERSONAS
    # ══════════════════════════════════════════════════════════════
    with sec1:
        st.markdown("<div class='section-header'>Who this dashboard is built for</div>",
                    unsafe_allow_html=True)

        personas = [
            {
                "role":       "🔵 Shift Incharge (SI)",
                "tab":        "Tab 1",
                "scope":      "Single warehouse · Single 8-hour shift",
                "reports_to": "Warehouse Manager",
                "controls":   "Staff deployment, zone assignments, equipment allocation within the shift",
                "decisions": [
                    "Is my crew showing up and working at full capacity?",
                    "Are picking errors increasing — and why?",
                    "Is the workload distributed fairly or is one zone overloaded?",
                    "Do I need to call in extra staff or authorise overtime?",
                ],
                "kpis":       "Attendance Rate, Picks/Hour, Order Accuracy, On-Time Dispatch, Shift Throughput, Overtime Hours, Incident Count, Equip. Downtime, Dock-to-Stock Time, Receiving Accuracy",
                "novel":      "SER (hitting targets?), EMI (are errors trending up?), CES (is the crew balanced?)",
                "horizon":    "Next 4–8 hours",
                "color":      "#00b4d8",
            },
            {
                "role":       "🟢 Warehouse Manager (WM)",
                "tab":        "Tab 2",
                "scope":      "Single warehouse · Weekly",
                "reports_to": "Cluster Warehouse Manager",
                "controls":   "Headcount planning, inventory policy, cost management, OTIF performance for the site",
                "decisions": [
                    "Are we meeting our OTIF commitment to customers this week?",
                    "Is our cost per order creeping up — where is the waste?",
                    "Is inventory moving predictably or are there sudden demand swings?",
                    "Is the workforce becoming more or less productive over weeks?",
                ],
                "kpis":       "OTIF %, Cost/Order, Labor Productivity, Space Utilization, Inventory Accuracy, Shrinkage Rate, Return Rate, Carrying Cost %",
                "novel":      "IVV (is inventory flow stable?), OpVaR (how bad could delays get?), WEDR (is productivity drifting?)",
                "horizon":    "This week + next 2 weeks",
                "color":      "#00d084",
            },
            {
                "role":       "🟣 Cluster Warehouse Manager (CWM)",
                "tab":        "Tab 3",
                "scope":      "All warehouses in the cluster · Weekly + strategic",
                "reports_to": "Regional Director / VP Supply Chain",
                "controls":   "Resource reallocation across sites, escalation decisions, strategic interventions",
                "decisions": [
                    "Which warehouse is the weakest link dragging the cluster down?",
                    "Is overall cluster OTIF at risk of missing the SLA?",
                    "Where should I send additional headcount or capital investment?",
                    "Is any warehouse on a deteriorating trajectory that needs a corrective action plan?",
                ],
                "kpis":       "Cluster OTIF %, Attrition Rate, SLA Compliance, Sustainability Index, Cost Per Unit",
                "novel":      "CPS (single health score per site), NSI (who is causing the most cluster stress?), WMS (is performance momentum positive or negative?)",
                "horizon":    "This week + next quarter",
                "color":      "#9b5de5",
            },
        ]

        for p in personas:
            st.markdown(f"""
            <div style='background:linear-gradient(145deg,#0d1520 0%,#0f1d2e 100%);
                        border:1px solid #1a2540;border-left:4px solid {p["color"]};
                        border-radius:14px;padding:24px 28px;margin-bottom:20px;'>
                <div style='font-size:18px;font-weight:800;color:{p["color"]};
                            font-family:"Bebas Neue",sans-serif;letter-spacing:2px;margin-bottom:4px;'>
                    {p["role"]} &nbsp;<span style='font-size:12px;color:#64748b;font-family:monospace;
                    font-weight:400;letter-spacing:1px;'>{p["tab"]}</span>
                </div>
                <div style='display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:16px;'>
                    <div>
                        <div style='font-size:9px;color:#64748b;letter-spacing:2px;font-family:monospace;
                                    text-transform:uppercase;margin-bottom:6px;'>Scope</div>
                        <div style='font-size:13px;color:#e2e8f0;'>{p["scope"]}</div>
                    </div>
                    <div>
                        <div style='font-size:9px;color:#64748b;letter-spacing:2px;font-family:monospace;
                                    text-transform:uppercase;margin-bottom:6px;'>Reports To</div>
                        <div style='font-size:13px;color:#e2e8f0;'>{p["reports_to"]}</div>
                    </div>
                    <div>
                        <div style='font-size:9px;color:#64748b;letter-spacing:2px;font-family:monospace;
                                    text-transform:uppercase;margin-bottom:6px;'>Controls</div>
                        <div style='font-size:13px;color:#e2e8f0;'>{p["controls"]}</div>
                    </div>
                    <div>
                        <div style='font-size:9px;color:#64748b;letter-spacing:2px;font-family:monospace;
                                    text-transform:uppercase;margin-bottom:6px;'>Decision Horizon</div>
                        <div style='font-size:13px;color:#e2e8f0;'>{p["horizon"]}</div>
                    </div>
                </div>
                <div style='margin-top:16px;'>
                    <div style='font-size:9px;color:#64748b;letter-spacing:2px;font-family:monospace;
                                text-transform:uppercase;margin-bottom:8px;'>Key Questions This Tab Answers</div>
                    {''.join(f"""<div style='font-size:12px;color:#94a3b8;padding:4px 0 4px 12px;
                        border-left:2px solid {p["color"]}33;margin-bottom:4px;'>— {q}</div>""" for q in p["decisions"])}
                </div>
                <div style='margin-top:16px;display:grid;grid-template-columns:1fr 1fr;gap:12px;'>
                    <div>
                        <div style='font-size:9px;color:#64748b;letter-spacing:2px;font-family:monospace;
                                    text-transform:uppercase;margin-bottom:6px;'>Standard KPIs</div>
                        <div style='font-size:11px;color:#94a3b8;'>{p["kpis"]}</div>
                    </div>
                    <div>
                        <div style='font-size:9px;color:{p["color"]};letter-spacing:2px;font-family:monospace;
                                    text-transform:uppercase;margin-bottom:6px;'>Novel KPIs</div>
                        <div style='font-size:11px;color:#94a3b8;'>{p["novel"]}</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════
    # SECTION 2 — NOVEL KPI MATHEMATICS
    # ══════════════════════════════════════════════════════════════
    with sec2:
        st.markdown("<div class='section-header'>Mathematical Definitions of all 9 Novel KPIs</div>",
                    unsafe_allow_html=True)

        kpis = [
            # ── Tab 1 ──────────────────────────────────────────────
            {
                "name":   "SER — Shift Efficiency Ratio",
                "tab":    "Tab 1 · Shift Incharge",
                "color":  "#00b4d8",
                "what":   "Measures how much of the planned unit processing target was actually achieved in the shift.",
                "formula": "SER = (Units_Processed_Actual ÷ Units_Processed_Target) × 100",
                "variables": [
                    ("Units_Processed_Actual", "Total units physically picked, packed, or processed during the shift"),
                    ("Units_Processed_Target", "Pre-set target for the shift based on labor hours and historical throughput"),
                ],
                "thresholds": [
                    ("≥ 100%", "green",  "On or ahead of plan"),
                    ("85–99%", "amber",  "Slight underperformance — monitor"),
                    ("< 85%",  "red",    "Significant shortfall — investigate immediately"),
                ],
                "inspiration": "Adapted from Overall Equipment Effectiveness (OEE) — specifically the Performance Rate component, applied to human-driven warehouse operations instead of machine throughput.",
            },
            {
                "name":   "EMI — Error Momentum Index",
                "tab":    "Tab 1 · Shift Incharge",
                "color":  "#00b4d8",
                "what":   "Tracks whether picking errors are trending upward or downward using an Exponentially Weighted Moving Average (EWMA) — the same technique used in financial volatility modelling.",
                "formula": "Error_Rate_t = (Error_Picks_t ÷ Total_Picks_t) × 100\nEMI_t = λ × Error_Rate_t + (1 − λ) × EMI_(t−1)\nwhere λ = 0.3 (decay factor)",
                "variables": [
                    ("Error_Picks_t",  "Number of incorrectly picked items on day t"),
                    ("Total_Picks_t",  "Total picks attempted on day t"),
                    ("λ (lambda)",     "Smoothing factor — 0.3 gives 30% weight to today, 70% to history; higher λ = more reactive"),
                    ("EMI_(t−1)",      "Previous day's EMI value — seeds the momentum"),
                ],
                "thresholds": [
                    ("Slope > 0", "red",   "Errors accelerating — requires root cause analysis"),
                    ("Slope < 0", "green", "Errors decelerating — current practices working"),
                ],
                "inspiration": "Directly adapted from EWMA in quantitative finance (RiskMetrics model) where it is used to estimate time-varying volatility. Here, error rate replaces return volatility.",
            },
            {
                "name":   "CES — Crew Entropy Score",
                "tab":    "Tab 1 · Shift Incharge",
                "color":  "#00b4d8",
                "what":   "Measures how evenly workload is distributed across workers in a shift using Shannon Entropy from information theory. A score of 1 means perfectly equal distribution; near 0 means one worker is doing everything.",
                "formula": "p_i = Worker_i_Units ÷ Σ(All_Worker_Units)\nRaw_Entropy = −Σ(p_i × log₂(p_i))\nCES = Raw_Entropy ÷ log₂(N)\nwhere N = number of workers in the shift",
                "variables": [
                    ("p_i",          "Proportion of total shift output contributed by worker i"),
                    ("log₂(p_i)",    "Information-theoretic weight — punishes extreme imbalance"),
                    ("N",            "Total number of workers in the shift"),
                    ("log₂(N)",      "Maximum possible entropy for N workers — used to normalise CES to [0, 1]"),
                ],
                "thresholds": [
                    ("> 0.75", "green", "Balanced crew — workload well distributed"),
                    ("0.50–0.75", "amber", "Moderate imbalance — consider zone rebalancing"),
                    ("< 0.50",  "red",  "Severe imbalance — one worker carrying the shift"),
                ],
                "inspiration": "Shannon Entropy (1948) from information theory, commonly used in ecology to measure species diversity and in ML to measure class impurity (e.g. decision tree splits). Here applied to workforce productivity distribution.",
            },
            # ── Tab 2 ──────────────────────────────────────────────
            {
                "name":   "IVV — Inventory Velocity Volatility",
                "tab":    "Tab 2 · Warehouse Manager",
                "color":  "#00d084",
                "what":   "Measures how stable inventory turnover is week-to-week using a rolling Coefficient of Variation (CV). Low IVV = predictable flow. High IVV = erratic demand or supply disruptions.",
                "formula": "Turnover_w = Total_Units_Shipped_w ÷ Avg_Inventory_Held_w\nIVV = (σ_8wk ÷ μ_8wk) × 100\nwhere σ and μ are rolling 8-week std dev and mean of Turnover",
                "variables": [
                    ("Turnover_w",       "Inventory turnover for week w — how many times inventory was cycled"),
                    ("Avg_Inventory_Held_w", "Average units held in stock during week w"),
                    ("σ_8wk",            "Standard deviation of turnover over the last 8 weeks"),
                    ("μ_8wk",            "Mean turnover over the last 8 weeks"),
                    ("CV = σ ÷ μ",       "Coefficient of Variation — normalises volatility relative to average level"),
                ],
                "thresholds": [
                    ("< 15%",  "green", "Stable and predictable — replenishment can be automated"),
                    ("15–40%", "amber", "Moderate volatility — review replenishment triggers"),
                    ("> 40%",  "red",   "High volatility — demand is erratic, stop auto-replenishment"),
                ],
                "inspiration": "Coefficient of Variation is a standard statistical measure of relative dispersion. Applied here analogously to how it is used in financial risk management to measure return consistency relative to the mean.",
            },
            {
                "name":   "Op-VaR — Operational Value at Risk",
                "tab":    "Tab 2 · Warehouse Manager",
                "color":  "#00d084",
                "what":   "Estimates the worst-case number of delayed orders in a given week at the 95th percentile confidence level, using the parametric VaR method from quantitative finance.",
                "formula": "OpVaR = μ_4wk + 1.645 × σ_4wk\nwhere μ and σ are rolling 4-week mean and std dev of Orders_Delayed",
                "variables": [
                    ("μ_4wk",   "Rolling 4-week mean of delayed orders"),
                    ("σ_4wk",   "Rolling 4-week standard deviation of delayed orders"),
                    ("1.645",   "Z-score for 95th percentile under a normal distribution — same constant used in parametric VaR"),
                    ("Orders_Delayed", "Number of orders not dispatched within the SLA window in that week"),
                ],
                "thresholds": [
                    ("Actual > OpVaR", "red",   "Red bar — delayed orders exceeded the statistical safety threshold"),
                    ("Actual ≤ OpVaR", "blue",  "Within expected range — no escalation needed"),
                ],
                "inspiration": "Directly adapted from Parametric Value at Risk (J.P. Morgan RiskMetrics, 1994), where VaR = μ + z × σ estimates the worst-case loss at a given confidence level. Replaces financial loss with operational delay count.",
            },
            {
                "name":   "WEDR — Workforce Efficiency Decay Rate",
                "tab":    "Tab 2 · Warehouse Manager",
                "color":  "#00d084",
                "what":   "Measures whether labor productivity is improving or declining over time by fitting an Ordinary Least Squares (OLS) regression line to weekly productivity data. The slope β tells the direction and magnitude of the trend.",
                "formula": "Productivity_w = Units_Processed_Week_w ÷ Total_Labor_Hours_Week_w\nβ = Σ[(w − w̄)(P_w − P̄)] ÷ Σ[(w − w̄)²]\nwhere w = week number, P = productivity",
                "variables": [
                    ("Productivity_w",  "Units processed per labor hour in week w"),
                    ("β (slope)",       "OLS regression slope — units/hour gained or lost per week"),
                    ("w̄",              "Mean week number over the regression window"),
                    ("P̄",              "Mean productivity over the regression window"),
                ],
                "thresholds": [
                    ("β > 0", "green", "Productivity improving week-over-week"),
                    ("β < 0", "red",   "Productivity declining — investigate fatigue, absenteeism, or process issues"),
                ],
                "inspiration": "OLS linear regression — a foundational econometrics tool. Used here the same way economists measure productivity growth trends (TFP analysis). The β coefficient is the marginal change in output per unit time.",
            },
            # ── Tab 3 ──────────────────────────────────────────────
            {
                "name":   "CPS — Cluster Pulse Score",
                "tab":    "Tab 3 · Cluster Warehouse Manager",
                "color":  "#9b5de5",
                "what":   "A composite health score for each warehouse that penalises both delivery (OTIF) and accuracy gaps simultaneously, with OTIF weighted higher. Score of 100 = perfect; declines quadratically as gaps widen.",
                "formula": "OTIF_Gap = max(0, OTIF_Target − OTIF_Actual)\nAcc_Gap  = max(0, Accuracy_Target − Order_Accuracy_Actual)\nCPS = 100 − [0.6 × OTIF_Gap² + 0.4 × Acc_Gap²]\nCPS clipped to [0, 100]",
                "variables": [
                    ("OTIF_Gap",       "Shortfall in delivery performance vs target — zero if meeting target"),
                    ("Acc_Gap",        "Shortfall in order accuracy vs target — zero if meeting target"),
                    ("0.6 / 0.4",      "Weights — OTIF penalised 50% more than accuracy as it is customer-facing"),
                    ("Quadratic",      "Squaring the gaps means large misses are penalised disproportionately more than small ones"),
                ],
                "thresholds": [
                    ("≥ 85", "green", "Healthy warehouse — no intervention needed"),
                    ("60–84", "amber", "Needs monitoring — flag for weekly review"),
                    ("< 60",  "red",  "Failing — immediate site visit and corrective action"),
                ],
                "inspiration": "Composite scoring with quadratic penalty functions — analogous to how credit scoring models and academic performance indices penalise deviations from benchmarks non-linearly.",
            },
            {
                "name":   "NSI — Network Stress Index",
                "tab":    "Tab 3 · Cluster Warehouse Manager",
                "color":  "#9b5de5",
                "what":   "Measures what share of total cluster operational stress each warehouse is responsible for, weighted by its order volume. Tells the CWM exactly where to focus resources — not just who is performing poorly, but who is hurting the cluster the most.",
                "formula": "Gap_i = max(0, OTIF_Target − OTIF_Actual_i)\nVol_Share_i = Total_Orders_i ÷ Cluster_Total_Orders\nStress_i = Gap_i² × Vol_Share_i\nNSI_i = (Stress_i ÷ Σ Stress_j) × 100",
                "variables": [
                    ("Gap_i",       "OTIF shortfall for warehouse i — zero if at or above target"),
                    ("Vol_Share_i", "Warehouse i's share of total cluster order volume — weights stress by throughput"),
                    ("Stress_i",    "Weighted stress contribution — large gap × high volume = biggest problem"),
                    ("NSI_i",       "Percentage of total cluster stress attributed to warehouse i — sums to 100% across all warehouses"),
                ],
                "thresholds": [
                    ("Highest NSI", "red",  "Intervention priority #1 — allocate management attention here first"),
                    ("Lowest NSI",  "green","Healthy relative to the cluster"),
                ],
                "inspiration": "Inspired by portfolio risk contribution in finance (Component VaR) where each asset's contribution to total portfolio risk is decomposed by its weight and correlation. Here, warehouse volume replaces asset weight.",
            },
            {
                "name":   "WMS — Warehouse Momentum Score",
                "tab":    "Tab 3 · Cluster Warehouse Manager",
                "color":  "#9b5de5",
                "what":   "Captures the direction and strength of a warehouse's OTIF performance trajectory over recent weeks. Uses an EWMA of the rate-of-change of OTIF, then compresses it into a 0–100 score via a sigmoid transformation so extreme values are readable.",
                "formula": "ROC_w = (OTIF_w − OTIF_(w−4)) ÷ OTIF_(w−4) × 100\nEWMA_ROC_w = λ × ROC_w + (1 − λ) × EWMA_ROC_(w−1)  [λ = 0.4]\nWMS = 100 ÷ (1 + e^(−0.3 × EWMA_ROC))",
                "variables": [
                    ("ROC_w",       "Rate of change in OTIF vs 4 weeks ago — positive means improving"),
                    ("EWMA_ROC",    "Exponentially weighted average of ROC — smooths out week-to-week noise"),
                    ("λ = 0.4",     "Decay factor — 40% weight on current week, 60% on history"),
                    ("Sigmoid",     "Maps EWMA_ROC from (−∞, +∞) to (0, 100) — centred at 50, never hits extremes"),
                    ("e^(−0.3x)",   "Steepness parameter 0.3 — controls how sharply the score reacts to momentum changes"),
                ],
                "thresholds": [
                    ("> 60", "green", "Positive momentum — warehouse improving"),
                    ("40–60", "amber", "Flat — no clear direction, watch next 2 weeks"),
                    ("< 40",  "red",  "Negative momentum — deteriorating, raise corrective action plan"),
                ],
                "inspiration": "Combines two finance concepts: (1) EWMA momentum from technical analysis / algorithmic trading where price rate-of-change is smoothed to identify trends, and (2) Sigmoid activation from neural networks / logistic regression to bound unbounded values into an interpretable 0–100 scale.",
            },
        ]

        for kpi in kpis:
            with st.expander(f"{kpi['name']}  ·  {kpi['tab']}", expanded=False):

                st.markdown(f"""
                <div style='border-left:3px solid {kpi["color"]};padding-left:14px;margin-bottom:16px;'>
                    <div style='font-size:13px;color:#e2e8f0;line-height:1.6;'>{kpi["what"]}</div>
                </div>
                """, unsafe_allow_html=True)

                col_f, col_v = st.columns([1, 1])

                with col_f:
                    st.markdown("**Formula**")
                    st.code(kpi["formula"], language="text")

                with col_v:
                    st.markdown("**Variables**")
                    for var, desc in kpi["variables"]:
                        st.markdown(f"""
                        <div style='margin-bottom:8px;'>
                            <span style='font-family:monospace;font-size:12px;color:{kpi["color"]};
                                         font-weight:700;'>{var}</span>
                            <span style='font-size:12px;color:#94a3b8;'> — {desc}</span>
                        </div>
                        """, unsafe_allow_html=True)

                st.markdown("**Thresholds**")
                th_cols = st.columns(len(kpi["thresholds"]))
                color_map = {"green": "#00d084", "amber": "#ffb800", "red": "#ff4757", "blue": "#00b4d8"}
                for col, (threshold, color, meaning) in zip(th_cols, kpi["thresholds"]):
                    hex_col = color_map.get(color, "#00b4d8")
                    col.markdown(f"""
                    <div style='background:#080c14;border:1px solid #1a2540;
                                border-top:3px solid {hex_col};border-radius:8px;
                                padding:10px;text-align:center;'>
                        <div style='font-size:14px;font-weight:800;color:{hex_col};
                                    font-family:"Bebas Neue",sans-serif;'>{threshold}</div>
                        <div style='font-size:11px;color:#94a3b8;margin-top:4px;'>{meaning}</div>
                    </div>
                    """, unsafe_allow_html=True)

                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown(f"""
                <div style='background:#0d1f35;border:1px solid #1a2540;border-radius:8px;
                            padding:12px 16px;margin-top:8px;'>
                    <span style='font-size:9px;color:{kpi["color"]};letter-spacing:2px;
                                 font-family:monospace;text-transform:uppercase;
                                 font-weight:700;'>Academic Inspiration → </span>
                    <span style='font-size:12px;color:#94a3b8;'>{kpi["inspiration"]}</span>
                </div>
                """, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════
    # SECTION 3 — DATA SOURCES
    # ══════════════════════════════════════════════════════════════
    with sec3:
        st.markdown("<div class='section-header'>Data Sources & Table Schema</div>",
                    unsafe_allow_html=True)

        tables = [
            {
                "file":  "table1_shift_level.xlsx",
                "used":  "Tab 1 — Shift Incharge",
                "grain": "One row per shift per warehouse per day",
                "color": "#00b4d8",
                "cols": [
                    ("Shift_ID",                    "Unique identifier for each shift"),
                    ("Warehouse_ID",                "Warehouse the shift belongs to"),
                    ("Date",                        "Calendar date of the shift"),
                    ("Shift_Type",                  "Morning / Afternoon / Night"),
                    ("Staff_Scheduled",             "Number of workers rostered for the shift"),
                    ("Staff_Present",               "Number who actually showed up"),
                    ("Total_Picks",                 "Total picking operations performed"),
                    ("Error_Picks",                 "Picks with errors (wrong item, wrong quantity)"),
                    ("Units_Processed_Actual",      "Units actually processed in the shift"),
                    ("Units_Processed_Target",      "Target units for the shift"),
                    ("Orders_Dispatched",           "Orders sent out during the shift"),
                    ("Orders_Dispatched_OnTime",    "Orders dispatched within SLA window"),
                    ("Overtime_Hours",              "Hours worked beyond standard shift length"),
                    ("Incidents_Reported",          "Safety or operational incidents logged"),
                    ("Equipment_Downtime_Hours",    "Hours lost to equipment failures"),
                    ("Items_Received",              "Inbound items received at dock"),
                    ("Items_Received_Correctly",    "Inbound items correctly documented"),
                    ("Dock_to_Stock_Time_Mins",     "Minutes from dock arrival to putaway completion"),
                    ("Total_Labor_Hours",           "Total man-hours worked in the shift"),
                ],
            },
            {
                "file":  "table2_worker_level.xlsx",
                "used":  "Tab 1 — Shift Incharge (CES only)",
                "grain": "One row per worker per shift",
                "color": "#00b4d8",
                "cols": [
                    ("Shift_ID",               "Links to table1 — identifies the shift this worker belongs to"),
                    ("Date",                   "Calendar date"),
                    ("Worker_Units_Processed", "Units processed by this individual worker in the shift"),
                ],
            },
            {
                "file":  "table3_weekly_warehouse.xlsx",
                "used":  "Tab 2 — Warehouse Manager",
                "grain": "One row per warehouse per week",
                "color": "#00d084",
                "cols": [
                    ("Warehouse_ID",             "Warehouse identifier"),
                    ("Week_Number",              "Week number (1–16)"),
                    ("Total_Orders",             "Total customer orders received"),
                    ("Orders_OnTime_InFull",     "Orders delivered On Time and In Full"),
                    ("OTIF %",                   "Pre-computed OTIF percentage"),
                    ("Total_Operating_Cost",     "Total cost of running the warehouse for the week"),
                    ("Total_Units_Shipped",      "Units dispatched to customers"),
                    ("Total_Labor_Hours_Week",   "Total labor hours across all shifts"),
                    ("Units_Processed_Week",     "Total units processed (inbound + outbound)"),
                    ("Inventory_Value_Total",    "Total value of inventory held"),
                    ("Inventory_Damaged_Lost",   "Value of inventory written off as damaged or lost"),
                    ("Total_Returns",            "Orders returned by customers"),
                    ("Carrying_Cost",            "Cost of holding inventory (storage, insurance, capital)"),
                    ("Storage_Space_Total_sqft", "Total available storage area"),
                    ("Storage_Space_Used_sqft",  "Storage area actually occupied"),
                    ("Items_Counted_Cycle",      "Items checked in cycle count"),
                    ("Items_Matching_System",    "Cycle count items matching WMS records"),
                    ("Avg_Inventory_Held",       "Average units in stock during the week — used for IVV"),
                    ("Orders_Delayed",           "Orders not dispatched within SLA — used for Op-VaR"),
                ],
            },
            {
                "file":  "table4_cwm_cluster.xlsx",
                "used":  "Tab 3 — Cluster Warehouse Manager",
                "grain": "One row per warehouse per week — all 5 warehouses × 16 weeks = 80 rows",
                "color": "#9b5de5",
                "cols": [
                    ("Warehouse_ID",               "Warehouse identifier (WH-1 through WH-5)"),
                    ("Week_Number",                "Week number (1–16)"),
                    ("OTIF_Actual",                "Actual OTIF % for the warehouse that week"),
                    ("OTIF_Target",                "Target OTIF % (typically 95)"),
                    ("Order_Accuracy_Actual",      "Actual order accuracy %"),
                    ("Accuracy_Target",            "Target accuracy % (typically 99)"),
                    ("Total_Orders_Week",          "Orders handled by this warehouse"),
                    ("Cluster_Total_Orders_Week",  "Total orders across all cluster warehouses — used for NSI volume weighting"),
                    ("Orders_Delayed_Week",        "Delayed orders for the week"),
                    ("Total_Operating_Cost_Week",  "Operating cost for the week"),
                    ("Workforce_Attrition_Count",  "Staff who left during the week"),
                    ("Total_Headcount",            "Total workforce size"),
                    ("SLA_Breaches",               "Number of SLA violations"),
                    ("Energy_Consumed_kWh",        "Energy used in kWh"),
                    ("Units_Shipped_Week",         "Units dispatched to customers"),
                ],
            },
        ]

        for t in tables:
            with st.expander(f"📄 {t['file']}  —  {t['used']}", expanded=False):
                st.markdown(f"""
                <div style='font-size:11px;color:{t["color"]};font-family:monospace;
                            letter-spacing:1.5px;text-transform:uppercase;margin-bottom:12px;'>
                    Granularity: {t["grain"]}
                </div>
                """, unsafe_allow_html=True)

                for col_name, col_desc in t["cols"]:
                    st.markdown(f"""
                    <div style='display:flex;gap:16px;padding:6px 0;
                                border-bottom:1px solid #1a2540;'>
                        <div style='font-family:monospace;font-size:12px;color:{t["color"]};
                                    font-weight:700;min-width:220px;'>{col_name}</div>
                        <div style='font-size:12px;color:#94a3b8;'>{col_desc}</div>
                    </div>
                    """, unsafe_allow_html=True)