from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates

from .core import analyze_issues


BASE_DIR = Path(__file__).resolve().parent
TEMPLATES = Jinja2Templates(directory=str(BASE_DIR / "templates"))

app = FastAPI(title="Issue Triage Radar", version="0.1.0")


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return TEMPLATES.TemplateResponse("home.html", {"request": request})


@app.post("/analyze")
async def analyze(
    request: Request,
    issues_file: UploadFile = File(...),
    threshold: float = Form(0.55),
    top_k: int = Form(20),
):
    raw = await issues_file.read()
    try:
        payload: Any = json.loads(raw.decode("utf-8"))
    except Exception as e:  # noqa: BLE001
        return JSONResponse({"error": f"Invalid JSON: {e}"}, status_code=400)

    try:
        report = analyze_issues(payload, threshold=threshold, top_k=top_k)
    except Exception as e:  # noqa: BLE001
        return JSONResponse({"error": str(e)}, status_code=400)

    # If browser accepts HTML, render a simple results page; otherwise return JSON.
    accept = request.headers.get("accept", "")
    if "text/html" in accept:
        return TEMPLATES.TemplateResponse(
            "results.html",
            {
                "request": request,
                "report": report,
                "report_json": json.dumps(report, ensure_ascii=False, indent=2),
            },
        )

    return JSONResponse(report)
