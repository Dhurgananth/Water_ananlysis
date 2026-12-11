
# ReservoirIQ — Smart Reservoir & Waterbody Intelligence System

A runnable educational prototype with three cooperating agents, Google Earth Engine (GEE),
Sentinel-2 surface-water mapping, a shared CSV event bus, SQLite persistence, risk assessment,
report generation and a Streamlit dashboard.

## Run immediately (demo mode)
1. Install Python 3.10 or newer.
2. Open this folder in a terminal.
3. Run `pip install -r requirements.txt`.
4. Run `streamlit run app.py`.
5. Choose **Demo dataset**, select a reservoir and date range, then click **Run monitoring pipeline**.

Windows users can double-click `run.bat`.

## Enable Google Earth Engine
1. Have access to a Google account and an Earth Engine-enabled Cloud project.
2. In Google Cloud Console, enable the Earth Engine API for that project.
3. Install the Earth Engine Python API: `pip install earthengine-api`.
4. In a terminal, run `earthengine authenticate`.
5. Run `earthengine set_project YOUR_GOOGLE_CLOUD_PROJECT_ID`.
6. Restart the app and choose **Google Earth Engine**.

If the API prompts for authentication in a browser, complete the flow with the same account.
GEE access and project registration are subject to Google's current eligibility and terms.

## Architecture and agent-to-agent communication

- `agents/data_agent.py` — Environmental Data Agent. Demo CSV or GEE Sentinel-2 SR Harmonized imagery.
- `agents/risk_agent.py` — Risk Assessment Agent. Computes first-to-latest surface-water area change and risk.
- `agents/report_agent.py` — Monitoring & Reporting Agent. Produces a text report and appends agent events.
- `agents/pipeline.py` — orchestrator passing structured outputs between agents.
- `outputs/agent_bus.csv` — shared CSV event bus. Each agent appends timestamped events and JSON payload.
- `data/reservoir_iq.db` — SQLite database for observations, risk assessments and alerts.
- `data/sample_observations.csv` — bundled demonstration dataset.

The CSV is the inter-agent handoff/audit trail. Agent A writes `DATA_READY`; the orchestrator passes
the observations to Agent B, which writes `RISK_ASSESSED`; Agent C persists and reports the result.
This is a simple synchronous prototype, not a distributed message broker.

## Satellite methodology
Sentinel-2 Surface Reflectance Harmonized imagery is filtered by site, date and cloud percentage.
Scene Classification Layer masks cloud, cirrus, cloud shadow and snow. NDWI is calculated as
(Green - NIR) / (Green + NIR), using B3 and B8. Pixels with NDWI > 0.15 are counted as water
and multiplied by pixel area to estimate surface-water spread in km².

The demo site geometries are circular study areas around approximate coordinates, not official
reservoir boundaries. For a real deployment, replace them with surveyed reservoir polygons.
The demo dataset is illustrative and is not measured/official reservoir data.

## Important interpretation limits
Surface-water spread is not the same as reservoir storage volume or water level. A decline can
reflect seasonality, releases, rainfall, cloud contamination, shoreline geometry or threshold
effects. Operational decisions require validation using gauge levels, bathymetry, inflow/outflow,
rainfall and field observations. This prototype does not claim water-quality measurement.

## Outputs
- Streamlit dashboard and time-series plot
- `outputs/agent_bus.csv` agent-to-agent event log
- `outputs/latest_report.txt` generated report
- `data/reservoir_iq.db` SQLite database
