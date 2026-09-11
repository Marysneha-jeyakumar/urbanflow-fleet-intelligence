import pandas as pd
import plotly.express as px
import streamlit as st
from pathlib import Path
from utils.data_loader import (
    load_current_zone_status,
    load_repositioning_recommendations,
)

from utils.ui import (
    apply_global_style,
    render_sidebar,
    render_footer,
)

# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Driver Repositioning | UrbanFlow",
    page_icon="📍",
    layout="wide",
)
DASHBOARD_DIR = Path(__file__).resolve().parents[1]

st.logo(
    DASHBOARD_DIR / "assets" / "urbanflow_logo.svg",
    size="large",
)
apply_global_style()
# ============================================================
# STYLING
# ============================================================

st.markdown(
    """
    <style>

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 3rem;
        max-width: 1500px;
    }

    .page-title {
        font-size: 2.1rem;
        font-weight: 750;
        margin-bottom: 0.2rem;
    }

    .page-subtitle {
        color: #64748B;
        margin-bottom: 1.5rem;
    }

    .recommend-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 6px solid #2563EB;
        border-radius: 14px;
        padding: 22px;
        margin-top: 12px;
        margin-bottom: 18px;
    }

    .stay-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 6px solid #16A34A;
        border-radius: 14px;
        padding: 22px;
        margin-top: 12px;
    }

    .warning-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 6px solid #F59E0B;
        border-radius: 14px;
        padding: 22px;
        margin-top: 12px;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# STATUS INFORMATION
# ============================================================

STATUS_ICONS = {
    "Critical Demand": "🔴",
    "High Demand": "🟠",
    "Balanced": "🟢",
    "Oversupplied": "🔵",
    "Low Opportunity": "⚪",
}


# ============================================================
# LOAD DATA
# ============================================================

zone_status = load_current_zone_status()

recommendations = (
    load_repositioning_recommendations()
)


# ============================================================
# HEADER
# ============================================================

st.markdown(
    '<div class="page-title">'
    '📍 Driver Repositioning'
    '</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="page-subtitle">
    Identify the best reachable passenger-demand opportunity
    after a driver completes a trip.
    </div>
    """,
    unsafe_allow_html=True,
)


decision_timestamp = (
    zone_status[
        "decision_timestamp"
    ].max()
)

st.info(
    f"Operational decision hour: "
    f"{decision_timestamp:%Y-%m-%d %H:%M}"
)

render_sidebar(
    decision_timestamp
)
# ============================================================
# DRIVER / CURRENT ZONE SELECTION
# ============================================================

st.markdown(
    "### Driver's Current / Drop-off Zone"
)

zone_options = sorted(
    zone_status[
        "zone_name"
    ]
    .dropna()
    .unique()
    .tolist()
)

selected_zone = st.selectbox(
    "Select the zone where the driver completed the trip",
    options=zone_options,
)


current = (
    zone_status[
        zone_status[
            "zone_name"
        ] == selected_zone
    ]
    .iloc[0]
)


current_status = (
    current[
        "fleet_status"
    ]
)

current_icon = (
    STATUS_ICONS.get(
        current_status,
        "⚪"
    )
)


# ============================================================
# CURRENT ZONE SUMMARY
# ============================================================

st.markdown(
    f"## {current_icon} {selected_zone}"
)

c1, c2, c3, c4 = st.columns(4)


with c1:

    st.metric(
        "Current Status",
        current_status,
    )


with c2:

    st.metric(
        "Predicted Demand",
        int(
            current[
                "predicted_demand"
            ]
        ),
    )


with c3:

    st.metric(
        "Supply Proxy",
        int(
            current[
                "supply_proxy"
            ]
        ),
    )


with c4:

    gap = int(
        current[
            "demand_pressure_gap"
        ]
    )

    st.metric(
        "Demand Pressure Gap",
        (
            f"+{gap}"
            if gap > 0
            else str(gap)
        ),
    )


st.caption(
    f"Borough: {current['borough_name']}  |  "
    f"Mobility pattern: {current['mobility_cluster']}"
)


st.divider()


# ============================================================
# DECIDE WHETHER REPOSITIONING IS NEEDED
# ============================================================

if current_status == "Critical Demand":

    st.markdown(
        "### Recommended Driver Action"
    )

    st.markdown(
        f"""
        <div class="stay-card">

        <h2>✅ Stay Available in {selected_zone}</h2>

        <p>
        This zone currently has very strong predicted
        passenger-demand pressure.
        </p>

        <p>
        <strong>Recommended action:</strong>
        Remain available in the current area rather than
        performing an unnecessary empty repositioning trip.
        </p>

        </div>
        """,
        unsafe_allow_html=True,
    )


