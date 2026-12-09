"""FixOnce demo scenario — the story the video tells.

Act 1  T-1041 (novel): Raka triages, Sinta solves, TEACHES Meko (private memory
       + runbook artifact + trace), then promotes the memory to shared knowledge.
Act 2  T-1042 (repeat, next day): Bima, a first-day agent with zero local
       knowledge, resolves it purely from the shared memory.
Act 3  T-1043 (gap): Raka finds nothing (low relevance) — Meko names the gap,
       the missing doc is ingested, re-search jumps, Sinta resolves.

Run: python -m fixonce.demo  (or POST /api/demo/run)
"""
import asyncio
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fixonce.agents import Agent, triage, resolve, resolve_from_memory, close_gap
from fixonce.llm import make_provider
from fixonce.meko_client import MekoClient
from fixonce.store import Store

TICKETS = [
    {"id": "T-1041", "customer": "Warung Bu Tini (MCH-1187)", "channel": "WhatsApp",
     "subject": "QRIS payment stuck at 'processing' for 2 hours",
     "body": "Customer paid Rp 87,500 via QRIS at 10:15. Money left their account but our "
             "dashboard still shows 'processing' after 2 hours. Customer is waiting in the shop."},
    {"id": "T-1042", "customer": "Toko Kelontong Sari (MCH-2044)", "channel": "Email",
     "subject": "QRIS payment stuck at 'processing' since this morning",
     "body": "A customer paid Rp 142,000 via QRIS at 08:40. The payment shows 'processing' "
             "and never settles. Please help, the customer is upset."},
    {"id": "T-1043", "customer": "Budi Santoso (customer, not merchant)", "channel": "Chat",
     "subject": "Refund to a different bank account — old account closed",
     "body": "I paid with my old BCA account which is now closed. The merchant approved my "
             "refund, but where will the money go? Can it go to my new BRI account instead?"},
]


async def run_demo(store: Store, meko: MekoClient, llm, dpid: str, kb_tokens: int,
                   emit=None):
    def log(agent, kind, text, data=None):
        store.log(agent, kind, text, data or {})
        print(f"[{agent}] {kind}: {text}", flush=True)

    raka = Agent("Raka", "fixonce:raka", meko, llm, store, dpid, kb_tokens)
    sinta = Agent("Sinta", "fixonce:sinta", meko, llm, store, dpid, kb_tokens)
    bima = Agent("Bima", "fixonce:bima", meko, llm, store, dpid, kb_tokens)

    for t in TICKETS:
        store.add_ticket(t["id"], t["customer"], t["channel"], t["subject"], t["body"])
    store.set_meta("demo_started", str(time.time()))

    # ---- Act 1: T-1041, novel issue -------------------------------------------
    log("DEMO", "act", "ACT 1 — T-1041: a novel issue. Sinta solves it once, then TEACHES Meko.")
    t = TICKETS[0]
    cat, res, score, conv = await triage(raka, t)
    out = await resolve(sinta, t, conv, res, score)
    # Governance: private memory -> promoted to shared knowledge
    if out.get("memory_id"):
        log("Sinta", "meko:promote",
            "promoting the private fix to shared knowledge — every agent can use it now",
            {"ticket": t["id"]})
        await meko.memory_promote(conv, [out["memory_id"]], dpid, "fixonce:sinta")
        log("Sinta", "meko:promoted",
            "memory promoted: it is now collective knowledge in the datapack",
            {"ticket": t["id"]})
    await asyncio.sleep(1)

    # ---- Act 2: T-1042, repeat — Bima, first day ------------------------------
    log("DEMO", "act", "ACT 2 — T-1042: same issue, next day. Bima is on his FIRST day — "
                       "zero local knowledge. Everything he knows comes from Meko.")
    t = TICKETS[1]
    await resolve_from_memory(bima, t)
    await asyncio.sleep(1)

    # ---- Act 3: T-1043, the gap ----------------------------------------------
    log("DEMO", "act", "ACT 3 — T-1043: a question Meko cannot answer yet. "
                       "Watch the self-learning loop close the gap.")
    t = TICKETS[2]
    cat, res, score, conv = await triage(raka, t)
    if score < 0.5:
        gap_doc = os.path.join(os.path.dirname(__file__), "data", "gap-docs",
                               "refund-exceptions.md")
        res, score = await close_gap(
            sinta, t, conv,
            "no memory or document about refunds to a different bank account "
            f"(top relevance {score:.2f})",
            "refund-exceptions.md", open(gap_doc, "rb").read())
    await resolve(sinta, t, conv, res, score)
    store.set_meta("demo_finished", str(time.time()))
    log("DEMO", "done", "Demo complete. See the metrics panel for the token comparison.")
    return True


async def main():
    store = Store(os.path.join(os.path.dirname(__file__), "fixonce.db"))
    store.clear()
    dp = json.load(open(os.path.join(os.path.dirname(__file__), "datapack.json")))
    dpid = dp["datapack_id"]
    llm = make_provider()
    print(f"LLM provider: {llm.name}")
    meko = MekoClient()
    await meko.connect()
    try:
        # Baseline: tokens of the whole knowledge base (what stuffing would send)
        conv = await meko.conversation_create(datapack_id=dpid, session_id="fixonce-demo",
                                              title="demo")
        metrics = await meko.datapack_metrics(conv["id"], dpid)
        kb_tokens = (metrics or {}).get("context_size", {}).get("tokens", 26000)
        print(f"KB tokens (stuffing baseline): {kb_tokens}")
        await run_demo(store, meko, llm, dpid, kb_tokens)
        # Final metrics
        m2 = await meko.datapack_metrics(conv["id"], dpid)
        print("FINAL MEKO METRICS:", json.dumps(m2)[:500])
        for t in store.list_tickets():
            base = t["tokens_baseline"] or 0
            used = t["tokens_meko"] or 0
            saved = round(100 * (1 - used / base), 1) if base else 0
            print(f"{t['id']}: {t['assignee']} resolved · context {used} vs {base} tokens "
                  f"({saved}% saved) · {t['status']}")
    finally:
        await meko.close()


if __name__ == "__main__":
    asyncio.run(main())
