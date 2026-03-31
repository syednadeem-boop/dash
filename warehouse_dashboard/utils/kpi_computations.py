"""
utils/kpi_computations.py
All KPI formulas in one place — import and call from tab files.
"""

import numpy as np
import pandas as pd
from scipy import stats


# ─────────────────────────────────────────────────────────────────
# TAB 1 — Shift Incharge novel KPIs
# ─────────────────────────────────────────────────────────────────

def compute_ser(df: pd.DataFrame) -> pd.DataFrame:
    """
    Shift Efficiency Ratio = Units_Processed_Actual / Units_Processed_Target × 100
    Returns df with added 'SER' column.
    """
    df = df.copy()
    df["SER"] = (df["Units_Processed_Actual"] / df["Units_Processed_Target"]) * 100
    return df


def compute_emi(df: pd.DataFrame, lam: float = 0.3) -> pd.DataFrame:
    """
    Error Momentum Index — EWMA of daily error rate.
    Error_rate = Error_Picks / Total_Picks × 100
    EMI_t = λ × Error_rate_t + (1-λ) × EMI_(t-1)
    Groups by Date (aggregates across shifts on same day first).
    Returns a DataFrame indexed by Date with 'EMI' column.
    """
    daily = (
        df.groupby("Date", sort=True)
        .agg(Error_Picks=("Error_Picks", "sum"), Total_Picks=("Total_Picks", "sum"))
        .reset_index()
    )
    daily["Error_Rate"] = daily["Error_Picks"] / daily["Total_Picks"] * 100

    emi_values = []
    emi_prev = daily["Error_Rate"].iloc[0]
    for er in daily["Error_Rate"]:
        emi_curr = lam * er + (1 - lam) * emi_prev
        emi_values.append(emi_curr)
        emi_prev = emi_curr

    daily["EMI"] = emi_values
    return daily[["Date", "Error_Rate", "EMI"]]


def compute_ces(t1: pd.DataFrame, t2: pd.DataFrame) -> pd.DataFrame:
    """
    Crew Entropy Score per Shift.
    p_i = Worker_Units_Processed / sum(all workers in shift)
    CES = -Σ(p_i × log2(p_i))  → normalised by log2(N)
    Returns DataFrame with Shift_ID, Date, Warehouse_ID, CES, N_workers
    """
    grp = t2.groupby("Shift_ID")

    records = []
    for shift_id, group in grp:
        n = len(group)
        if n < 2:
            continue
        total = group["Worker_Units_Processed"].sum()
        if total == 0:
            continue
        p = group["Worker_Units_Processed"] / total
        # avoid log(0)
        p = p[p > 0]
        entropy = -np.sum(p * np.log2(p))
        ces_norm = entropy / np.log2(n)

        # get date & warehouse from t1
        meta = t1[t1["Shift_ID"] == shift_id][["Date", "Warehouse_ID"]].iloc[0]
        records.append({
            "Shift_ID": shift_id,
            "Date": meta["Date"],
            "Warehouse_ID": meta["Warehouse_ID"],
            "CES": ces_norm,
            "N_workers": n,
        })

    return pd.DataFrame(records)


# ─────────────────────────────────────────────────────────────────
# TAB 2 — Warehouse Manager novel KPIs
# ─────────────────────────────────────────────────────────────────

def compute_ivv(df: pd.DataFrame, window: int = 8) -> pd.DataFrame:
    """
    Inventory Velocity Volatility — rolling 8-week CV of turnover.
    Turnover = Total_Units_Shipped / Avg_Inventory_Held
    IVV = std(turnover) / mean(turnover) × 100
    Computed per Warehouse_ID.
    """
    df = df.copy()
    df["Turnover"] = df["Total_Units_Shipped"] / df["Avg_Inventory_Held"]

    ivv_list = []
    for wh, grp in df.groupby("Warehouse_ID"):
        grp = grp.sort_values("Week_Number").copy()
        roll = grp["Turnover"].rolling(window, min_periods=window)
        grp["IVV"] = (roll.std() / roll.mean()) * 100
        grp["Warehouse_ID"] = wh
        ivv_list.append(grp)

    return pd.concat(ivv_list).reset_index(drop=True)


def compute_opvar(df: pd.DataFrame, window: int = 4, z: float = 1.645) -> pd.DataFrame:
    """
    Operational VaR — µ + z×σ of rolling delayed orders.
    Returns df with added 'OpVaR' column per warehouse, per week.
    """
    df = df.copy()
    opvar_list = []
    for wh, grp in df.groupby("Warehouse_ID"):
        grp = grp.sort_values("Week_Number").copy()
        roll = grp["Orders_Delayed"].rolling(window, min_periods=window)
        grp["OpVaR"] = roll.mean() + z * roll.std()
        grp["Warehouse_ID"] = wh
        opvar_list.append(grp)

    return pd.concat(opvar_list).reset_index(drop=True)


