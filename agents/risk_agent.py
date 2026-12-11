
def assess(observations, threshold_pct=25):
    areas = [float(x["water_area_km2"]) for x in observations]
    first, latest = areas[0], areas[-1]
    change = ((latest-first)/first*100) if first else 0.0
    if change <= -2*threshold_pct:
        level = "CRITICAL"
    elif change <= -threshold_pct:
        level = "HIGH"
    elif change <= -threshold_pct/2:
        level = "MEDIUM"
    else:
        level = "LOW"
    explanation = (f"Water spread changed from {first:.2f} km² to {latest:.2f} km² "
                   f"({change:+.1f}%) across {len(areas)} observations. "
                   f"Current classification: {level}.")
    actions = {
      "CRITICAL":["Escalate to the reservoir operations team immediately.","Verify with field-level gauge and recent rainfall data.","Increase monitoring frequency and inspect intake / catchment conditions."],
      "HIGH":["Notify the monitoring team for review.","Compare with rainfall, inflow and release records.","Repeat satellite assessment at the next clear observation."],
      "MEDIUM":["Track the next satellite acquisition.","Review seasonal baseline and recent rainfall."],
      "LOW":["Continue scheduled monitoring.","Maintain the current baseline and reassess when new imagery arrives."]
    }[level]
    return {"change_pct":change,"risk_level":level,"explanation":explanation,"actions":actions}
