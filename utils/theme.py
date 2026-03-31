"""
utils/theme.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
CENTRAL THEME & STYLE CONFIG — edit everything here.
All font sizes, colors, and KPI captions live in one place.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

# ── Color Palette ──────────────────────────────────────────────────────────
COLOR_GREEN  = "#00d084"
COLOR_AMBER  = "#ffb800"
COLOR_RED    = "#ff4757"
COLOR_BLUE   = "#00b4d8"
COLOR_PURPLE = "#9b5de5"
COLOR_CYAN   = "#00f5d4"

DARK_BG      = "#080c14"
CARD_BG      = "#0d1520"
CARD_BORDER  = "#1a2540"
PANEL_BG     = "#111827"
GRID_COLOR   = "#1a2540"
TEXT_COLOR   = "#e2e8f0"
MUTED_COLOR  = "#64748b"
ACCENT_COLOR = "#00b4d8"

WH_PALETTE = {
    "WH-1": "#00b4d8",
    "WH-2": "#00d084",
    "WH-3": "#ffb800",
    "WH-4": "#9b5de5",
    "WH-5": "#ff4757",
}

# ── Typography ─────────────────────────────────────────────────────────────
FONT = {
    "display_family": "'Bebas Neue', 'Impact', sans-serif",
    "body_family":    "'DM Sans', 'Segoe UI', sans-serif",
    "mono_family":    "'JetBrains Mono', 'Fira Code', monospace",

    "tab_header_size":    "22px",
    "tab_subtext_size":   "13px",
    "section_header_size":"11px",
    "kpi_label_size":     "10px",
    "kpi_value_size":     "30px",
    "kpi_sub_size":       "11px",
    "caption_size":       "12px",
    "chart_title_size":   14,
    "chart_font_size":    12,
}

# ── Novel KPI Captions — EDIT TEXT HERE ───────────────────────────────────
KPI_CAPTIONS = {
    "SER": {
        "headline": "Are we hitting our picking targets this shift?",
        "action":   "🟢 ≥100 %  → On track, no action needed. "
                    "🟡 85–99 %  → Redistribute workers to slow zones. "
                    "🔴 < 85 %  → Escalate — check equipment and staffing immediately.",
    },
    "EMI": {
        "headline": "Is the error rate getting better or worse over time?",
        "action":   "📉 Trend falling → Good, keep current practices. "
                    "📈 Trend rising  → Pull the last 3 shifts error logs, find the common SKU or zone causing mistakes.",
    },
    "CES": {
        "headline": "Is the workload spread fairly across the crew, or is one person carrying everyone?",
        "action":   "🟢 > 0.75 → Balanced crew, no action. "
                    "🟡 0.50–0.75 → Some workers are overloaded — rebalance zone assignments. "
                    "🔴 < 0.50  → Critical imbalance — reshuffle the crew before next break.",
    },
    "IVV": {
        "headline": "How unpredictably is inventory moving week to week?",
        "action":   "🟢 < 15 % → Stable flow, no change needed. "
                    "🟡 15–40 % → Review replenishment orders — demand is getting choppy. "
                    "🔴 > 40 % → Stop auto-replenishment; review with procurement this week.",
    },
    "OpVaR": {
        "headline": "How many delayed orders should we expect at worst this week?",
        "action":   "Red bars = delayed orders exceeded the safe threshold. "
                    "When breached, reassign labour to dispatch and alert the transport team same day.",
    },
    "WEDR": {
        "headline": "Is your team getting more or less productive week over week?",
        "action":   "↑ Positive slope → Workforce is improving — sustain current training. "
                    "↓ Negative slope → Productivity is dropping — investigate fatigue, absenteeism, or layout bottlenecks.",
    },
    "CPS": {
        "headline": "Single health score for each warehouse — covers delivery speed and accuracy together.",
        "action":   "🟢 ≥ 85 → Healthy, no intervention. "
                    "🟡 60–84 → Flag for weekly review. "
                    "🔴 < 60  → Immediate site visit required — both delivery and accuracy are suffering.",
    },
    "NSI": {
        "headline": "Which warehouse is dragging the whole cluster down the most right now?",
        "action":   "Highest NSI bar = your biggest problem child. "
                    "Prioritise resource deployment and management attention there first.",
    },
    "WMS": {
        "headline": "Is this warehouse trending towards better or worse performance?",
        "action":   "🟢 > 60 → Getting better — let it run. "
                    "🟡 40–60 → Flat — watch closely next 2 weeks. "
                    "🔴 < 40  → Deteriorating trend — raise a corrective action plan this week.",
    },
}

# ── Standard KPI Hover Definitions ────────────────────────────────────────
# Format: "label exactly as written in all_kpis": ("definition", "effect if bad")
STD_KPI_DEFINITIONS = {
    # Tab 1 — Shift Incharge
    "Attendance Rate":    ("Staff present divided by staff scheduled, times 100",
                           "Low attendance means fewer hands on floor — picks per hour drops and overtime spikes"),
    "Picks / Hour":       ("Total picks divided by total labor hours",
                           "Falling rate means crew is slowing down — check zone layout, equipment, or fatigue"),
    "Order Accuracy":     ("Total picks minus error picks, divided by total picks, times 100",
                           "Below 99% means wrong items are leaving the floor — returns and customer complaints follow"),
    "On-Time Dispatch":   ("Orders dispatched on time divided by total orders dispatched, times 100",
                           "Dropping below 95% triggers SLA breaches and delivery penalties"),
    "Shift Throughput":   ("Total units physically processed in the shift",
                           "Low throughput against target is the earliest warning of a broken shift"),
    "Overtime Hours":     ("Total hours worked beyond the standard shift",
                           "High overtime means either understaffing or a throughput problem bleeding into the next shift"),
    "Incident Count":     ("Number of safety or operational incidents reported in the shift",
                           "Any non-zero number needs a root cause — incidents compound into downtime and liability"),
    "Equip. Downtime":    ("Equipment downtime hours divided by total labor hours, times 100",
                           "Above 10% means machinery is the bottleneck — every idle machine idles the workers around it"),
    "Dock-to-Stock Time": ("Average minutes from goods arriving at dock to being putaway in storage",
                           "High values block dock space and delay availability of stock for picking"),
    "Receiving Accuracy": ("Items received correctly divided by total items received, times 100",
                           "Errors here cause phantom inventory — stock that looks available but is not"),
    # Tab 2 — Warehouse Manager
    "OTIF %":             ("Orders delivered On Time and In Full divided by total orders, times 100",
                           "The single most watched customer-facing metric — below 95% puts contracts at risk"),
    "Cost / Order":       ("Total operating cost divided by total orders fulfilled",
                           "Rising cost per order means the warehouse is working harder for the same output"),
    "Labor Productivity": ("Units processed divided by total labor hours",
                           "Declining productivity means the same headcount is moving less — investigate process or morale"),
    "Space Utilization":  ("Storage space used divided by total storage space, times 100",
                           "Above 90% causes congestion and slows pick paths — below 60% means paying for empty air"),
    "Inventory Accuracy": ("Items matching system count divided by items physically counted, times 100",
                           "Below 98% means the WMS cannot be trusted — pick failures and stockouts follow"),
    "Shrinkage Rate":     ("Inventory damaged or lost divided by total inventory value, times 100",
                           "Above 1% signals theft, damage, or receiving errors eating directly into margin"),
    "Return Rate":        ("Total returns divided by total orders, times 100",
                           "High returns point to picking errors or quality issues upstream"),
    "Carrying Cost %":    ("Inventory carrying cost divided by total inventory value, times 100",
                           "Above 25% means cash is tied up in slow-moving stock — review replenishment policy"),
    # Tab 3 — CWM
    "Cluster OTIF %":      ("Weighted average OTIF across all warehouses by order volume",
                            "Cluster-wide miss means no single warehouse can compensate — escalate across all sites"),
    "Attrition Rate":      ("Staff who left divided by total headcount, times 100, across the cluster",
                            "Above 5% cluster-wide means losing institutional knowledge faster than you can train"),
    "SLA Compliance":      ("Total orders minus SLA breaches, divided by total orders, times 100",
                            "Each breach is a contractual failure — patterns here lead to penalty clauses being triggered"),
    "Sustainability Index": ("Total energy consumed in kWh divided by total units shipped",
                             "Rising kWh per unit means the cluster is becoming less energy efficient as volume grows"),
    "Cost Per Unit":       ("Total operating cost divided by total units shipped across the cluster",
                            "Rising cost per unit erodes the entire cluster profit and loss"),
}


# ── CSS ────────────────────────────────────────────────────────────────────
def get_global_css() -> str:
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=DM+Sans:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

/* ── Base ── */
html, body, .stApp {{
    background-color: {DARK_BG};
    font-family: {FONT['body_family']};
    color: {TEXT_COLOR};
}}

/* ── Hide Streamlit chrome ── */
#MainMenu, footer, header {{ visibility: hidden; }}
.block-container {{ padding-top: 1.5rem; }}

/* ── Sidebar ── */
[data-testid="stSidebar"] {{
    background-color: {PANEL_BG};
    border-right: 1px solid {CARD_BORDER};
}}
[data-testid="stSidebar"] .stMarkdown p,
[data-testid="stSidebar"] label {{
    color: {MUTED_COLOR} !important;
    font-size: 12px;
    font-family: {FONT['body_family']};
}}
[data-testid="stSidebar"] h3 {{
    color: {ACCENT_COLOR} !important;
    font-size: 13px;
    letter-spacing: 1.5px;
    font-family: {FONT['mono_family']};
}}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {{
    gap: 6px;
    background-color: {PANEL_BG};
    padding: 8px 10px;
    border-radius: 12px;
    border: 1px solid {CARD_BORDER};
}}
.stTabs [data-baseweb="tab"] {{
    background-color: transparent;
    border-radius: 8px;
    color: {MUTED_COLOR};
    font-weight: 600;
    font-size: 13px;
    font-family: {FONT['body_family']};
    padding: 8px 22px;
    letter-spacing: 0.3px;
    transition: all 0.2s ease;
}}
.stTabs [aria-selected="true"] {{
    background: linear-gradient(135deg, #0ea5e9 0%, #0284c7 100%) !important;
    color: white !important;
    box-shadow: 0 2px 12px rgba(14,165,233,0.35);
}}

/* ── KPI Cards ── */
.kpi-card {{
    background: linear-gradient(145deg, {CARD_BG} 0%, #0f1d2e 100%);
    border: 1px solid {CARD_BORDER};
    border-radius: 14px;
    padding: 18px 16px 14px 16px;
    text-align: center;
    margin-bottom: 10px;
    transition: border-color 0.2s ease, transform 0.15s ease;
    position: relative;
    overflow: visible;
}}
.kpi-card::before {{
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, rgba(0,180,216,0.4), transparent);
}}
.kpi-card:hover {{
    border-color: {ACCENT_COLOR}55;
    transform: translateY(-2px);
}}
.kpi-label {{
    font-size: {FONT['kpi_label_size']};
    text-transform: uppercase;
    letter-spacing: 1.5px;
    color: {MUTED_COLOR};
    margin-bottom: 8px;
    font-weight: 600;
    font-family: {FONT['mono_family']};
}}
.kpi-value {{
    font-size: {FONT['kpi_value_size']};
    font-weight: 800;
    margin-bottom: 4px;
    font-family: {FONT['display_family']};
    letter-spacing: 1px;
}}
.kpi-sub {{
    font-size: {FONT['kpi_sub_size']};
    color: {MUTED_COLOR};
    font-family: {FONT['body_family']};
}}

/* ── Color classes ── */
.green  {{ color: {COLOR_GREEN}; }}
.amber  {{ color: {COLOR_AMBER}; }}
.red    {{ color: {COLOR_RED}; }}
.blue   {{ color: {COLOR_BLUE}; }}
.purple {{ color: {COLOR_PURPLE}; }}

/* ── Section header ── */
.section-header {{
    font-size: {FONT['section_header_size']};
    text-transform: uppercase;
    letter-spacing: 2px;
    color: {MUTED_COLOR};
    font-weight: 700;
    font-family: {FONT['mono_family']};
    border-bottom: 1px solid {CARD_BORDER};
    padding-bottom: 8px;
    margin: 28px 0 14px 0;
}}

/* ── Caption box for novel KPIs ── */
.kpi-caption-box {{
    background: linear-gradient(135deg, #0d1f35 0%, #0a1628 100%);
    border: 1px solid {CARD_BORDER};
    border-left: 3px solid {ACCENT_COLOR};
    border-radius: 10px;
    padding: 14px 18px;
    margin-bottom: 16px;
}}
.kpi-caption-headline {{
    font-size: 13px;
    font-weight: 600;
    color: {TEXT_COLOR};
    margin-bottom: 8px;
    font-family: {FONT['body_family']};
}}
.kpi-caption-action {{
    font-size: {FONT['caption_size']};
    color: #94a3b8;
    line-height: 1.6;
    font-family: {FONT['body_family']};
}}
.kpi-caption-action-label {{
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    color: {ACCENT_COLOR};
    font-weight: 700;
    font-family: {FONT['mono_family']};
    margin-bottom: 5px;
}}

/* ── Expander ── */
.streamlit-expanderHeader {{
    background-color: {CARD_BG} !important;
    border: 1px solid {CARD_BORDER} !important;
    border-radius: 10px !important;
    color: {TEXT_COLOR} !important;
    font-size: 12px !important;
    font-family: {FONT['mono_family']} !important;
    letter-spacing: 1px;
}}
.streamlit-expanderContent {{
    background-color: {CARD_BG} !important;
    border: 1px solid {CARD_BORDER} !important;
    border-top: none !important;
    border-radius: 0 0 10px 10px !important;
    padding: 12px !important;
}}

/* ── Selectbox / Multiselect ── */
.stSelectbox > div > div,
.stMultiSelect > div > div {{
    background-color: {CARD_BG} !important;
    border-color: {CARD_BORDER} !important;
    color: {TEXT_COLOR} !important;
    border-radius: 8px !important;
}}

/* ── Dashboard header ── */
.dash-header {{
    padding: 20px 0 16px 0;
    border-bottom: 1px solid {CARD_BORDER};
    margin-bottom: 20px;
}}
.dash-title {{
    font-family: {FONT['display_family']};
    font-size: 36px;
    color: {TEXT_COLOR};
    letter-spacing: 3px;
    margin: 0;
    line-height: 1;
}}
.dash-subtitle {{
    font-family: {FONT['mono_family']};
    font-size: 11px;
    color: {MUTED_COLOR};
    letter-spacing: 2px;
    margin: 8px 0 0 0;
    text-transform: uppercase;
}}

/* ── Tab view header ── */
.tab-header-title {{
    font-family: {FONT['display_family']};
    font-size: {FONT['tab_header_size']};
    color: {TEXT_COLOR};
    letter-spacing: 2px;
    margin: 0;
}}
.tab-header-sub {{
    font-family: {FONT['body_family']};
    font-size: {FONT['tab_subtext_size']};
    color: {MUTED_COLOR};
    margin: 6px 0 0 0;
    line-height: 1.5;
}}

/* ── Warning / info boxes ── */
.stAlert {{
    border-radius: 10px !important;
    font-family: {FONT['body_family']} !important;
}}

/* ── KPI Hover Tooltip ── */
.kpi-hoverable {{
    position: relative;
}}
.kpi-tooltip {{
    display: none;
    position: absolute;
    bottom: calc(100% + 10px);
    left: 50%;
    transform: translateX(-50%);
    background: #0d1f35;
    border: 1px solid #00b4d8;
    border-radius: 10px;
    padding: 14px 16px;
    width: 260px;
    z-index: 9999;
    text-align: left;
    box-shadow: 0 8px 32px rgba(0,0,0,0.6);
    pointer-events: none;
}}
.kpi-hoverable:hover .kpi-tooltip {{
    display: block;
}}
.kpi-tooltip-label {{
    font-size: 9px;
    letter-spacing: 2px;
    color: #00b4d8;
    font-family: monospace;
    font-weight: 700;
    margin-bottom: 4px;
}}
.kpi-tooltip-text {{
    font-size: 12px;
    color: #94a3b8;
    line-height: 1.5;
    font-family: "DM Sans", sans-serif;
}}
</style>
"""