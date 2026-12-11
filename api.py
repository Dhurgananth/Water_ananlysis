
import os
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
from agents.pipeline import run_pipeline
from agents.storage import init_db

app = FastAPI(
    title="ReservoirIQ API",
    description="Reservoir monitoring and agent orchestration API",
    version="1.0"
)

API_KEY = os.getenv("RESERVOIR_API_KEY", "change-this-secret")


class MonitoringRequest(BaseModel):
    site: str = "Bellandur Lake"
    start: str = "2024-01-01"
    end: str = "2025-03-31"
    mode: str = "Demo dataset"
    threshold: int = 25


@app.get("/")
def health():
    return {
        "status": "online",
        "application": "ReservoirIQ"
    }


@app.post("/monitor")
def monitor(
    request: MonitoringRequest,
    x_api_key: str = Header(default="")
):
    if x_api_key != API_KEY:
        raise HTTPException(
            status_code=401,
            detail="Invalid API key"
        )

    if request.site not in [
        "Bellandur Lake",
        "Mettur Reservoir",
        "Poondi Reservoir"
    ]:
        raise HTTPException(
            status_code=400,
            detail="Unknown reservoir"
        )

    if request.mode not in [
        "Demo dataset",
        "Google Earth Engine"
    ]:
        raise HTTPException(
            status_code=400,
            detail="Invalid data source"
        )

    if request.start >= request.end:
        raise HTTPException(
            status_code=400,
            detail="Start date must be before end date"
        )

    try:
        init_db()

        result = run_pipeline(
            request.site,
            request.start,
            request.end,
            request.mode,
            request.threshold
        )

        return {
            "status": "success",
            "site": request.site,
            "summary": result["summary"],
            "risk": result["risk"],
            "observations": result["observations"],
            "report": result["report"]
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
