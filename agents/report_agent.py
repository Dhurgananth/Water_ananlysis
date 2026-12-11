
from pathlib import Path
from datetime import datetime
import json

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
BUS = OUT / "agent_bus.csv"

def communicate(agent, event, payload):
    import pandas as pd
    row = {"timestamp":datetime.utcnow().isoformat()+"Z","agent":agent,
           "event":event,"payload_json":json.dumps(payload, default=str)}
    frame = pd.DataFrame([row])
    if BUS.exists():
        frame.to_csv(BUS, mode="a", header=False, index=False)
    else:
        frame.to_csv(BUS, index=False)

def make_report(site, observations, risk, source):
    return f"""RESERVOIRIQ MONITORING REPORT
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Waterbody: {site}
Data source: {source}

OBSERVATIONS
First observation: {observations[0]['date']} | {observations[0]['water_area_km2']:.2f} km2
Latest observation: {observations[-1]['date']} | {observations[-1]['water_area_km2']:.2f} km2
Number of observations: {len(observations)}

RISK ASSESSMENT
Risk level: {risk['risk_level']}
Change: {risk['change_pct']:+.1f}%
{risk['explanation']}

RECOMMENDED ACTIONS
""" + "\n".join("- "+a for a in risk["actions"]) + """

LIMITATIONS
NDWI-derived water spread is an estimate. It does not directly measure reservoir depth,
stored volume, inflow, outflow or water quality. Cloud, shadow, mixed pixels and threshold
selection can affect results. Validate operational decisions with gauge and field data.
"""