elif current_status == "High Demand":

    st.markdown(
        "### Recommended Driver Action"
    )

    st.markdown(
        f"""
        <div class="stay-card">

        <h2>✅ Stay Available in {selected_zone}</h2>

        <p>
        Passenger demand is currently expected to exceed
        the estimated fleet-supply proxy.
        </p>

        <p>
        <strong>Recommended action:</strong>
        Remain available and wait for the next passenger.
        </p>

        </div>
        """,
        unsafe_allow_html=True,
    )


elif current_status == "Balanced":

    st.markdown(
        "### Recommended Driver Action"
    )

    st.markdown(
        f"""
        <div class="stay-card">

        <h2>🟢 Maintain Position</h2>

        <p>
        Demand and the estimated fleet-supply proxy are
        reasonably aligned in {selected_zone}.
        </p>

        <p>
        No immediate repositioning is required.
        </p>

        </div>
        """,
        unsafe_allow_html=True,
    )


else:

    # ========================================================
    # GET RECOMMENDATIONS
    # ========================================================

    zone_recommendations = (
        recommendations[
            recommendations[
                "current_zone"
            ] == selected_zone
        ]
        .sort_values(
            "final_recommendation_rank"
        )
        .copy()
    )


    st.markdown(
        "### Repositioning Recommended"
    )

    if zone_recommendations.empty:

        st.markdown(
            """
            <div class="warning-card">

            <h3>⚠️ No strong reachable opportunity found</h3>

            <p>
            No high-demand destination currently satisfies
            the repositioning conditions.
            </p>

            <p>
            Remain available and re-evaluate shortly.
            </p>

            </div>
            """,
            unsafe_allow_html=True,
        )

    else:

        # ====================================================
        # BEST RECOMMENDATION
        # ====================================================

        best = (
            zone_recommendations
            .iloc[0]
        )

        st.markdown(
            f"""
            <div class="recommend-card">

            <h2>
            🎯 Best Opportunity:
            {best['recommended_zone']}
            </h2>

            <p>
            <strong>Target status:</strong>
            {STATUS_ICONS.get(
                best['recommended_status'],
                ''
            )}
            {best['recommended_status']}
            </p>

            <p>
            <strong>Predicted passenger demand:</strong>
            {int(best['target_predicted_demand'])}
            pickups
            </p>

            <p>
            <strong>Estimated supply proxy:</strong>
            {int(best['target_supply_proxy'])}
            </p>

            <p>
            <strong>Demand-pressure gap:</strong>
            +{int(best['target_demand_gap'])}
            </p>

            <p>
            <strong>Estimated repositioning time:</strong>
            {best['estimated_eta_minutes']:.1f} minutes
            </p>

            <p>
            <strong>Opportunity score:</strong>
            {best['reposition_score']:.2f}
            </p>

            <p>
            <strong>Reason:</strong>
            {best['reason']}
            </p>

            </div>
            """,
            unsafe_allow_html=True,
        )


        # ====================================================
        # TOP 3 RECOMMENDATIONS
        # ====================================================

        st.markdown(
            "### Top Repositioning Options"
        )


        r1, r2, r3 = st.columns(3)

        recommendation_columns = [
            r1,
            r2,
            r3,
        ]


        for column, (_, row) in zip(
            recommendation_columns,
            zone_recommendations.iterrows(),
        ):

            with column:

                rank = int(
                    row[
                        "final_recommendation_rank"
                    ]
                )

                if rank == 1:
                    medal = "🥇"
                elif rank == 2:
                    medal = "🥈"
                else:
                    medal = "🥉"


                st.markdown(
                    f"### {medal} "
                    f"{row['recommended_zone']}"
                )

                st.write(
                    f"**Status:** "
                    f"{STATUS_ICONS.get(row['recommended_status'], '')} "
                    f"{row['recommended_status']}"
                )

                st.write(
                    f"**Demand:** "
                    f"{int(row['target_predicted_demand'])}"
                )

                st.write(
                    f"**Supply Proxy:** "
                    f"{int(row['target_supply_proxy'])}"
                )

                st.write(
                    f"**Pressure Gap:** "
                    f"+{int(row['target_demand_gap'])}"
                )

                st.write(
                    f"**ETA:** "
                    f"{row['estimated_eta_minutes']:.1f} min"
                )

                st.write(
                    f"**Score:** "
                    f"{row['reposition_score']:.2f}"
                )


        # ====================================================
        # SCORE COMPARISON CHART
        # ====================================================

        st.divider()

        st.markdown(
            "### Opportunity Comparison"
        )


        chart_data = (
            zone_recommendations[
                [
                    "recommended_zone",
                    "reposition_score",
                    "estimated_eta_minutes",
                    "target_demand_gap",
                    "recommended_status",
                ]
            ]
            .copy()
        )


        fig_score = px.bar(
            chart_data,
            x="reposition_score",
            y="recommended_zone",
            orientation="h",
            color="recommended_status",
            text="reposition_score",
            color_discrete_map={
                "Critical Demand":
                    "#DC2626",
                "High Demand":
                    "#F59E0B",
            },
            labels={
                "reposition_score":
                    "Repositioning Opportunity Score",
                "recommended_zone":
                    "Destination",
                "recommended_status":
                    "Fleet Status",
            },
            hover_data={
                "estimated_eta_minutes": True,
                "target_demand_gap": True,
            },
        )


        fig_score.update_layout(
            height=340,
            showlegend=True,
            margin=dict(
                l=20,
                r=20,
                t=20,
                b=20,
            ),
        )


        fig_score.update_traces(
            texttemplate="%{text:.2f}",
            textposition="outside",
        )


        st.plotly_chart(
            fig_score,
            use_container_width=True,
        )


        # ====================================================
        # RECOMMENDATION TABLE
        # ====================================================

        st.markdown(
            "### Recommendation Details"
        )


        recommendation_table = (
            zone_recommendations[
                [
                    "final_recommendation_rank",
                    "recommended_zone",
                    "recommended_borough",
                    "recommended_status",
                    "target_predicted_demand",
                    "target_supply_proxy",
                    "target_demand_gap",
                    "estimated_eta_minutes",
                    "reposition_score",
                ]
            ]
            .copy()
        )


        recommendation_table.columns = [
            "Rank",
            "Recommended Zone",
            "Borough",
            "Status",
            "Demand",
            "Supply Proxy",
            "Pressure Gap",
            "ETA (min)",
            "Score",
        ]


        st.dataframe(
            recommendation_table,
            use_container_width=True,
            hide_index=True,
        )


        # ====================================================
        # DRIVER APP PREVIEW
        # ====================================================

        st.divider()

        st.markdown(
            "### Driver Guidance Preview"
        )


        d1, d2 = st.columns(
            [0.8, 1.2]
        )


        with d1:

            st.markdown(
                f"""
                <div class="recommend-card">

                <h3>🚕 Trip Completed</h3>

                <p>
                <strong>Current area:</strong><br>
                {selected_zone}
                </p>

                <p>
                <strong>Current status:</strong><br>
                {current_icon}
                {current_status}
                </p>

                </div>
                """,
                unsafe_allow_html=True,
            )


        with d2:

            st.markdown(
                f"""
                <div class="recommend-card">

                <h3>📍 Recommended Area</h3>

                <h2>
                {best['recommended_zone']}
                </h2>

                <p>
                {STATUS_ICONS.get(
                    best['recommended_status'],
                    ''
                )}
                {best['recommended_status']}
                </p>

                <p>
                Estimated travel:
                <strong>
                {best['estimated_eta_minutes']:.1f} minutes
                </strong>
                </p>

                <p>
                Passenger opportunity:
                <strong>High</strong>
                </p>

                <p>
                Recommendation is advisory.
                </p>

                </div>
                """,
                unsafe_allow_html=True,
            )

