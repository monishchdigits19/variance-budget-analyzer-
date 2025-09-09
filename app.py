
import streamlit as st
import pandas as pd
import numpy as np
import io, json
from datetime import datetime
import matplotlib.pyplot as plt

st.set_page_config(layout="wide", page_title="Variable Budget Tracker", initial_sidebar_state="expanded")

# Fixed categories
CATEGORIES = ["Housing","Food & Groceries","Transport","Utilities & Bills","Entertainment","Healthcare","Savings/Investments","Miscellaneous"]

@st.cache_data
def load_sample():
    return pd.read_csv("sample_data.csv", parse_dates=["Date"])

def safe_load_uploaded(uploaded_file):
    try:
        df = pd.read_csv(uploaded_file, parse_dates=["Date"])
        if "Amount" not in df.columns or "Category" not in df.columns or "Type" not in df.columns:
            st.error("Uploaded CSV must have columns: Date, Category, Type, Amount (case-sensitive).")
            return None
        if "Month" not in df.columns:
            df["Month"] = pd.to_datetime(df["Date"]).dt.to_period("M").astype(str)
        return df
    except Exception as e:
        st.error(f"Failed to read uploaded file: {e}")
        return None

def summarize(df):
    total_income = df.loc[df["Type"].str.lower()=="income","Amount"].sum()
    total_expense = df.loc[df["Type"].str.lower()=="expense","Amount"].sum()
    by_cat = df.loc[df["Type"].str.lower()=="expense"].groupby("Category")["Amount"].sum().reindex(CATEGORIES, fill_value=0.0)
    monthly = df.copy()
    monthly["Month"] = pd.to_datetime(monthly["Date"]).dt.to_period("M").astype(str)
    monthly_sum = monthly.groupby(["Month","Type"])["Amount"].sum().unstack(fill_value=0.0)
    return total_income, total_expense, by_cat, monthly_sum

st.title("Variable Budget Tracker (Interactive)")
st.write("Change budgets with sliders and see live comparisons vs actual expenses. Upload your own CSV (Date, Category, Type, Amount) to analyze personal data.")

# Sidebar controls
st.sidebar.header("Controls")
uploaded = st.sidebar.file_uploader("Upload CSV (optional)", type=["csv"])
use_sample = st.sidebar.checkbox("Use sample data", value=True)
time_filter = st.sidebar.selectbox("Time range", options=["All months","Last 3 months","Last 6 months"])

if uploaded is not None:
    df = safe_load_uploaded(uploaded)
    if df is None:
        st.stop()
    use_sample = False
else:
    df = load_sample()

# Allow user to select which months to include
df["Month"] = pd.to_datetime(df["Date"]).dt.to_period("M").astype(str)
months = sorted(df["Month"].unique().tolist())
if time_filter == "Last 3 months":
    months = months[-3:]
elif time_filter == "Last 6 months":
    months = months[-6:]
selected_months = st.sidebar.multiselect("Months to include", options=sorted(df["Month"].unique().tolist()), default=months)
if not selected_months:
    st.sidebar.warning("No months selected, using all months.")
    selected_months = sorted(df["Month"].unique().tolist())

df = df[df["Month"].isin(selected_months)].copy()

# Compute summaries
total_income, total_expense, by_cat, monthly_sum = summarize(df)

st.sidebar.markdown("---")
st.sidebar.subheader("Set your budget")
budget_mode = st.sidebar.radio("Budget input mode", ("Absolute amount", "Percent of income"))
budgets = {}
if budget_mode == "Absolute amount":
    for cat in CATEGORIES:
        default = float(round(by_cat.get(cat,0.0),2))
        budgets[cat] = st.sidebar.number_input(f"{cat}", min_value=0.0, value=default, step=1.0, format="%.2f")
else:
    for cat in CATEGORIES:
        default_pct = 100 * (by_cat.get(cat,0.0) / total_income) if total_income>0 else 0.0
        budgets[cat] = st.sidebar.slider(f"{cat} (%)", min_value=0.0, max_value=100.0, value=float(round(default_pct,1)), step=0.1)
    # convert percentages to amounts
    budgets = {cat: (budgets[cat]/100.0)*total_income for cat in budgets}

total_budgeted = sum(budgets.values())
projected_savings = total_income - total_budgeted

# Main layout
col1, col2 = st.columns([2,1])
with col1:
    st.subheader("Overview")
    st.metric("Total Income", f"${total_income:,.2f}")
    st.metric("Total Expenses (actual)", f"${total_expense:,.2f}")
    st.metric("Total Budgeted", f"${total_budgeted:,.2f}")
    st.metric("Projected Savings (Income - Budgeted)", f"${projected_savings:,.2f}")

    st.markdown("### Expense by Category — Actual vs Budget")
    comp_df = pd.DataFrame({
        "Actual": by_cat.reindex(CATEGORIES),
        "Budget": pd.Series(budgets).reindex(CATEGORIES).fillna(0.0)
    }).fillna(0.0)
    comp_df["Difference"] = comp_df["Budget"] - comp_df["Actual"]
    st.dataframe(comp_df.style.format("${:,.2f}"))

    # Bar chart
    st.bar_chart(comp_df[["Actual","Budget"]])

    st.markdown("### Monthly net savings (actual)")
    if "Income" in monthly_sum.columns and "Expense" in monthly_sum.columns:
        monthly_net = monthly_sum["Income"] - monthly_sum["Expense"]
        st.line_chart(monthly_net)
    else:
        st.info("Not enough monthly Income/Expense data to build net savings chart.")

with col2:
    st.subheader("Budget distribution")
    # Pie chart using matplotlib displayed as image
    import matplotlib.pyplot as plt
    fig1, ax1 = plt.subplots(figsize=(4,4))
    vals = [max(0.01, budgets[c]) for c in CATEGORIES]  # avoid zero-only pie issues
    ax1.pie(vals, labels=CATEGORIES, autopct='%1.1f%%', startangle=140)
    ax1.set_title("Budget distribution")
    st.pyplot(fig1)

    st.markdown("### Actions")
    if st.button("Download budget scenario (JSON)"):
        scenario = {"timestamp": datetime.now().isoformat(), "total_income": float(total_income), "budgets": budgets}
        st.download_button("Download JSON", data=json.dumps(scenario, indent=2), file_name="budget_scenario.json", mime="application/json")
    st.write("You can upload your own CSV or change months to see how the budget compares to historical actuals.")

st.markdown("---")
st.caption("CSV format: Date, Category, Type (Income/Expense), Amount, Notes. Categories are fixed by default but CSV with other categories will be accepted and shown as extra rows.")
