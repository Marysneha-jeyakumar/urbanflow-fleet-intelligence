import streamlit as st
from pathlib import Path
from utils.data_loader import (
    load_current_zone_status,
    load_executive_kpis,
    load_management_situation,
)


st.set_page_config(
    page_title="UrbanFlow Fleet Intelligence",
    page_icon="🚕",
    layout="wide",
    initial_sidebar_state="expanded",
)

DASHBOARD_DIR = Path(__file__).resolve().parent

st.logo(
    DASHBOARD_DIR / "assets" / "urbanflow_logo.svg",
    size="large",
)
# -------------------------------------------------
# Basic styling
# -------------------------------------------------

st.markdown(
    """
    <style>

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1450px;
    }

    .main-title {
        font-size: 2.2rem;
        font-weight: 700;
        margin-bottom: 0.2rem;
    }

    .subtitle {
        color: #64748B;
        font-size: 1rem;
        margin-bottom: 2rem;
    }

    .info-card {
        background: white;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 18px;
        margin-bottom: 14px;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# -------------------------------------------------
# Load data
# -------------------------------------------------

zone_status = load_current_zone_status()
executive_kpis = load_executive_kpis()
management_situation = load_management_situation()


# -------------------------------------------------
# Header
# -------------------------------------------------

st.markdown(
    '<div class="main-title">'
    '🚕 UrbanFlow Fleet Intelligence'
    '</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="subtitle">'
    'Smart Fleet Rebalancing & Driver '
    'Repositioning Decision Support System'
    '</div>',
    unsafe_allow_html=True,
)


# -------------------------------------------------
# System overview
# -------------------------------------------------

st.markdown("## Fleet Intelligence Platform")

st.write(
    """
    UrbanFlow helps taxi operations managers identify
    passenger-demand pressure, possible fleet imbalance,
    and driver repositioning opportunities.

    The platform combines passenger-demand forecasting,
    estimated fleet-supply signals, mobility analytics,
    and ETA-based repositioning recommendations.
    """
)


# -------------------------------------------------
# Decision time
# -------------------------------------------------

decision_time = (
    zone_status["decision_timestamp"].max()
)

st.info(
    f"Operational decision time: "
    f"{decision_time:%Y-%m-%d %H:%M}"
)


# -------------------------------------------------
# Current priority situation
# -------------------------------------------------

if not management_situation.empty:

    situation = management_situation.iloc[0]

    st.markdown("## Current Operational Priority")

    st.markdown(
        f"""
        <div class="info-card">

        <h3>{situation['priority_zone']}</h3>

        <p>
        <strong>Status:</strong>
        {situation['fleet_status']}
        </p>

        <p>
        <strong>Predicted demand:</strong>
        {int(situation['predicted_demand'])}
        pickups
        </p>

        <p>
        <strong>Estimated supply proxy:</strong>
        {int(situation['supply_proxy'])}
        </p>

        <p>
        <strong>Demand pressure gap:</strong>
        +{int(situation['demand_pressure_gap'])}
        </p>

        <p>
        {situation['message']}
        </p>

        </div>
        """,
        unsafe_allow_html=True,
    )


# -------------------------------------------------
# Navigation explanation
# -------------------------------------------------

st.markdown("## Dashboard Modules")

col1, col2, col3 = st.columns(3)

with col1:

    st.markdown(
        """
        ### 📊 Executive Overview

        Monitor major KPIs, demand pressure,
        fleet balance and operational priorities.
        """
    )

    st.markdown(
        """
        ### 🚕 Fleet Balance

        Identify Critical Demand, High Demand,
        Balanced, Oversupplied and Low Opportunity
        zones.
        """
    )


with col2:

    st.markdown(
        """
        ### 📍 Driver Repositioning

        Find the best reachable destination for
        drivers finishing trips in low-opportunity
        areas.
        """
    )

    st.markdown(
        """
        ### 📈 Demand Forecast

        Explore passenger-demand forecasts for
        the next 1–72 hours across 50 taxi zones.
        """
    )


with col3:

    st.markdown(
        """
        ### 🔄 Mobility Insights

        Explore hotspots, OD movement patterns
        and daytime/night mobility clusters.
        """
    )

    st.markdown(
        """
        ### ✅ Validation

        Repositioning recommendations achieved
        strong historical support across multiple
        operating periods.
        """
    )
st.divider()

st.markdown(
    "## How UrbanFlow Supports Operations"
)

w1, w2, w3, w4 = st.columns(4)

with w1:

    st.markdown(
        """
        ### 1️⃣ Forecast

        Predict passenger pickup demand
        across 50 zones.
        """
    )

with w2:

    st.markdown(
        """
        ### 2️⃣ Detect

        Compare demand with the estimated
        fleet-supply proxy.
        """
    )

with w3:

    st.markdown(
        """
        ### 3️⃣ Recommend

        Identify reachable high-demand
        repositioning opportunities.
        """
    )

with w4:

    st.markdown(
        """
        ### 4️⃣ Act

        Management guides available drivers
        toward stronger opportunities.
        """
    )

st.divider()

st.markdown(
    "## Expected Business Value"
)

b1, b2, b3, b4 = st.columns(4)

with b1:

    st.markdown(
        """
        ### ⛽ Efficiency

        Reduce unnecessary empty searching
        and potential fuel waste.
        """
    )

with b2:

    st.markdown(
        """
        ### 🚕 Utilization

        Position available taxis where
        passenger opportunity is stronger.
        """
    )

with b3:

    st.markdown(
        """
        ### 👥 Passenger Coverage

        Improve fleet presence around
        forecast demand pressure.
        """
    )

with b4:

    st.markdown(
        """
        ### 💰 Opportunity

        Improve the chance of capturing
        passenger demand and trip revenue.
        """
    )
# -------------------------------------------------
# Footer / prototype note
# -------------------------------------------------

st.divider()

st.caption(
    "Competition prototype — estimated fleet supply "
    "is based on recent trip drop-offs and does not "
    "represent live driver availability."
)

