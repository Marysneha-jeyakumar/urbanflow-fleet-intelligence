import pandas as pd
import plotly.express as px
import streamlit as st
from pathlib import Path
from utils.data_loader import (
    load_demand_forecast,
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
    page_title="Demand Forecast | UrbanFlow",
    page_icon="📈",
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

    .insight-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 20px;
        margin-top: 10px;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# LOAD DATA
# ============================================================

forecast = load_demand_forecast()

validation_metrics = (
    load_validation_metrics()
)


# ============================================================
# BASIC CLEANING
# ============================================================

forecast[
    "timestamp"
] = pd.to_datetime(
    forecast[
        "timestamp"
    ]
)

forecast[
    "predicted_demand"
] = pd.to_numeric(
    forecast[
        "predicted_demand"
    ],
    errors="coerce"
).fillna(0)


# ============================================================
# HEADER
# ============================================================

st.markdown(
    '<div class="page-title">'
    '📈 Passenger Demand Forecast'
    '</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="page-subtitle">
    Explore predicted passenger pickup demand across
    50 taxi zones for the next 1–72 hours.
    </div>
    """,
    unsafe_allow_html=True,
)


forecast_start = (
    forecast[
        "timestamp"
    ].min()
)

forecast_end = (
    forecast[
        "timestamp"
    ].max()
)
render_sidebar(
    forecast_start
)
st.info(
    f"Forecast starts: "
    f"{forecast_start:%Y-%m-%d %H:%M}"
    f"  |  "
    f"Forecast ends: "
    f"{forecast_end:%Y-%m-%d %H:%M}"
)


# ============================================================
# FORECAST HORIZON
# ============================================================

st.markdown(
    "### Forecast Horizon"
)


horizon = st.select_slider(
    "Select planning horizon",
    options=[
        1,
        3,
        6,
        24,
        48,
        72,
    ],
    value=24,
    format_func=lambda x: f"{x} hours",
)


horizon_data = (
    forecast[
        forecast[
            "forecast_hour"
        ] <= horizon
    ]
    .copy()
)


# ============================================================
# KPI CALCULATIONS
# ============================================================

total_predicted_demand = int(
    horizon_data[
        "predicted_demand"
    ].sum()
)


zone_totals = (
    horizon_data
    .groupby(
        [
            "loc_id",
            "zone_name",
            "borough_name",
        ],
        as_index=False
    )[
        "predicted_demand"
    ]
    .sum()
)


busiest_zone = (
    zone_totals
    .sort_values(
        "predicted_demand",
        ascending=False
    )
    .iloc[0]
)


hour_totals = (
    horizon_data
    .groupby(
        "timestamp",
        as_index=False
    )[
        "predicted_demand"
    ]
    .sum()
)


peak_hour = (
    hour_totals
    .sort_values(
        "predicted_demand",
        ascending=False
    )
    .iloc[0]
)


max_zone_hour = (
    horizon_data
    .sort_values(
        "predicted_demand",
        ascending=False
    )
    .iloc[0]
)


average_hourly_demand = (
    hour_totals[
        "predicted_demand"
    ].mean()
)


# ============================================================
# KPI CARDS
# ============================================================

st.markdown(
    "### Forecast Summary"
)


k1, k2, k3, k4 = st.columns(4)


with k1:

    st.metric(
        f"Predicted Pickups — {horizon}h",
        f"{total_predicted_demand:,}",
    )


with k2:

    st.metric(
        "Busiest Zone",
        busiest_zone[
            "zone_name"
        ],
    )


with k3:

    st.metric(
        "Peak Demand Hour",
        peak_hour[
            "timestamp"
        ].strftime(
            "%b %d %H:%M"
        ),
    )


with k4:

    st.metric(
        "Average Pickups / Hour",
        f"{average_hourly_demand:,.0f}",
    )


st.divider()


# ============================================================
# ZONE SELECTION
# ============================================================

st.markdown(
    "### Zone Demand Trends"
)


default_top_zones = (
    zone_totals
    .sort_values(
        "predicted_demand",
        ascending=False
    )
    .head(5)[
        "zone_name"
    ]
    .tolist()
)


zone_options = sorted(
    forecast[
        "zone_name"
    ]
    .dropna()
    .unique()
    .tolist()
)


selected_zones = st.multiselect(
    "Select zones to compare",
    options=zone_options,
    default=default_top_zones,
)


if len(selected_zones) == 0:

    st.warning(
        "Select at least one zone to display the forecast."
    )

else:

    zone_chart_data = (
        horizon_data[
            horizon_data[
                "zone_name"
            ].isin(
                selected_zones
            )
        ]
        .copy()
    )


    fig_zone_forecast = px.line(
        zone_chart_data,
        x="timestamp",
        y="predicted_demand",
        color="zone_name",
        markers=True,
        labels={
            "timestamp":
                "Forecast Time",
            "predicted_demand":
                "Predicted Pickups",
            "zone_name":
                "Taxi Zone",
        },
    )


    fig_zone_forecast.update_layout(
        height=500,
        hovermode="x unified",
        margin=dict(
            l=20,
            r=20,
            t=20,
            b=20,
        ),
        legend_title_text=None,
    )


    st.plotly_chart(
        fig_zone_forecast,
        use_container_width=True,
    )


st.caption(
    "The forecast curve shows predicted hourly passenger "
    "pickups for each selected taxi zone."
)


# ============================================================
# BUSIEST ZONES
# ============================================================

st.divider()

st.markdown(
    f"### Busiest Zones — Next {horizon} Hours"
)


top_zone_count = st.slider(
    "Number of zones to display",
    min_value=5,
    max_value=20,
    value=10,
)


top_zones = (
    zone_totals
    .sort_values(
        "predicted_demand",
        ascending=False
    )
    .head(
        top_zone_count
    )
    .copy()
)


top_zones = top_zones.sort_values(
    "predicted_demand"
)


fig_top_zones = px.bar(
    top_zones,
    x="predicted_demand",
    y="zone_name",
    orientation="h",
    text="predicted_demand",
    hover_data=[
        "borough_name",
    ],
    labels={
        "predicted_demand":
            f"Predicted Pickups ({horizon}h)",
        "zone_name":
            "Taxi Zone",
    },
)


fig_top_zones.update_traces(
    texttemplate="%{text:.0f}",
    textposition="outside",
)


fig_top_zones.update_layout(
    height=500,
    margin=dict(
        l=20,
        r=30,
        t=20,
        b=20,
    ),
)


st.plotly_chart(
    fig_top_zones,
    use_container_width=True,
)


# ============================================================
# PEAK DEMAND OVER TIME
# ============================================================

st.divider()

st.markdown(
    "### Total Passenger Demand Over Time"
)


fig_total_demand = px.area(
    hour_totals,
    x="timestamp",
    y="predicted_demand",
    labels={
        "timestamp":
            "Forecast Time",
        "predicted_demand":
            "Predicted Pickups Across 50 Zones",
    },
)


fig_total_demand.update_layout(
    height=420,
    hovermode="x",
    margin=dict(
        l=20,
        r=20,
        t=20,
        b=20,
    ),
)


st.plotly_chart(
    fig_total_demand,
    use_container_width=True,
)


# ============================================================
# PEAK HOURS TABLE
# ============================================================

st.markdown(
    "### Highest-Demand Forecast Hours"
)


top_hours = (
    hour_totals
    .sort_values(
        "predicted_demand",
        ascending=False
    )
    .head(10)
    .copy()
)


top_hours[
    "timestamp"
] = (
    top_hours[
        "timestamp"
    ].dt.strftime(
        "%Y-%m-%d %H:%M"
    )
)


top_hours[
    "predicted_demand"
] = (
    top_hours[
        "predicted_demand"
    ]
    .round()
    .astype(int)
)


top_hours.columns = [
    "Forecast Time",
    "Predicted Pickups",
]


st.dataframe(
    top_hours,
    use_container_width=True,
    hide_index=True,
)


# ============================================================
# STRONGEST SINGLE ZONE-HOUR
# ============================================================

st.divider()

st.markdown(
    "### Strongest Upcoming Zone-Hour"
)


st.markdown(
    f"""
    <div class="insight-card">

    <h2>
    🚕 {max_zone_hour['zone_name']}
    </h2>

    <p>
    <strong>Forecast time:</strong>
    {max_zone_hour['timestamp']:%Y-%m-%d %H:%M}
    </p>

    <p>
    <strong>Predicted pickups:</strong>
    {int(max_zone_hour['predicted_demand'])}
    </p>

    <p>
    <strong>Borough:</strong>
    {max_zone_hour['borough_name']}
    </p>

    <p>
    <strong>Mobility pattern:</strong>
    {max_zone_hour['mobility_cluster']}
    </p>

    <p>
    This represents the highest individual zone-hour
    passenger-demand prediction within the selected
    forecast horizon.
    </p>

    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# ZONE FORECAST INSPECTOR
# ============================================================

st.divider()

st.markdown(
    "### Individual Zone Forecast"
)


inspect_zone = st.selectbox(
    "Inspect a taxi zone",
    options=zone_options,
    key="forecast_zone_inspector",
)


zone_detail = (
    horizon_data[
        horizon_data[
            "zone_name"
        ] == inspect_zone
    ]
    .sort_values(
        "timestamp"
    )
    .copy()
)


if not zone_detail.empty:

    zone_total = int(
        zone_detail[
            "predicted_demand"
        ].sum()
    )

    zone_peak = (
        zone_detail
        .sort_values(
            "predicted_demand",
            ascending=False
        )
        .iloc[0]
    )


    z1, z2, z3 = st.columns(3)


    with z1:

        st.metric(
            f"Total Demand — {horizon}h",
            f"{zone_total:,}",
        )


    with z2:

        st.metric(
            "Peak Hour Demand",
            int(
                zone_peak[
                    "predicted_demand"
                ]
            ),
        )


    with z3:

        st.metric(
            "Peak Time",
            zone_peak[
                "timestamp"
            ].strftime(
                "%b %d %H:%M"
            ),
        )


    fig_zone_detail = px.bar(
        zone_detail,
        x="timestamp",
        y="predicted_demand",
        labels={
            "timestamp":
                "Forecast Time",
            "predicted_demand":
                "Predicted Pickups",
        },
    )


    fig_zone_detail.update_layout(
        height=400,
        margin=dict(
            l=20,
            r=20,
            t=20,
            b=20,
        ),
    )


    st.plotly_chart(
        fig_zone_detail,
        use_container_width=True,
    )


# ============================================================
# FULL FORECAST TABLE
# ============================================================

st.divider()

st.markdown(
    "### Detailed Forecast Table"
)


table_zone_filter = st.multiselect(
    "Filter table by zone",
    options=zone_options,
    default=[],
)


if table_zone_filter:

    table_forecast = (
        horizon_data[
            horizon_data[
                "zone_name"
            ].isin(
                table_zone_filter
            )
        ]
        .copy()
    )

else:

    table_forecast = (
        horizon_data.copy()
    )


table_forecast = table_forecast[
    [
        "timestamp",
        "forecast_hour",
        "zone_name",
        "borough_name",
        "mobility_cluster",
        "predicted_demand",
    ]
].copy()


table_forecast.columns = [
    "Forecast Time",
    "Forecast Hour",
    "Zone",
    "Borough",
    "Mobility Cluster",
    "Predicted Pickups",
]


table_forecast = (
    table_forecast
    .sort_values(
        [
            "Forecast Time",
            "Predicted Pickups",
        ],
        ascending=[
            True,
            False,
        ]
    )
)


st.dataframe(
    table_forecast,
    use_container_width=True,
    hide_index=True,
    height=500,
)


# ============================================================
# MODAL VALIDATION
# ============================================================

st.divider()

st.markdown(
    "### Forecast Modal Validation"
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


modal_r2 = (
    validation_dict.get(
        "Demand Forecast 72h R²",
        "N/A"
    )
)


modal_mae = (
    validation_dict.get(
        "Demand Forecast 72h MAE",
        "N/A"
    )
)


v1, v2, v3 = st.columns(3)


with v1:

    st.metric(
        "Recursive 72h R²",
        modal_r2,
    )


with v2:

    st.metric(
        "Recursive 72h MAE",
        modal_mae,
    )


with v3:

    st.metric(
        "Zones Forecast",
        forecast[
            "loc_id"
        ].nunique(),
    )


st.caption(
    "The final CatBoost demand modal achieved approximately "
    "R² = 0.939 and MAE = 13.46 pickups during the recursive "
    "72-hour historical backtest."
)


# ============================================================
# PLANNING GUIDANCE
# ============================================================

st.divider()

with st.expander(
    "How should management use different forecast horizons?"
):

    st.markdown(
        """
        **Next 1 hour**
        - immediate operational planning
        - Fleet Balance analysis
        - driver repositioning support

        **Next 3–6 hours**
        - near-term shift planning
        - prepare for approaching demand peaks
        - identify zones likely to become busier

        **Next 24 hours**
        - daily fleet planning
        - staffing and operational preparation

        **Next 48–72 hours**
        - medium-term passenger-demand planning
        - expected zone and time-period demand patterns

        Fleet Balance and driver repositioning are primarily
        **next-hour decisions**, because future live taxi supply
        is not available in the competition dataset.
        """
    )


# ============================================================
# DISCLAIMER
# ============================================================

st.caption(
    "Forecasts represent expected passenger pickup demand. "
    "Longer-horizon forecasts should not be interpreted as "
    "future fleet-supply estimates."
)

render_footer()