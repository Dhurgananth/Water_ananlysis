
import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import datetime

from agents.pipeline import run_pipeline
from agents.storage import init_db, load_history

ROOT = Path(__file__).parent
OUT = ROOT / "outputs"

st.set_page_config(
    page_title="ReservoirIQ",
    page_icon="💧",
    layout="wide"
)

init_db()

st.title("💧 ReservoirIQ")
st.caption(
    "Smart Reservoir & Waterbody Intelligence System | "
    "Satellite + Agentic Monitoring"
)

# SIDEBAR
with st.sidebar:
    st.header("Monitoring Controls")

    mode = st.radio(
        "Data source",
        ["Demo dataset", "Google Earth Engine"]
    )

    site = st.selectbox(
        "Reservoir / Waterbody",
        [
            "Bellandur Lake",
            "Mettur Reservoir",
            "Poondi Reservoir"
        ]
    )

    start = st.date_input(
        "Start date",
        value=datetime(2024, 1, 1)
    )

    end = st.date_input(
        "End date",
        value=datetime.now().date()
    )

    threshold = st.slider(
        "High-risk area decline threshold (%)",
        5, 60, 25
    )

    run = st.button(
        "▶ Run monitoring pipeline",
        type="primary",
        width="stretch"
    )


# RUN AGENT PIPELINE
if run:
    if start >= end:
        st.error("End date must be later than start date.")

    else:
        with st.spinner("Agents are analysing the reservoir..."):

            try:
                result = run_pipeline(
                    site,
                    str(start),
                    str(end),
                    mode,
                    threshold
                )

                st.session_state["result"] = result

                st.success(
                    "Monitoring completed successfully! "
                    "All agents have exchanged results."
                )

            except Exception as e:
                st.error(f"Pipeline failed: {e}")

                st.info(
                    "For live Google Earth Engine, "
                    "complete authentication first. "
                    "Demo mode should work without credentials."
                )


# DISPLAY RESULTS
result = st.session_state.get("result")

if result:

    summary = result["summary"]

    st.subheader("Reservoir Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Latest Water Spread",
        f'{summary["latest_area_km2"]:.2f} km²'
    )

    c2.metric(
        "Change from First Observation",
        f'{summary["change_pct"]:+.1f}%'
    )

    c3.metric(
        "Risk Level",
        summary["risk_level"]
    )

    c4.metric(
        "Observations",
        summary["observations"]
    )

    # WATER SPREAD CHART
    st.subheader("Water Spread Over Time")

    df = pd.DataFrame(result["observations"])

    st.line_chart(
        df.set_index("date")[["water_area_km2"]]
    )

    # ENVIRONMENTAL DATA
    st.subheader("Environmental Indicators")

    st.dataframe(
        df,
        width="stretch"
    )

    # RISK ASSESSMENT
    st.subheader("Agent Risk Assessment")

    st.write(result["risk"]["explanation"])

    st.subheader("Recommended Actions")

    for action in result["risk"]["actions"]:
        st.write("• " + action)

    # REPORT
    st.subheader("Monitoring Report")

    st.code(
        result["report"],
        language="text"
    )

    st.download_button(
        "Download Latest Report",
        result["report"],
        file_name="reservoir_report.txt"
    )

    # CSV COMMUNICATION
    bus_file = OUT / "agent_bus.csv"

    if bus_file.exists():

        st.download_button(
            "Download Agent Communication CSV",
            bus_file.read_bytes(),
            file_name="agent_bus.csv",
            mime="text/csv"
        )

    else:
        st.warning("Agent communication CSV not generated yet.")

    # DATABASE HISTORY
    st.subheader("Previous Monitoring Assessments")

    history = load_history()

    if history:
        history_df = pd.DataFrame(
            history,
            columns=[
                "Site",
                "Date",
                "Change (%)",
                "Risk Level",
                "Created At"
            ]
        )

        st.dataframe(
            history_df,
            width="stretch"
        )
    else:
        st.info("No previous assessments available.")

else:

    st.info(
        "Select a data source and click "
        "**Run monitoring pipeline**. "
        "Demo mode is ready immediately."
    )

    st.subheader("System Architecture")

    st.markdown("""
    1. **Environmental Data Agent**
       - Google Earth Engine
       - Sentinel-2 satellite imagery
       - NDWI water-spread analysis

    2. **Risk Assessment Agent**
       - Water-spread change detection
       - Unusual decline identification
       - Risk classification

    3. **Monitoring & Reporting Agent**
       - Scheduled monitoring foundation
       - Database storage
       - Reports and alert events

    ### Agent Communication

    Agents communicate through:

    `outputs/agent_bus.csv`

    SQLite stores observations, assessments and alerts.

    New monitoring runs reassess the reservoir using
    newly available data.
    """)

st.divider()

st.caption(
    "ReservoirIQ | Educational prototype. "
    "Satellite-derived surface-water area is an estimate, "
    "not an official storage-volume measurement."
)
