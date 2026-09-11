from pathlib import Path

import pandas as pd
import streamlit as st


DASHBOARD_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = DASHBOARD_DIR / "data"


@st.cache_data
def load_current_zone_status():
    df = pd.read_csv(
        DATA_DIR / "current_zone_status.csv"
    )

    df["decision_timestamp"] = pd.to_datetime(
        df["decision_timestamp"]
    )

    df["supply_source_timestamp"] = pd.to_datetime(
        df["supply_source_timestamp"]
    )

    return df


@st.cache_data
def load_executive_kpis():
    return pd.read_csv(
        DATA_DIR / "executive_kpis.csv"
    )


@st.cache_data
def load_repositioning_recommendations():
    df = pd.read_csv(
        DATA_DIR
        / "repositioning_recommendations.csv"
    )

    df["decision_timestamp"] = pd.to_datetime(
        df["decision_timestamp"]
    )

    return df


@st.cache_data
def load_demand_forecast():
    df = pd.read_csv(
        DATA_DIR / "demand_forecast_72h.csv"
    )

    df["timestamp"] = pd.to_datetime(
        df["timestamp"]
    )

    return df


@st.cache_data
def load_mobility_clusters():
    return pd.read_csv(
        DATA_DIR / "mobility_clusters.csv"
    )


@st.cache_data
def load_od_flows():
    return pd.read_csv(
        DATA_DIR / "od_flows_by_period.csv"
    )


@st.cache_data
def load_validation_metrics():
    return pd.read_csv(
        DATA_DIR / "validation_metrics.csv"
    )


@st.cache_data
def load_validation_by_hour():
    return pd.read_csv(
        DATA_DIR / "validation_by_hour.csv"
    )


@st.cache_data
def load_management_situation():
    df = pd.read_csv(
        DATA_DIR / "management_situation.csv"
    )

    df["decision_timestamp"] = pd.to_datetime(
        df["decision_timestamp"]
    )

    return df
@st.cache_data
def load_mobility_cluster_profiles():

    return pd.read_csv(
        DATA_DIR
        / "mobility_cluster_profiles.csv"
    )