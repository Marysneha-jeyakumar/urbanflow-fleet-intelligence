import pandas as pd
import plotly.express as px
import streamlit as st
from pathlib import Path

from utils.data_loader import (
    load_current_zone_status,
    load_management_situation,
    load_validation_metrics,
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
    page_title="Executive Overview | UrbanFlow",
    page_icon="📊",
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
        margin-bottom: 1.6rem;
    }

    .priority-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 6px solid #DC2626;
        border-radius: 14px;
        padding: 20px 24px;
        margin-bottom: 1rem;
    }

    .section-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 18px;
    }

    .small-muted {
        color: #64748B;
        font-size: 0.9rem;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# LOAD DATA
# ============================================================

zone_status = load_current_zone_status()

management_situation = (
    load_management_situation()
)

validation_metrics = (
    load_validation_metrics()
)


# ============================================================
# HEADER
# ============================================================

st.markdown(
    '<div class="page-title">'
    '📊 Executive Overview'
    '</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="page-subtitle">
   Operational decision-support summary of passenger demand,
    estimated fleet supply and repositioning pressure.
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# DECISION TIME
# ============================================================

decision_timestamp = (
    zone_status[
        "decision_timestamp"
    ].max()
)

supply_timestamp = (
    zone_status[
        "supply_source_timestamp"
    ].max()
)

st.info(
    f"Decision hour: "
    f"{decision_timestamp:%Y-%m-%d %H:%M}"
    f"  |  "
    f"Supply proxy based on drop-offs from: "
    f"{supply_timestamp:%Y-%m-%d %H:%M}"
)
render_sidebar(
    decision_timestamp
)

# ============================================================
# KPI CALCULATIONS
# ============================================================

critical_count = (
    zone_status[
        "fleet_status"
    ]
    .eq("Critical Demand")
    .sum()
)

high_count = (
    zone_status[
        "fleet_status"
    ]
    .eq("High Demand")
    .sum()
)

balanced_count = (
    zone_status[
        "fleet_status"
    ]
    .eq("Balanced")
    .sum()
)

oversupply_count = (
    zone_status[
        "fleet_status"
    ]
    .eq("Oversupplied")
    .sum()
)

low_count = (
    zone_status[
        "fleet_status"
    ]
    .eq("Low Opportunity")
    .sum()
)

total_demand = int(
    zone_status[
        "predicted_demand"
    ].sum()
)

highest_priority = (
    zone_status
    .sort_values(
        "demand_pressure_gap",
        ascending=False
    )
    .iloc[0]
)


# ============================================================
# KPI CARDS
# ============================================================

st.markdown("### Current Fleet Situation")

k1, k2, k3, k4, k5 = st.columns(5)

with k1:

    st.metric(
        "🔴 Critical Zones",
        int(critical_count),
        help=(
            "Zones where predicted passenger demand "
            "greatly exceeds the estimated supply proxy."
        ),
    )


with k2:

    st.metric(
        "🟠 High Demand",
        int(high_count),
        help=(
            "Zones where additional available taxis "
            "may be useful."
        ),
    )


with k3:

    st.metric(
        "🔵 Oversupplied",
        int(oversupply_count),
        help=(
            "Zones where the estimated supply proxy "
            "is greater than upcoming demand."
        ),
    )


with k4:

    st.metric(
        "🚕 Next-Hour Demand",
        f"{total_demand:,}",
        help=(
            "Total predicted pickups across "
            "the 50 monitored zones."
        ),
    )


with k5:

    st.metric(
        "🎯 Priority Zone",
        highest_priority[
            "zone_name"
        ],
        help=(
            "Zone with the largest predicted "
            "demand-pressure gap."
        ),
    )


st.divider()


# ============================================================
# CURRENT PRIORITY SITUATION
# ============================================================

st.markdown("### Current Operational Priority")

if not management_situation.empty:

    priority = (
        management_situation.iloc[0]
    )

    st.markdown(
        f"""
        <div class="priority-card">

        <h2>
        {priority['priority_zone']}
        </h2>

        <p>
        <strong>Status:</strong>
        🔴 {priority['fleet_status']}
        </p>

        <p>
        <strong>Predicted next-hour demand:</strong>
        {int(priority['predicted_demand'])} pickups
        </p>

        <p>
        <strong>Estimated fleet supply proxy:</strong>
        {int(priority['supply_proxy'])}
        </p>

        <p>
        <strong>Demand-pressure gap:</strong>
        +{int(priority['demand_pressure_gap'])}
        </p>

        <p>
        <strong>Management interpretation:</strong>
        This zone currently shows the largest predicted
        passenger-demand pressure among the monitored zones.
        Available nearby drivers should be considered for
        repositioning toward this area.
        </p>

        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# STATUS DISTRIBUTION + PRIORITY TABLE
# ============================================================

left, right = st.columns(
    [0.9, 1.4]
)


# ------------------------------------------------------------
# LEFT: STATUS DISTRIBUTION
# ------------------------------------------------------------

with left:

    st.markdown(
        "### Fleet Status Distribution"
    )

    status_order = [
        "Critical Demand",
        "High Demand",
        "Balanced",
        "Oversupplied",
        "Low Opportunity",
    ]

    status_counts = (
        zone_status[
            "fleet_status"
        ]
        .value_counts()
        .reindex(
            status_order,
            fill_value=0
        )
        .reset_index()
    )

    status_counts.columns = [
        "Fleet Status",
        "Zones",
    ]

    status_colors = {
        "Critical Demand": "#DC2626",
        "High Demand": "#F59E0B",
        "Balanced": "#16A34A",
        "Oversupplied": "#2563EB",
        "Low Opportunity": "#94A3B8",
    }

    fig_status = px.bar(
        status_counts,
        x="Zones",
        y="Fleet Status",
        orientation="h",
        color="Fleet Status",
        color_discrete_map=
            status_colors,
        text="Zones",
    )

    fig_status.update_layout(
        showlegend=False,
        height=380,
        margin=dict(
            l=0,
            r=20,
            t=20,
            b=20,
        ),
        xaxis_title=(
            "Number of Zones"
        ),
        yaxis_title=None,
    )

    fig_status.update_traces(
        textposition="outside"
    )

    st.plotly_chart(
        fig_status,
        use_container_width=True,
    )


# ------------------------------------------------------------
# RIGHT: TOP PRIORITY ZONES
# ------------------------------------------------------------

with right:

    st.markdown(
        "### Highest Demand-Pressure Zones"
    )

    priority_table = (
        zone_status[
            [
                "zone_name",
                "borough_name",
                "predicted_demand",
                "supply_proxy",
                "demand_pressure_gap",
                "demand_supply_ratio",
                "fleet_status",
            ]
        ]
        .sort_values(
            "demand_pressure_gap",
            ascending=False
        )
        .head(10)
        .copy()
    )

    priority_table.columns = [
        "Zone",
        "Borough",
        "Demand",
        "Supply Proxy",
        "Pressure Gap",
        "Ratio",
        "Status",
    ]

    st.dataframe(
        priority_table,
        use_container_width=True,
        hide_index=True,
        height=390,
    )


st.divider()


# ============================================================
# MANAGEMENT ACTION SUMMARY
# ============================================================

st.markdown(
    "### Recommended Management Actions"
)

action_summary = (
    zone_status[
        [
            "fleet_status",
            "management_action",
        ]
    ]
    .drop_duplicates()
)

action_columns = st.columns(5)

status_icons = {
    "Critical Demand": "🔴",
    "High Demand": "🟠",
    "Balanced": "🟢",
    "Oversupplied": "🔵",
    "Low Opportunity": "⚪",
}

for column, status in zip(
    action_columns,
    [
        "Critical Demand",
        "High Demand",
        "Balanced",
        "Oversupplied",
        "Low Opportunity",
    ],
):

    row = action_summary[
        action_summary[
            "fleet_status"
        ] == status
    ]

    with column:

        if not row.empty:

            action = (
                row.iloc[0][
                    "management_action"
                ]
            )

            st.markdown(
                f"""
                **{status_icons[status]} {status}**

                {action}
                """
            )


st.divider()


# ============================================================
# OPERATIONAL COUNTS
# ============================================================

st.markdown(
    "### Fleet Coverage Summary"
)

c1, c2, c3 = st.columns(3)

with c1:

    need_more_supply = (
        critical_count
        +
        high_count
    )

    st.metric(
        "Zones Needing More Coverage",
        int(need_more_supply),
    )


with c2:

    potential_reposition = (
        oversupply_count
        +
        low_count
    )

    st.metric(
        "Potential Reposition Origins",
        int(potential_reposition),
    )


with c3:

    st.metric(
        "Balanced Zones",
        int(balanced_count),
    )


# ============================================================
# VALIDATION PANEL
# ============================================================

st.divider()

st.markdown(
    "### Decision Engine Validation"
)

validation_dict = dict(
    zip(
        validation_metrics[
            "metric"
        ],
        validation_metrics[
            "value"
        ],
    )
)

v1, v2, v3 = st.columns(3)

with v1:

    forecast_r2 = (
        validation_dict.get(
            "Demand Forecast 72h R²",
            "N/A"
        )
    )

    st.metric(
        "72h Demand Forecast R²",
        forecast_r2,
    )


with v2:

    support_rate = (
        validation_dict.get(
            "Recommendation Support Rate (%)",
            "N/A"
        )
    )

    if support_rate != "N/A":

        support_rate = (
            f"{float(support_rate):.2f}%"
        )

    st.metric(
        "Recommendation Support",
        support_rate,
    )


with v3:

    tested = (
        validation_dict.get(
            "Historical Recommendations Tested",
            "N/A"
        )
    )

    if tested != "N/A":

        tested = int(
            float(tested)
        )

    st.metric(
        "Historical Recommendations Tested",
        tested,
    )


st.caption(
    "Recommendation support means that the "
    "suggested destination subsequently showed "
    "stronger observed passenger-demand pressure "
    "than the driver's current zone."
)


# ============================================================
# PROTOTYPE DISCLAIMER
# ============================================================

st.divider()

st.caption(
    "Estimated fleet supply is derived from recent "
    "trip drop-offs and is a decision-support proxy, "
    "not a live count of available taxis."
)
render_footer()