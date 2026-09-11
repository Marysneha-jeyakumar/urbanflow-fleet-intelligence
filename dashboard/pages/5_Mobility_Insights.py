from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from utils.data_loader import (
    load_mobility_clusters,
    load_od_flows,
    load_mobility_cluster_profiles,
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
    page_title="Mobility Insights | UrbanFlow",
    page_icon="🔄",
    layout="wide",
)


# ============================================================
# LOGO
# ============================================================

DASHBOARD_DIR = Path(__file__).resolve().parents[1]

LOGO_PATH = (
    DASHBOARD_DIR
    / "assets"
    / "urbanflow_logo.svg"
)

if LOGO_PATH.exists():
    st.logo(
        LOGO_PATH,
        size="large",
    )


# ============================================================
# SHARED STYLE + SIDEBAR
# ============================================================

apply_global_style()

render_sidebar()


# ============================================================
# PAGE-SPECIFIC STYLE
# ============================================================

st.markdown(
    """
    <style>

    .page-title {
        font-size: 2.1rem;
        font-weight: 750;
        margin-bottom: 0.2rem;
    }

    .page-subtitle {
        color: #64748B;
        margin-bottom: 1.5rem;
    }

    .insight-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 20px;
        margin-top: 10px;
        margin-bottom: 12px;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# LOAD DATA
# ============================================================

clusters = load_mobility_clusters()

od_flows = load_od_flows()

cluster_profiles = (
    load_mobility_cluster_profiles()
)


# ============================================================
# CLEAN / STANDARDIZE DATA
# ============================================================

# ---------- Mobility cluster numeric columns ----------

for col in [
    "cluster",
    "total_pickups",
    "total_dropoffs",
    "total_activity",
]:

    if col in clusters.columns:

        clusters[col] = pd.to_numeric(
            clusters[col],
            errors="coerce",
        )


# ---------- OD numeric columns ----------

if "trip_count" in od_flows.columns:

    od_flows["trip_count"] = pd.to_numeric(
        od_flows["trip_count"],
        errors="coerce",
    ).fillna(0)


if "rank" in od_flows.columns:

    od_flows["rank"] = pd.to_numeric(
        od_flows["rank"],
        errors="coerce",
    )


# ---------- Cluster profile numeric columns ----------

for col in [
    "cluster",
    "pickups",
    "dropoffs",
    "pickup_share_pct",
    "dropoff_share_pct",
]:

    if col in cluster_profiles.columns:

        cluster_profiles[col] = pd.to_numeric(
            cluster_profiles[col],
            errors="coerce",
        )


# ============================================================
# PERIOD ORDER
# ============================================================

PERIOD_ORDER = [
    "Morning",
    "Afternoon",
    "Evening",
    "Night",
]


cluster_profiles["time_period"] = pd.Categorical(
    cluster_profiles["time_period"],
    categories=PERIOD_ORDER,
    ordered=True,
)


cluster_profiles = (
    cluster_profiles
    .sort_values(
        [
            "cluster",
            "time_period",
        ]
    )
    .reset_index(drop=True)
)


# ============================================================
# HEADER
# ============================================================

st.markdown(
    """
    <div class="page-title">
        🔄 Mobility Insights
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="page-subtitle">
        Explore taxi hotspots, passenger movement corridors,
        and how mobility patterns change throughout the day.
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# BASIC VALIDATION
# ============================================================

if clusters.empty:

    st.error(
        "Mobility cluster data is empty."
    )

    st.stop()


if od_flows.empty:

    st.warning(
        "OD flow data is currently empty."
    )


if cluster_profiles.empty:

    st.error(
        "Mobility cluster profile data is empty."
    )

    st.stop()


# ============================================================
# OVERVIEW KPI CALCULATIONS
# ============================================================

top_pickup_zone = (
    clusters
    .sort_values(
        "total_pickups",
        ascending=False,
    )
    .iloc[0]
)


top_dropoff_zone = (
    clusters
    .sort_values(
        "total_dropoffs",
        ascending=False,
    )
    .iloc[0]
)


top_activity_zone = (
    clusters
    .sort_values(
        "total_activity",
        ascending=False,
    )
    .iloc[0]
)


cluster_count = int(
    clusters[
        "cluster"
    ].nunique()
)


# ============================================================
# OVERVIEW KPIS
# ============================================================

st.markdown(
    "### Mobility Overview"
)


k1, k2, k3, k4 = st.columns(4)


with k1:

    st.metric(
        "Top Pickup Hotspot",
        top_pickup_zone[
            "zone_name"
        ],
    )


with k2:

    st.metric(
        "Top Drop-off Hotspot",
        top_dropoff_zone[
            "zone_name"
        ],
    )


with k3:

    st.metric(
        "Highest Activity Zone",
        top_activity_zone[
            "zone_name"
        ],
    )


with k4:

    st.metric(
        "Mobility Patterns",
        cluster_count,
    )


st.divider()


# ============================================================
# HOTSPOT ANALYSIS
# ============================================================

st.markdown(
    "### Hotspot Analysis"
)


borough_options = sorted(
    clusters[
        "borough_name"
    ]
    .dropna()
    .astype(str)
    .unique()
    .tolist()
)


selected_boroughs = st.multiselect(
    "Filter hotspots by borough",
    options=borough_options,
    default=borough_options,
)


filtered_clusters = (
    clusters[
        clusters[
            "borough_name"
        ].isin(
            selected_boroughs
        )
    ]
    .copy()
)


if filtered_clusters.empty:

    st.warning(
        "No zones match the selected borough filter."
    )

else:

    left, right = st.columns(2)


    # ========================================================
    # PICKUP HOTSPOTS
    # ========================================================

    with left:

        st.markdown(
            "#### Highest Pickup Zones"
        )


        top_pickups = (
            filtered_clusters
            .sort_values(
                "total_pickups",
                ascending=False,
            )
            .head(10)
            .sort_values(
                "total_pickups",
                ascending=True,
            )
        )


        fig_pickups = px.bar(
            top_pickups,
            x="total_pickups",
            y="zone_name",
            orientation="h",
            text="total_pickups",
            hover_data={
                "borough_name": True,
                "cluster_name": True,
                "total_pickups": ":,.0f",
            },
            labels={
                "total_pickups":
                    "Total Pickups",

                "zone_name":
                    "Taxi Zone",

                "borough_name":
                    "Borough",

                "cluster_name":
                    "Mobility Pattern",
            },
        )


        fig_pickups.update_traces(
            texttemplate="%{text:,.0f}",
            textposition="outside",
        )


        fig_pickups.update_layout(
            height=520,
            margin=dict(
                l=20,
                r=50,
                t=20,
                b=20,
            ),
            showlegend=False,
        )


        st.plotly_chart(
            fig_pickups,
            use_container_width=True,
        )


    # ========================================================
    # DROPOFF HOTSPOTS
    # ========================================================

    with right:

        st.markdown(
            "#### Highest Drop-off Zones"
        )


        top_dropoffs = (
            filtered_clusters
            .sort_values(
                "total_dropoffs",
                ascending=False,
            )
            .head(10)
            .sort_values(
                "total_dropoffs",
                ascending=True,
            )
        )


        fig_dropoffs = px.bar(
            top_dropoffs,
            x="total_dropoffs",
            y="zone_name",
            orientation="h",
            text="total_dropoffs",
            hover_data={
                "borough_name": True,
                "cluster_name": True,
                "total_dropoffs": ":,.0f",
            },
            labels={
                "total_dropoffs":
                    "Total Drop-offs",

                "zone_name":
                    "Taxi Zone",

                "borough_name":
                    "Borough",

                "cluster_name":
                    "Mobility Pattern",
            },
        )


        fig_dropoffs.update_traces(
            texttemplate="%{text:,.0f}",
            textposition="outside",
        )


        fig_dropoffs.update_layout(
            height=520,
            margin=dict(
                l=20,
                r=50,
                t=20,
                b=20,
            ),
            showlegend=False,
        )


        st.plotly_chart(
            fig_dropoffs,
            use_container_width=True,
        )


# ============================================================
# HOTSPOT INTERPRETATION
# ============================================================

st.markdown(
    """
    <div class="insight-card">

    <h3>Management Interpretation</h3>

    <p>
    Pickup hotspots show where passenger demand has
    historically been concentrated, while drop-off hotspots
    show where taxis frequently complete passenger trips.
    </p>

    <p>
    When a location receives many drop-offs but produces
    weaker subsequent pickup demand, available drivers in
    that area may become candidates for repositioning toward
    stronger passenger opportunities.
    </p>

    </div>
    """,
    unsafe_allow_html=True,
)


st.divider()


# ============================================================
# ORIGIN → DESTINATION ANALYSIS
# ============================================================

st.markdown(
    "### Origin → Destination Flow Analysis"
)


available_periods = [
    period
    for period in PERIOD_ORDER
    if period in (
        od_flows[
            "time_period"
        ]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )
]


if not available_periods:

    st.warning(
        "No time-period OD flow data is available."
    )

else:

    selected_period = st.radio(
        "Select time period",
        options=available_periods,
        horizontal=True,
    )


    period_flows = (
        od_flows[
            od_flows[
                "time_period"
            ] == selected_period
        ]
        .copy()
    )


    period_flows = (
        period_flows
        .sort_values(
            "trip_count",
            ascending=False,
        )
    )


    if period_flows.empty:

        st.warning(
            f"No OD flow information is available "
            f"for {selected_period}."
        )

    else:

        top_period_flows = (
            period_flows
            .head(10)
            .copy()
        )


        busiest_route = (
            top_period_flows
            .iloc[0]
        )


        # ====================================================
        # OD KPIS
        # ====================================================

        r1, r2, r3 = st.columns(3)


        with r1:

            st.metric(
                "Selected Period",
                selected_period,
            )


        with r2:

            st.metric(
                "Busiest Route",
                busiest_route[
                    "route"
                ],
            )


        with r3:

            st.metric(
                "Trips on Top Route",
                f"{int(busiest_route['trip_count']):,}",
            )


        # ====================================================
        # OD CHART
        # ====================================================

        display_flows = (
            top_period_flows
            .sort_values(
                "trip_count",
                ascending=True,
            )
        )


        fig_od = px.bar(
            display_flows,
            x="trip_count",
            y="route",
            orientation="h",
            text="trip_count",
            labels={
                "trip_count":
                    "Trips",

                "route":
                    "Origin → Destination",
            },
        )


        fig_od.update_traces(
            texttemplate="%{text:,.0f}",
            textposition="outside",
        )


        fig_od.update_layout(
            height=540,
            margin=dict(
                l=20,
                r=50,
                t=20,
                b=20,
            ),
            showlegend=False,
        )


        st.plotly_chart(
            fig_od,
            use_container_width=True,
        )


        # ====================================================
        # OD TABLE
        # ====================================================

        st.markdown(
            f"#### Top {selected_period} Routes"
        )


        od_table = (
            top_period_flows[
                [
                    "rank",
                    "origin_zone",
                    "dest_zone",
                    "trip_count",
                ]
            ]
            .copy()
        )


        od_table.columns = [
            "Rank",
            "Origin",
            "Destination",
            "Trips",
        ]


        st.dataframe(
            od_table,
            use_container_width=True,
            hide_index=True,
        )


st.caption(
    "Origin-Destination flows reveal major passenger "
    "movement corridors and how those corridors change "
    "across Morning, Afternoon, Evening and Night."
)


st.divider()


# ============================================================
# DATA-DRIVEN MOBILITY CLUSTER PROFILE
# ============================================================

st.markdown(
    "### Zone Mobility Clusters"
)


fig_cluster_profile = px.bar(
    cluster_profiles,
    x="cluster_name",
    y="pickup_share_pct",
    color="time_period",
    barmode="stack",
    text="pickup_share_pct",
    category_orders={
        "time_period":
            PERIOD_ORDER
    },
    labels={
        "cluster_name":
            "Mobility Pattern",

        "pickup_share_pct":
            "Pickup Share (%)",

        "time_period":
            "Time Period",
    },
)


fig_cluster_profile.update_traces(
    texttemplate="%{text:.1f}%",
)


fig_cluster_profile.update_layout(
    height=500,
    xaxis_title=None,
    legend_title_text=None,
    margin=dict(
        l=20,
        r=20,
        t=20,
        b=20,
    ),
)


st.plotly_chart(
    fig_cluster_profile,
    use_container_width=True,
)


st.caption(
    "The pickup-share percentages are calculated directly "
    "from historical hourly activity for the zones assigned "
    "to each mobility cluster."
)


# ============================================================
# FIND NIGHT-ORIENTED CLUSTER DYNAMICALLY
# ============================================================

night_profiles = (
    cluster_profiles[
        cluster_profiles[
            "time_period"
        ].astype(str) == "Night"
    ]
    .sort_values(
        "pickup_share_pct",
        ascending=False,
    )
    .reset_index(drop=True)
)


if night_profiles.empty:

    st.warning(
        "Night mobility profile could not be calculated."
    )

else:

    night_cluster_id = (
        night_profiles
        .iloc[0][
            "cluster"
        ]
    )


    night_cluster_name = (
        night_profiles
        .iloc[0][
            "cluster_name"
        ]
    )


    night_share = float(
        night_profiles
        .iloc[0][
            "pickup_share_pct"
        ]
    )


    # ========================================================
    # FIND MAIN NON-NIGHT CLUSTER
    # ========================================================

    other_profiles = (
        cluster_profiles[
            cluster_profiles[
                "cluster"
            ] != night_cluster_id
        ]
        .copy()
    )


    if not other_profiles.empty:

        other_cluster_activity = (
            clusters[
                clusters[
                    "cluster"
                ] != night_cluster_id
            ]
            .groupby(
                [
                    "cluster",
                    "cluster_name",
                ],
                as_index=False,
            )[
                "total_activity"
            ]
            .sum()
            .sort_values(
                "total_activity",
                ascending=False,
            )
        )


        other_cluster_id = (
            other_cluster_activity
            .iloc[0][
                "cluster"
            ]
        )


        other_cluster_name = (
            other_cluster_activity
            .iloc[0][
                "cluster_name"
            ]
        )


        # ====================================================
        # CLUSTER ZONE TABLES
        # ====================================================

        day_cluster = (
            clusters[
                clusters[
                    "cluster"
                ] == other_cluster_id
            ]
            .sort_values(
                "total_activity",
                ascending=False,
            )
        )


        night_cluster = (
            clusters[
                clusters[
                    "cluster"
                ] == night_cluster_id
            ]
            .sort_values(
                "total_activity",
                ascending=False,
            )
        )


        c1, c2 = st.columns(2)


        # ====================================================
        # DAYTIME / OTHER CLUSTER
        # ====================================================

        with c1:

            st.markdown(
                f"#### 🏙 {other_cluster_name}"
            )


            day_profile = (
                cluster_profiles[
                    cluster_profiles[
                        "cluster"
                    ] == other_cluster_id
                ][
                    [
                        "time_period",
                        "pickup_share_pct",
                    ]
                ]
                .copy()
            )


            day_profile_table = (
                day_profile
                .rename(
                    columns={
                        "time_period":
                            "Time Period",

                        "pickup_share_pct":
                            "Pickup Share (%)",
                    }
                )
            )


            st.dataframe(
                day_profile_table,
                use_container_width=True,
                hide_index=True,
            )


            day_zone_table = (
                day_cluster[
                    [
                        "zone_name",
                        "borough_name",
                        "total_activity",
                    ]
                ]
                .head(10)
                .copy()
            )


            day_zone_table.columns = [
                "Zone",
                "Borough",
                "Total Activity",
            ]


            st.markdown(
                "##### Highest-Activity Zones"
            )


            st.dataframe(
                day_zone_table,
                use_container_width=True,
                hide_index=True,
            )


        # ====================================================
        # NIGHT CLUSTER
        # ====================================================

        with c2:

            st.markdown(
                f"#### 🌙 {night_cluster_name}"
            )


            st.write(
                f"""
                This mobility pattern becomes especially
                important during the Night period.

                **{night_share:.1f}% of pickups**
                in this cluster occur during Night.
                """
            )


            night_profile_table = (
                cluster_profiles[
                    cluster_profiles[
                        "cluster"
                    ] == night_cluster_id
                ][
                    [
                        "time_period",
                        "pickup_share_pct",
                    ]
                ]
                .copy()
                .rename(
                    columns={
                        "time_period":
                            "Time Period",

                        "pickup_share_pct":
                            "Pickup Share (%)",
                    }
                )
            )


            st.dataframe(
                night_profile_table,
                use_container_width=True,
                hide_index=True,
            )


            night_zone_table = (
                night_cluster[
                    [
                        "zone_name",
                        "borough_name",
                        "total_activity",
                    ]
                ]
                .head(10)
                .copy()
            )


            night_zone_table.columns = [
                "Zone",
                "Borough",
                "Total Activity",
            ]


            st.markdown(
                "##### Highest-Activity Zones"
            )


            st.dataframe(
                night_zone_table,
                use_container_width=True,
                hide_index=True,
            )


# ============================================================
# DYNAMIC TIME-OF-DAY INTERPRETATION
# ============================================================

st.divider()

st.markdown(
    "### Time-of-Day Mobility Interpretation"
)


# Find dominant period per cluster
dominant_periods = (
    cluster_profiles
    .sort_values(
        "pickup_share_pct",
        ascending=False,
    )
    .groupby(
        [
            "cluster",
            "cluster_name",
        ],
        as_index=False,
    )
    .first()
)


for _, row in dominant_periods.iterrows():

    st.markdown(
        f"""
        <div class="insight-card">

        <h3>{row['cluster_name']}</h3>

        <p>
        The strongest pickup period for this mobility
        pattern is <strong>{row['time_period']}</strong>,
        representing approximately
        <strong>{row['pickup_share_pct']:.1f}%</strong>
        of its historical pickups.
        </p>

        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# MANAGEMENT USE
# ============================================================

st.divider()

st.markdown(
    "### Management Use"
)


management_actions = pd.DataFrame(
    [
        {
            "Insight":
                "Pickup Hotspots",

            "Management Use":
                (
                    "Maintain sufficient fleet coverage "
                    "in consistently high-demand origins."
                ),
        },
        {
            "Insight":
                "Drop-off Hotspots",

            "Management Use":
                (
                    "Monitor zones where taxis frequently "
                    "accumulate after passenger trips."
                ),
        },
        {
            "Insight":
                "OD Flows",

            "Management Use":
                (
                    "Understand major passenger corridors "
                    "and natural taxi redistribution."
                ),
        },
        {
            "Insight":
                "Time-of-Day Clusters",

            "Management Use":
                (
                    "Adjust fleet positioning as mobility "
                    "patterns change throughout the day."
                ),
        },
        {
            "Insight":
                "Fleet Balance Engine",

            "Management Use":
                (
                    "Combine historical mobility context "
                    "with current forecasts to support "
                    "repositioning decisions."
                ),
        },
    ]
)


st.dataframe(
    management_actions,
    use_container_width=True,
    hide_index=True,
)


# ============================================================
# CLUSTERING METHODOLOGY
# ============================================================

with st.expander(
    "How were the mobility clusters selected?"
):

    st.markdown(
        """
        K-Means clustering was applied to the 50 busiest
        taxi zones using pickup and drop-off activity shares
        across four time periods:

        - Morning
        - Afternoon
        - Evening
        - Night

        Candidate values of **K = 2 to K = 6** were compared
        using the Silhouette Score.

        The strongest tested result was:

        **K = 2, Silhouette Score ≈ 0.304**

        Therefore, two mobility patterns were retained for
        the final prototype.

        Cluster membership and the time-period percentages
        displayed on this page are loaded from processed
        analytical outputs rather than manually entered into
        the dashboard.
        """
    )


# ============================================================
# LIMITATION
# ============================================================

st.divider()

st.caption(
    "Mobility clustering represents historical behavioural "
    "patterns. It should be interpreted together with current "
    "passenger-demand forecasts and Fleet Balance indicators "
    "rather than as a live measure of taxi availability."
)


# ============================================================
# SHARED FOOTER
# ============================================================

render_footer()