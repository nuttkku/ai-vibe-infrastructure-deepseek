"""M5: reference monitoring app — Infrastructure -> Application.

A background task polls the CHR (reusing tools/monitor.Poller); the browser
gets the latest snapshot and history from a small JSON API.

    uvicorn app.main:app --reload --port 8000      (run from repo root)
    open http://localhost:8000
"""
from __future__ import annotations

import asyncio
import os
import sys
from collections import deque
from contextlib import asynccontextmanager
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))

from fastapi import FastAPI  # noqa: E402
from fastapi.responses import FileResponse  # noqa: E402

from mikrotik import MikroTik, MikroTikError  # noqa: E402
from monitor import Poller  # noqa: E402

INTERVAL = float(os.getenv("POLL_INTERVAL_SEC", 5))
history: deque[dict] = deque(maxlen=720)  # 1 h at 5 s
alerts: deque[dict] = deque(maxlen=200)
state: dict = {"error": None, "identity": None}


async def poll_loop() -> None:
    poller = Poller(MikroTik())
    while True:
        try:
            if not poller.rates:
                await asyncio.to_thread(poller.refresh_rates)
                state["identity"] = await asyncio.to_thread(poller.mt.identity)
            s = await asyncio.to_thread(poller.sample)
            history.append(s)
            alerts.extend({"ts": s["ts"], "msg": m} for m in s["alerts"])
            state["error"] = None
        except MikroTikError as e:
            state["error"] = str(e)
        except Exception as e:  # never let the background poller die silently
            state["error"] = f"{type(e).__name__}: {e}"
        await asyncio.sleep(INTERVAL)


@asynccontextmanager
async def lifespan(_: FastAPI):
    task = asyncio.create_task(poll_loop())
    yield
    task.cancel()


app = FastAPI(title="CHR Monitor", lifespan=lifespan)


@app.get("/")
def index() -> FileResponse:
    return FileResponse(HERE / "static" / "index.html")


@app.get("/api/latest")
def latest() -> dict:
    return {"identity": state["identity"], "error": state["error"],
            "snapshot": history[-1] if history else None}


@app.get("/api/history")
def get_history(port: str | None = None) -> list[dict]:
    out = []
    for s in history:
        row = {"ts": s["ts"], "cpu": s["cpu"], "temp": s["temp"]}
        if port:
            p = next((p for p in s["ports"] if p["name"] == port), None)
            if p:
                row.update(rx_bps=p["rx_bps"], tx_bps=p["tx_bps"])
        out.append(row)
    return out


@app.get("/api/alerts")
def get_alerts() -> list[dict]:
    return list(reversed(alerts))
