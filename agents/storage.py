
import sqlite3
from pathlib import Path
DB = Path(__file__).resolve().parents[1] / "data" / "reservoir_iq.db"

def connect():
    return sqlite3.connect(DB)

def init_db():
    with connect() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS observations(
          id INTEGER PRIMARY KEY AUTOINCREMENT, site TEXT, date TEXT,
          water_area_km2 REAL, ndwi REAL, source TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS assessments(
          id INTEGER PRIMARY KEY AUTOINCREMENT, site TEXT, date TEXT,
          change_pct REAL, risk_level TEXT, explanation TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS alerts(
          id INTEGER PRIMARY KEY AUTOINCREMENT, site TEXT, date TEXT,
          risk_level TEXT, message TEXT, acknowledged INTEGER DEFAULT 0,
          created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        """)

def save_run(site, observations, risk, source):
    with connect() as c:
        for row in observations:
            c.execute("INSERT INTO observations(site,date,water_area_km2,ndwi,source) VALUES(?,?,?,?,?)",
                      (site,row["date"],row["water_area_km2"],row["ndwi"],source))
        c.execute("INSERT INTO assessments(site,date,change_pct,risk_level,explanation) VALUES(?,?,?,?,?)",
                  (site,observations[-1]["date"],risk["change_pct"],risk["risk_level"],risk["explanation"]))
        if risk["risk_level"] in ("HIGH","CRITICAL"):
            c.execute("INSERT INTO alerts(site,date,risk_level,message) VALUES(?,?,?,?)",
                      (site,observations[-1]["date"],risk["risk_level"],risk["explanation"]))

def load_history():
    with connect() as c:
        return c.execute("SELECT site,date,change_pct,risk_level,created_at FROM assessments ORDER BY id DESC").fetchall()
