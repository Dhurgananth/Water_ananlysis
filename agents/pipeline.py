
from agents.data_agent import demo_data, gee_data
from agents.risk_agent import assess
from agents.report_agent import communicate, make_report
from agents.storage import save_run, init_db
from pathlib import Path

def run_pipeline(site, start, end, mode, threshold):
    init_db()
    source = "Google Earth Engine Sentinel-2" if mode == "Google Earth Engine" else "Bundled sample dataset"
    communicate("Environmental Data Agent","DATA_REQUEST",{"site":site,"start":start,"end":end,"source":source})
    observations = gee_data(site,start,end) if mode == "Google Earth Engine" else demo_data(site,start,end)
    communicate("Environmental Data Agent","DATA_READY",{"site":site,"count":len(observations),"observations":observations})
    risk = assess(observations,threshold)
    communicate("Risk Assessment Agent","RISK_ASSESSED",{"site":site,**risk})
    save_run(site,observations,risk,source)
    report = make_report(site,observations,risk,source)
    Path(__file__).resolve().parents[1].joinpath("outputs","latest_report.txt").write_text(report,encoding="utf-8")
    communicate("Monitoring & Reporting Agent","REPORT_CREATED",{"site":site,"risk":risk["risk_level"],"report":"outputs/latest_report.txt"})
    return {"observations":observations,"risk":risk,"summary":{
        "latest_area_km2":float(observations[-1]["water_area_km2"]),
        "change_pct":risk["change_pct"],"risk_level":risk["risk_level"],
        "observations":len(observations)},"report":report}
