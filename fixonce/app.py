"""FixOnce web app: FastAPI + static dashboard + demo runner.

Run:  ./run.sh   (starts Meko if needed, seeds, serves on :8899)
"""
import asyncio
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from fixonce.agents import DATAPACK_NAME
from fixonce.demo import run_demo
from fixonce.llm import make_provider
from fixonce.meko_client import MekoClient
from fixonce.store import Store

BASE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE, "fixonce.db")

app = FastAPI(title="FixOnce — Never Solve It Twice")
app.mount("/static", StaticFiles(directory=os.path.join(BASE, "static")), name="static")

state = {"meko": None, "llm": None, "dpid": None, "kb_tokens": 26000,
         "sys_conv": None, "demo_running": False, "cache": {}, "cache_ts": 0}


def store():
    return Store(DB_PATH)


@app.on_event("startup")
async def startup():
    st = store()
    dp_file = os.path.join(BASE, "datapack.json")
    if os.path.exists(dp_file):
        state["dpid"] = json.load(open(dp_file))["datapack_id"]
    state["llm"] = make_provider()
    meko = MekoClient()
    await meko.connect()
    state["meko"] = meko
    if state["dpid"]:
        conv = await meko.conversation_create(datapack_id=state["dpid"],
                                              session_id="fixonce-app", title="app")
        state["sys_conv"] = conv["id"]
        m = await meko.datapack_metrics(conv["id"], state["dpid"])
        state["kb_tokens"] = (m or {}).get("context_size", {}).get("tokens", 26000)
    print(f"[app] dpid={state['dpid']} kb_tokens={state['kb_tokens']} "
          f"llm={state['llm'].name}", flush=True)


@app.on_event("shutdown")
async def shutdown():
    if state["meko"]:
        await state["meko"].close()


@app.get("/")
async def index():
    return FileResponse(os.path.join(BASE, "static", "index.html"))


async def meko_snapshot():
    """Cached Meko reads (memories, promoted, metrics, conversations)."""
    now = time.time()
    if now - state["cache_ts"] < 5 and state["cache"]:
        return state["cache"]
    meko, dpid, conv = state["meko"], state["dpid"], state["sys_conv"]
    snap = {"memories": [], "promoted": [], "metrics": None, "conversations": 0}
    if meko and dpid and conv:
        try:
            mem = await meko.memory_get_all(conv, dpid)
            snap["memories"] = (mem or {}).get("memories", [])
        except Exception as e:
            print("memories err", e)
        try:
            prom = await meko.call("memory_get_all",
                                   {"conversation_id": conv, "datapack_id": dpid,
                                    "promoted": True})
            snap["promoted"] = (prom or {}).get("promoted_memories", []) or \
                (prom or {}).get("memories", [])
        except Exception as e:
            print("promoted err", e)
        try:
            snap["metrics"] = await meko.datapack_metrics(conv, dpid)
        except Exception as e:
            print("metrics err", e)
        try:
            convs = await meko.conversation_list(conv, dpid, limit=100)
            snap["conversations"] = len((convs or {}).get("conversations", convs or [])) \
                if isinstance(convs, dict) else len(convs or [])
        except Exception:
            pass
    state["cache"] = snap
    state["cache_ts"] = now
    return snap


@app.get("/api/state")
async def api_state():
    st = store()
    tickets = st.list_tickets()
    events = st.events(limit=120)
    total_base = sum(t["tokens_baseline"] or 0 for t in tickets)
    total_used = sum(t["tokens_meko"] or 0 for t in tickets)
    saved_pct = round(100 * (1 - total_used / total_base), 1) if total_base else 0
    snap = await meko_snapshot()
    return {
        "provider": state["llm"].name if state["llm"] else "?",
        "datapack": DATAPACK_NAME,
        "dpid": state["dpid"],
        "demo_running": state["demo_running"],
        "tickets": tickets,
        "events": events,
        "totals": {"baseline": total_base, "used": total_used, "saved_pct": saved_pct,
                   "resolved": sum(1 for t in tickets if t["status"] == "resolved")},
        "meko": snap,
    }


@app.post("/api/demo/run")
async def api_demo_run():
    if state["demo_running"]:
        return JSONResponse({"ok": False, "error": "demo already running"}, status_code=409)
    if not state["meko"] or not state["dpid"]:
        return JSONResponse({"ok": False, "error": "meko/datapack not ready"}, status_code=503)

    async def _run():
        state["demo_running"] = True
        try:
            st = store()
            await run_demo(st, state["meko"], state["llm"], state["dpid"],
                           state["kb_tokens"])
        finally:
            state["demo_running"] = False
            state["cache_ts"] = 0

    asyncio.create_task(_run())
    return {"ok": True}


@app.post("/api/reset")
async def api_reset():
    if state["demo_running"]:
        return JSONResponse({"ok": False, "error": "demo running"}, status_code=409)
    st = store()
    st.clear()
    state["cache_ts"] = 0
    return {"ok": True}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("fixonce.app:app", host="127.0.0.1", port=8899, log_level="warning")
