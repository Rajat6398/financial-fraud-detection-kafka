
import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st

from src.config import DB_PATH
from src.database import initialize_database


# ---------- PAGE CONFIG ----------
st.set_page_config(
    page_title="Financial Fraud Detection",
    page_icon="💳",
    layout="wide"
)


# ---------- DATABASE INITIALIZATION ----------
initialize_database()


# ---------- LOAD CLOUD SEED DATA ----------
def load_seed_data():

    seed_file = DB_PATH.parent / "cloud_seed.csv"

    if not seed_file.exists():
        return

    try:
        seed_df = pd.read_csv(seed_file)

        required_columns = [
            "transaction_id",
            "transaction_type",
            "amount",
            "hour",
            "fraud_probability",
            "predicted_fraud",
            "created_at"
        ]

        if not all(col in seed_df.columns for col in required_columns):
            st.error("Cloud seed CSV has missing columns.")
            return

        seed_df = seed_df[required_columns].copy()

        seed_df = seed_df.dropna(
            subset=required_columns
        )

        with sqlite3.connect(DB_PATH) as conn:

            conn.executemany(
                """
                INSERT OR IGNORE INTO transaction_predictions
                (
                    transaction_id,
                    transaction_type,
                    amount,
                    hour,
                    fraud_probability,
                    predicted_fraud,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                seed_df.itertuples(index=False, name=None)
            )

    except Exception as e:
        st.error(f"Seed data loading error: {e}")


load_seed_data()


# ---------- CUSTOM CSS ----------
st.markdown("""
<style>
.stApp {
    background-color: #0e1117;
    color: white;
}

[data-testid="stMetric"] {
    background: #1c2333;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #30363d;
}

h1, h2, h3 {
    color: #ffffff;
}
</style>
""", unsafe_allow_html=True)


# ---------- DATABASE ----------
@st.cache_data(ttl=3)
def load_data():

    try:
        with sqlite3.connect(DB_PATH) as conn:

            df = pd.read_sql_query(
                """
                SELECT
                    transaction_id,
                    transaction_type,
                    amount,
                    hour,
                    fraud_probability,
                    predicted_fraud,
                    created_at
                FROM transaction_predictions
                ORDER BY created_at DESC
                """,
                conn
            )

        return df

    except (sqlite3.Error, pd.errors.DatabaseError, ValueError) as e:
        st.error(f"Database error: {e}")
        return pd.DataFrame()


# ---------- DASHBOARD ----------
@st.fragment(run_every=3)
def render_dashboard():

    st.title("💳 Financial Fraud Detection Dashboard")

    st.caption(
        "Real-time Kafka + Machine Learning Transaction Monitoring"
    )

    if st.button("🔄 Refresh Dashboard"):
        st.cache_data.clear()
        st.rerun()

    df = load_data()

    if df.empty:
        st.info("No transactions available.")
        return

    # ---------- DATA VALIDATION ----------
    df["predicted_fraud"] = pd.to_numeric(
        df["predicted_fraud"],
        errors="coerce"
    )

    df["amount"] = pd.to_numeric(
        df["amount"],
        errors="coerce"
    )

    df["fraud_probability"] = pd.to_numeric(
        df["fraud_probability"],
        errors="coerce"
    )

    invalid_rows = (
        df["transaction_id"].isna()
        | df["amount"].isna()
        | df["fraud_probability"].isna()
        | ~df["predicted_fraud"].isin([0, 1])
        | ~df["fraud_probability"].between(0, 1)
    )

    invalid_count = int(invalid_rows.sum())

    if invalid_count:
        st.warning(
            f"{invalid_count} invalid records excluded."
        )

    df = df.loc[~invalid_rows].copy()

    if df.empty:
        st.warning("No valid transactions available.")
        return

    df["predicted_fraud"] = (
        df["predicted_fraud"].astype(int)
    )

    df["Status"] = df["predicted_fraud"].map({
        1: "Fraud",
        0: "Legitimate"
    })

    # ---------- KPI CALCULATIONS ----------
    total = len(df)

    fraud = int(
        (df["predicted_fraud"] == 1).sum()
    )

    legitimate = total - fraud

    fraud_rate = (
        fraud / total * 100
    ) if total else 0

    # ---------- KPI CARDS ----------
    st.subheader("📊 Transaction Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Transactions", f"{total:,}")
    c2.metric("Fraud Detected", f"{fraud:,}")
    c3.metric("Legitimate", f"{legitimate:,}")
    c4.metric("Fraud Rate", f"{fraud_rate:.2f}%")

    st.divider()

    # ---------- CHARTS ----------
    left, right = st.columns(2)

    with left:

        st.subheader("Fraud vs Legitimate")

        pie_data = pd.DataFrame({
            "Status": ["Fraud", "Legitimate"],
            "Count": [fraud, legitimate]
        })

        fig = px.pie(
            pie_data,
            names="Status",
            values="Count",
            hole=0.55,
            color="Status",
            color_discrete_map={
                "Fraud": "#ff4b4b",
                "Legitimate": "#00cc96"
            }
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0e1117",
            plot_bgcolor="#0e1117"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:

        st.subheader("Transaction Amount Analysis")

        amount_data = (
            df.groupby("Status", as_index=False)["amount"]
            .sum()
        )

        fig2 = px.bar(
            amount_data,
            x="Status",
            y="amount",
            color="Status",
            color_discrete_map={
                "Fraud": "#ff4b4b",
                "Legitimate": "#00cc96"
            },
            labels={"amount": "Total Amount"}
        )

        fig2.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0e1117",
            plot_bgcolor="#0e1117"
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )

    # ---------- FRAUD PROBABILITY ----------
    st.subheader("🎯 Fraud Probability Distribution")

    fig3 = px.histogram(
        df,
        x="fraud_probability",
        color="Status",
        nbins=20,
        barmode="overlay",
        color_discrete_map={
            "Fraud": "#ff4b4b",
            "Legitimate": "#00cc96"
        }
    )

    fig3.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0e1117",
        plot_bgcolor="#0e1117",
        xaxis_title="Fraud Probability",
        yaxis_title="Transactions"
    )

    st.plotly_chart(
        fig3,
        use_container_width=True
    )

    # ---------- HIGH RISK ALERTS ----------
    st.subheader("🚨 High Risk Transactions")

    high_risk = df[
        df["fraud_probability"] >= 0.70
    ]

    if not high_risk.empty:

        st.dataframe(
            high_risk[
                [
                    "transaction_id",
                    "amount",
                    "fraud_probability",
                    "Status",
                    "created_at"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

    else:

        st.success(
            "No transactions with fraud probability >= 70%."
        )

    # ---------- TRANSACTION HISTORY ----------
    st.subheader("📋 Transaction History")

    col1, col2 = st.columns(2)

    with col1:

        status_filter = st.selectbox(
            "Filter by Status",
            ["All", "Fraud", "Legitimate"]
        )

    with col2:

        search = st.text_input(
            "Search Transaction ID"
        )

    filtered = df.copy()

    if status_filter != "All":

        filtered = filtered[
            filtered["Status"] == status_filter
        ]

    if search:

        filtered = filtered[
            filtered["transaction_id"]
            .astype(str)
            .str.contains(
                search,
                case=False,
                na=False
            )
        ]

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Showing {len(filtered)} of {total} transactions."
    )


render_dashboard()
