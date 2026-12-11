
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "data" / "sample_observations.csv"

SITES = {
 "Bellandur Lake": {"lat":12.9352,"lon":77.6101,"buffer_m":3500},
 "Mettur Reservoir": {"lat":11.8000,"lon":77.8000,"buffer_m":5000},
 "Poondi Reservoir": {"lat":13.1800,"lon":79.9000,"buffer_m":5000}
}

def demo_data(site, start, end):
    df = pd.read_csv(SAMPLE)
    df = df[df.site == site].copy()
    df["date"] = pd.to_datetime(df.date)
    df = df[(df.date >= pd.to_datetime(start)) & (df.date <= pd.to_datetime(end))]
    if df.empty:
        raise ValueError("No sample observations in selected date range.")
    return df[["date","water_area_km2","ndwi"]].assign(date=lambda x:x.date.dt.strftime("%Y-%m-%d")).to_dict("records")

def gee_data(site, start, end):
    import ee
    try:
        ee.Initialize()
    except Exception:
        ee.Authenticate()
        ee.Initialize()
    s = SITES[site]
    point = ee.Geometry.Point([s["lon"], s["lat"]])
    region = point.buffer(s["buffer_m"])
    collection = (ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
        .filterBounds(region).filterDate(start, end)
        .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 35)))
    def extract(img):
        scl = img.select("SCL")
        mask = scl.neq(3).And(scl.neq(8)).And(scl.neq(9)).And(scl.neq(10)).And(scl.neq(11))
        img = img.updateMask(mask)
        ndwi = img.normalizedDifference(["B3","B8"]).rename("NDWI")
        water = ndwi.gt(0.15)
        area = water.multiply(ee.Image.pixelArea()).reduceRegion(
            reducer=ee.Reducer.sum(), geometry=region, scale=20, maxPixels=1e9).get("NDWI")
        mean_ndwi = ndwi.reduceRegion(ee.Reducer.mean(), region, 20, maxPixels=1e9).get("NDWI")
        return ee.Feature(None, {"date":img.date().format("YYYY-MM-dd"),
                                 "water_area_km2":ee.Number(area).divide(1e6),
                                 "ndwi":mean_ndwi})
    features = collection.map(extract).getInfo()["features"]
    rows = []
    for f in features:
        p = f["properties"]
        if p.get("water_area_km2") is not None:
            rows.append({"date":p["date"],"water_area_km2":p["water_area_km2"],"ndwi":p.get("ndwi") or 0})
    if not rows:
        raise ValueError("GEE returned no usable cloud-filtered observations for this date range.")
    return sorted(rows, key=lambda x:x["date"])
