import pandas as pd
import plotly.express as px
import streamlit as st
from pathlib import Path
from utils.data_loader import (
    load_current_zone_status,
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
    page_title="Fleet Balance | UrbanFlow",
    page_icon="🚕",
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

    .zone-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 20px 24px;
        margin-top: 10px;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# COLORS
# ============================================================

STATUS_COLORS = {
    "Critical Demand": "#DC2626",
    "High Demand": "#F59E0B",
    "Balanced": "#16A34A",
    "Oversupplied": "#2563EB",
    "Low Opportunity": "#94A3B8",
}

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


# ============================================================
# HEADER
# ============================================================

st.markdown(
    '<div class="page-title">'
    '🚕 Fleet Balance Monitor'
    '</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="page-subtitle">
    Compare predicted passenger demand with the estimated
    fleet-supply proxy across the 50 monitored taxi zones.
    </div>
    """,
    unsafe_allow_html=True,
)


decision_timestamp = (
    zone_status["decision_timestamp"].max()
)

render_sidebar(
    decision_timestamp
)

supply_timestamp = (
    zone_status["supply_source_timestamp"].max()
)

st.info(
    f"Decision hour: "
    f"{decision_timestamp:%Y-%m-%d %H:%M}"
    f"  |  "
    f"Supply proxy source hour: "
    f"{supply_timestamp:%Y-%m-%d %H:%M}"
)


# ============================================================
# FILTERS
# ============================================================

st.markdown("### Filters")

f1, f2, f3 = st.columns(3)


with f1:

    borough_options = sorted(
        zone_status[
            "borough_name"
        ]
        .dropna()
        .unique()
        .tolist()
    )

    selected_boroughs = st.multiselect(
        "Borough",
        options=borough_options,
        default=borough_options,
    )


with f2:

    status_options = [
        "Critical Demand",
        "High Demand",
        "Balanced",
        "Oversupplied",
        "Low Opportunity",
    ]

    selected_statuses = st.multiselect(
        "Fleet Status",
        options=status_options,
        default=status_options,
    )


with f3:

    cluster_options = sorted(
        zone_status[
            "mobility_cluster"
        ]
        .dropna()
        .unique()
        .tolist()
    )

    selected_clusters = st.multiselect(
        "Mobility Cluster",
        options=cluster_options,
        default=cluster_options,
    )


# ============================================================
# FILTER DATA
# ============================================================

filtered = zone_status[
    zone_status[
        "borough_name"
    ].isin(selected_boroughs)
    &
    zone_status[
        "fleet_status"
    ].isin(selected_statuses)
    &
    zone_status[
        "mobility_cluster"
    ].isin(selected_clusters)
].copy()


if filtered.empty:

    st.warning(
        "No zones match the selected filters."
    )

    st.stop()


# ============================================================
# FILTERED KPI SUMMARY
# ============================================================

st.markdown("### Selected Fleet Situation")

k1, k2, k3, k4 = st.columns(4)


with k1:

    st.metric(
        "Zones Selected",
        len(filtered),
    )


with k2:

    shortage_count = (
        filtered[
            "fleet_status"
        ]
        .isin(
            [
                "Critical Demand",
                "High Demand",
            ]
        )
        .sum()
    )

    st.metric(
        "Zones Needing Coverage",
        int(shortage_count),
    )


with k3:

    reposition_count = (
        filtered[
            "fleet_status"
        ]
        .isin(
            [
                "Oversupplied",
                "Low Opportunity",
            ]
        )
        .sum()
    )

    st.metric(
        "Potential Reposition Origins",
        int(reposition_count),
    )


with k4:

    filtered_demand = int(
        filtered[
            "predicted_demand"
        ].sum()
    )

    st.metric(
        "Predicted Pickups",
        f"{filtered_demand:,}",
    )


st.divider()


# ============================================================
# DEMAND VS SUPPLY
# ============================================================

st.markdown(
    "### Predicted Demand vs Estimated Supply Proxy"
)

st.caption(
    "Zones above the balance line have predicted "
    "demand greater than the estimated supply proxy."
)

fig_scatter = px.scatter(
    filtered,
    x="supply_proxy",
    y="predicted_demand",
    color="fleet_status",
    size="predicted_demand",
    hover_name="zone_name",
    hover_data={
        "borough_name": True,
        "demand_pressure_gap": True,
        "demand_supply_ratio": True,
        "mobility_cluster": True,
        "supply_proxy": True,
        "predicted_demand": True,
    },
    color_discrete_map=STATUS_COLORS,
    labels={
        "supply_proxy":
            "Estimated Supply Proxy",
        "predicted_demand":
            "Predicted Next-Hour Demand",
        "fleet_status":
            "Fleet Status",
    },
)


max_axis = max(
    filtered[
        "predicted_demand"
    ].max(),
    filtered[
        "supply_proxy"
    ].max(),
)

max_axis = float(max_axis) * 1.08


fig_scatter.add_shape(
    type="line",
    x0=0,
    y0=0,
    x1=max_axis,
    y1=max_axis,
    line=dict(
        color="#64748B",
        width=2,
        dash="dash",
    ),
)

fig_scatter.add_annotation(
    x=max_axis * 0.70,
    y=max_axis * 0.76,
    text="Demand > Supply Proxy",
    showarrow=False,
    font=dict(
        color="#64748B"
    ),
)

fig_scatter.update_layout(
    height=520,
    margin=dict(
        l=20,
        r=20,
        t=20,
        b=20,
    ),
    legend_title_text=None,
)

st.plotly_chart(
    fig_scatter,
    use_container_width=True,
)


# ============================================================
# PRESSURE GAP ANALYSIS
# ============================================================

st.divider()

st.markdown(
    "### Demand-Pressure Gap"
)

st.caption(
    "Positive values indicate stronger passenger-demand "
    "pressure. Negative values indicate possible excess "
    "fleet-supply pressure."
)


gap_view = (
    filtered[
        [
            "zone_name",
            "demand_pressure_gap",
            "fleet_status",
        ]
    ]
    .sort_values(
        "demand_pressure_gap",
        ascending=False
    )
    .copy()
)


# Keep chart readable
if len(gap_view) > 20:

    highest = gap_view.head(10)

    lowest = gap_view.tail(10)

    gap_view = pd.concat(
        [
            highest,
            lowest,
        ]
    )


gap_view = gap_view.sort_values(
    "demand_pressure_gap"
)


fig_gap = px.bar(
    gap_view,
    x="demand_pressure_gap",
    y="zone_name",
    orientation="h",
    color="fleet_status",
    color_discrete_map=STATUS_COLORS,
    labels={
        "demand_pressure_gap":
            "Demand Pressure Gap",
        "zone_name":
            "Zone",
        "fleet_status":
            "Fleet Status",
    },
)

fig_gap.add_vline(
    x=0,
    line_width=2,
    line_dash="dash",
    line_color="#64748B",
)

fig_gap.update_layout(
    height=620,
    showlegend=True,
    margin=dict(
        l=20,
        r=20,
        t=20,
        b=20,
    ),
)

st.plotly_chart(
    fig_gap,
    use_container_width=True,
)


# ============================================================
# ALL ZONES TABLE
# ============================================================

st.divider()

st.markdown(
    "### Zone Fleet Status"
)


sort_option = st.selectbox(
    "Sort zones by",
    options=[
        "Highest Demand Pressure",
        "Highest Predicted Demand",
        "Highest Supply Proxy",
        "Lowest Demand Pressure",
        "Zone Name",
    ],
)


table_data = filtered.copy()


if sort_option == "Highest Demand Pressure":

    table_data = table_data.sort_values(
        "demand_pressure_gap",
        ascending=False,
    )

elif sort_option == "Highest Predicted Demand":

    table_data = table_data.sort_values(
        "predicted_demand",
        ascending=False,
    )

elif sort_option == "Highest Supply Proxy":

    table_data = table_data.sort_values(
        "supply_proxy",
        ascending=False,
    )

elif sort_option == "Lowest Demand Pressure":

    table_data = table_data.sort_values(
        "demand_pressure_gap",
        ascending=True,
    )

else:

    table_data = table_data.sort_values(
        "zone_name"
    )


display_table = table_data[
    [
        "zone_name",
        "borough_name",
        "mobility_cluster",
        "predicted_demand",
        "supply_proxy",
        "demand_pressure_gap",
        "demand_supply_ratio",
        "fleet_status",
        "management_action",
    ]
].copy()


display_table.columns = [
    "Zone",
    "Borough",
    "Mobility Cluster",
    "Demand",
    "Supply Proxy",
    "Pressure Gap",
    "Ratio",
    "Fleet Status",
    "Management Action",
]


st.dataframe(
    display_table,
    use_container_width=True,
    hide_index=True,
    height=550,
)


# ============================================================
# ZONE INSPECTOR
# ============================================================

st.divider()

st.markdown(
    "### Individual Zone Inspector"
)


zone_options = sorted(
    filtered[
        "zone_name"
    ].unique()
)


selected_zone = st.selectbox(
    "Select a taxi zone",
    zone_options,
)


zone_row = (
    filtered[
        filtered[
            "zone_name"
        ] == selected_zone
    ]
    .iloc[0]
)


status = zone_row[
    "fleet_status"
]

status_icon = STATUS_ICONS.get(
    status,
    "⚪"
)


st.markdown(
    f"## {status_icon} {selected_zone}"
)


z1, z2, z3, z4 = st.columns(4)


with z1:

    st.metric(
        "Predicted Demand",
        int(
            zone_row[
                "predicted_demand"
            ]
        ),
    )


with z2:

    st.metric(
        "Supply Proxy",
        int(
            zone_row[
                "supply_proxy"
            ]
        ),
    )


with z3:

    gap = int(
        zone_row[
            "demand_pressure_gap"
        ]
    )

    st.metric(
        "Pressure Gap",
        (
            f"+{gap}"
            if gap > 0
            else str(gap)
        ),
    )


with z4:

    st.metric(
        "Demand / Supply Ratio",
        f"{zone_row['demand_supply_ratio']:.2f}",
    )


# ============================================================
# ZONE INTERPRETATION
# ============================================================

if status == "Critical Demand":

    interpretation = (
        "Passenger demand is predicted to substantially "
        "exceed the estimated supply proxy. This zone "
        "should receive high operational priority."
    )

elif status == "High Demand":

    interpretation = (
        "Passenger demand is predicted to exceed the "
        "estimated supply proxy. Additional nearby "
        "available drivers may improve coverage."
    )

elif status == "Balanced":

    interpretation = (
        "Predicted passenger demand and estimated supply "
        "are reasonably aligned. No major repositioning "
        "action is currently required."
    )

elif status == "Oversupplied":

    interpretation = (
        "The estimated supply proxy is greater than "
        "predicted passenger demand. Some available "
        "drivers may be suitable for repositioning."
    )

else:

    interpretation = (
        "Passenger opportunity is currently low relative "
        "to estimated supply. Drivers should avoid "
        "unnecessary waiting if stronger nearby "
        "opportunities exist."
    )


st.markdown(
    f"""
    <div class="zone-card">

    <p>
    <strong>Borough:</strong>
    {zone_row['borough_name']}
    </p>

    <p>
    <strong>Mobility pattern:</strong>
    {zone_row['mobility_cluster']}
    </p>

    <p>
    <strong>Fleet status:</strong>
    {status_icon} {status}
    </p>

    <p>
    <strong>Management action:</strong>
    {zone_row['management_action']}
    </p>

    <p>
    <strong>Interpretation:</strong>
    {interpretation}
    </p>

    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# STATUS GUIDE
# ============================================================

st.divider()

st.markdown(
    "### Fleet Status Guide"
)


guide = pd.DataFrame(
    [
        {
            "Status":
                "🔴 Critical Demand",
            "Meaning":
                "Demand substantially exceeds the supply proxy",
            "Action":
                "Prioritize available incoming drivers",
        },
        {
            "Status":
                "🟠 High Demand",
            "Meaning":
                "Demand exceeds the supply proxy",
            "Action":
                "Encourage nearby repositioning",
        },
        {
            "Status":
                "🟢 Balanced",
            "Meaning":
                "Demand and supply proxy are reasonably aligned",
            "Action":
                "Maintain coverage",
        },
        {
            "Status":
                "🔵 Oversupplied",
            "Meaning":
                "Supply proxy exceeds predicted demand",
            "Action":
                "Consider moving available drivers",
        },
        {
            "Status":
                "⚪ Low Opportunity",
            "Meaning":
                "Passenger opportunity is relatively low",
            "Action":
                "Avoid unnecessary waiting",
        },
    ]
)


st.dataframe(
    guide,
    use_container_width=True,
    hide_index=True,
)


# ============================================================
# DISCLAIMER
# ============================================================

st.divider()

st.caption(
    "The supply proxy is based on recent trip drop-offs "
    "and does not represent the exact number of available "
    "taxis. Fleet statuses should therefore be interpreted "
    "as operational decision-support indicators."
)

render_footer()