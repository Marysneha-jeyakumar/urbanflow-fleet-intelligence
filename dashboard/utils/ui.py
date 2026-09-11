import streamlit as st


STATUS_ICONS = {
    "Critical Demand": "🔴",
    "High Demand": "🟠",
    "Balanced": "🟢",
    "Oversupplied": "🔵",
    "Low Opportunity": "⚪",
}


STATUS_COLORS = {
    "Critical Demand": "#DC2626",
    "High Demand": "#F59E0B",
    "Balanced": "#16A34A",
    "Oversupplied": "#2563EB",
    "Low Opportunity": "#94A3B8",
}


def apply_global_style():

    st.markdown(
        """
        <style>

        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 3rem;
            max-width: 1500px;
        }

        section[data-testid="stSidebar"] {
            border-right: 1px solid #E2E8F0;
        }

        section[data-testid="stSidebar"] > div {
            padding-top: 1rem;
        }

        .urbanflow-title {
            font-size: 1.55rem;
            font-weight: 750;
            color: #0F172A;
            margin-bottom: 0;
        }

        .urbanflow-subtitle {
            font-size: 0.82rem;
            color: #64748B;
            margin-bottom: 1rem;
        }

        .status-legend {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 12px;
            margin-top: 8px;
        }

        .prototype-note {
            font-size: 0.78rem;
            color: #64748B;
            line-height: 1.4;
        }

        </style>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar(decision_timestamp=None):

    with st.sidebar:

        st.markdown("### Operational Scope")

        st.write(
            """
            **50 monitored taxi zones**

            **72-hour demand forecasting**

            **Next-hour fleet balancing**

            **ETA-based repositioning**
            """
        )

        if decision_timestamp is not None:

            st.divider()

            st.markdown(
                "### Decision Time"
            )

            st.write(
                decision_timestamp.strftime(
                    "%Y-%m-%d %H:%M"
                )
            )

        st.divider()

        st.markdown(
            "### Fleet Status Guide"
        )

        st.markdown(
            """
            🔴 **Critical Demand**  
            Immediate coverage priority

            🟠 **High Demand**  
            Additional taxis useful

            🟢 **Balanced**  
            Maintain coverage

            🔵 **Oversupplied**  
            Consider repositioning

            ⚪ **Low Opportunity**  
            Avoid unnecessary waiting
            """
        )

        st.divider()

        st.markdown(
            """
            <div class="prototype-note">

            <strong>Competition prototype</strong><br><br>

            Fleet supply is estimated using recent
            trip drop-offs and does not represent
            live driver availability.

            </div>
            """,
            unsafe_allow_html=True,
        )


def render_footer():

    st.divider()

    st.caption(
        "UrbanFlow Smart Fleet Rebalancing & Driver "
        "Repositioning — decision-support prototype."
    )