st.divider()

st.markdown(
    "### Management → Driver Operational Flow"
)

st.markdown(
    """
    **1. Passenger trip completes**

    ↓

    **2. Driver's drop-off zone is identified**

    ↓

    **3. Fleet Balance Engine checks local opportunity**

    ↓

    **4. If the zone is oversupplied or low opportunity,
    reachable high-demand destinations are evaluated**

    ↓

    **5. ETA-based Repositioning Score ranks the options**

    ↓

    **6. Management or the driver receives the Top 3
    advisory recommendations**

    ↓

    **7. Driver may follow the recommended opportunity**
    """
)
# ============================================================
# HOW THE SCORE WORKS
# ============================================================

st.divider()

with st.expander(
    "How is the repositioning recommendation calculated?"
):

    st.markdown(
        """
        The system first identifies destinations with
        **Critical Demand** or **High Demand**.

        Destinations estimated to require more than
        **30 minutes** of repositioning travel are removed.

        The remaining destinations are ranked using:

        **Repositioning Score =
        Positive Demand Pressure Gap / Estimated ETA**

        A higher score indicates a stronger passenger-demand
        opportunity relative to the time required to reach it.

        A minimum ETA floor of 5 minutes is used when
        calculating the score to prevent extremely short
        predicted travel times from dominating the ranking.
        """
    )

with st.expander(
    "How reliable are these recommendations?"
):

    st.markdown(
        """
        The ETA-based repositioning logic was evaluated
        across **112 historical decision hours** covering
        late-night, morning, evening and night periods.

        **2,430 historical recommendations** were evaluated.

        In **98.19%** of tested recommendations, the
        suggested destination subsequently showed stronger
        observed passenger-demand pressure than the driver's
        current zone.

        This does not mean that 98.19% of drivers are
        guaranteed to receive a passenger. It measures
        whether the recommended destination represented a
        stronger observed demand opportunity.
        """
    )
# ============================================================
# LIMITATION
# ============================================================

st.caption(
    "Repositioning ETA is estimated using the existing "
    "historical ETA modal. A production system could replace "
    "this with live routing, traffic and driver GPS data."
)

render_footer()