def compute_wedr(df: pd.DataFrame, min_points: int = 5) -> pd.DataFrame:
    """
    Workforce Efficiency Decay Rate — OLS slope of productivity vs week.
    Productivity = Units_Processed_Week / Total_Labor_Hours_Week
    Returns one row per Warehouse_ID with slope β and p-value.
    """
    df = df.copy()
    df["Productivity"] = df["Units_Processed_Week"] / df["Total_Labor_Hours_Week"]

    results = []
    for wh, grp in df.groupby("Warehouse_ID"):
        grp = grp.sort_values("Week_Number").dropna(subset=["Productivity"])
        if len(grp) < min_points:
            continue
        slope, intercept, r, p, se = stats.linregress(grp["Week_Number"], grp["Productivity"])
        results.append({
            "Warehouse_ID": wh,
            "WEDR_slope": slope,
            "WEDR_pvalue": p,
            "n_weeks": len(grp),
        })

    return pd.DataFrame(results)


# ─────────────────────────────────────────────────────────────────
# TAB 3 — Cluster Warehouse Manager novel KPIs
# ─────────────────────────────────────────────────────────────────

def compute_cps(df: pd.DataFrame) -> pd.DataFrame:
    """
    Cluster Pulse Score per warehouse per week.
    OTIF_Gap = max(0, OTIF_Target - OTIF_Actual)
    Acc_Gap  = max(0, Accuracy_Target - Order_Accuracy_Actual)
    CPS = 100 - [0.6×OTIF_Gap² + 0.4×Acc_Gap²]
    """
    df = df.copy()
    df["OTIF_Gap"]  = np.maximum(0, df["OTIF_Target"]     - df["OTIF_Actual"])
    df["Acc_Gap"]   = np.maximum(0, df["Accuracy_Target"]  - df["Order_Accuracy_Actual"])
    df["CPS"]       = 100 - (0.6 * df["OTIF_Gap"] ** 2 + 0.4 * df["Acc_Gap"] ** 2)
    df["CPS"]       = df["CPS"].clip(0, 100)
    return df


def compute_nsi(df: pd.DataFrame) -> pd.DataFrame:
    """
    Network Stress Index — share of stress each warehouse contributes.
    Gap_i = max(0, OTIF_Target - OTIF_Actual)
    Vol_share_i = Total_Orders_Week / Cluster_Total_Orders_Week
    NSI_i = (Gap_i² × Vol_share_i) / Σ(Gap_j² × Vol_share_j) × 100
    Computed per week.
    """
    df = df.copy()
    df["Gap"]      = np.maximum(0, df["OTIF_Target"] - df["OTIF_Actual"])
    df["Vol_share"]= df["Total_Orders_Week"] / df["Cluster_Total_Orders_Week"]
    df["stress"]   = df["Gap"] ** 2 * df["Vol_share"]

    nsi_list = []
    for week, grp in df.groupby("Week_Number"):
        total_stress = grp["stress"].sum()
        grp = grp.copy()
        grp["NSI"] = (grp["stress"] / total_stress * 100) if total_stress > 0 else 0
        nsi_list.append(grp)

    return pd.concat(nsi_list).reset_index(drop=True)


def compute_wms(df: pd.DataFrame, lam: float = 0.4, lag: int = 4) -> pd.DataFrame:
    """
    Warehouse Momentum Score per warehouse.
    ROC = (OTIF_this - OTIF_4weeksago) / OTIF_4weeksago × 100
    EWMA_ROC = λ×ROC + (1-λ)×EWMA_ROC_prev
    WMS = 100 / (1 + e^(-0.3 × EWMA_ROC))   [sigmoid, centred at 50]
    """
    df = df.copy()
    wms_list = []

    for wh, grp in df.groupby("Warehouse_ID"):
        grp = grp.sort_values("Week_Number").copy()
        grp["OTIF_lag"] = grp["OTIF_Actual"].shift(lag)
        grp["ROC"] = (grp["OTIF_Actual"] - grp["OTIF_lag"]) / grp["OTIF_lag"] * 100

        ewma_roc = 0.0
        ewma_list = []
        for roc in grp["ROC"]:
            if pd.isna(roc):
                ewma_list.append(np.nan)
            else:
                ewma_roc = lam * roc + (1 - lam) * ewma_roc
                ewma_list.append(ewma_roc)

        grp["EWMA_ROC"] = ewma_list
        grp["WMS"] = 100 / (1 + np.exp(-0.3 * grp["EWMA_ROC"]))
        grp["Warehouse_ID"] = wh
        wms_list.append(grp)

    return pd.concat(wms_list).reset_index(drop=True)
