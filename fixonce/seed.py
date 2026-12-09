"""Seed the FixOnce datapack: knowledge docs + historical memories.

Run: python -m fixonce.seed  (from the project root, venv active)
Idempotent-ish: recreates the datapack fresh each run for a deterministic demo.
"""
import asyncio
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fixonce.meko_client import MekoClient

DATAPACK = "fixonce-support"
KB_DIR = os.path.join(os.path.dirname(__file__), "data", "knowledge")

HISTORICAL_MEMORIES = [
    ("fixonce:sinta",
     "FIX: merchant QRIS code not scanning — regenerate the QR code in the dashboard; "
     "wallet apps cache the old code for up to 1 hour. (Ticket T-0987, Warung Kopi Aroma)"),
    ("fixonce:sinta",
     "FIX: settlement delayed for a merchant — the settlement bank account number had a "
     "wrong digit; fixing the number unblocked the batch. Always verify the account "
     "number first. (Ticket T-0994, Toko Berkah Jaya)"),
    ("fixonce:raka",
     "FIX: webhook deliveries marked failed with HTTP 0 — the merchant server never "
     "answered (DNS timeout). Re-send from the delivery log; do not ask the customer "
     "to re-pay. (Ticket T-1002, Kopi Senja)"),
]

# One of these stays PRIVATE (governance demo: not every memory is shared).
PRIVATE_MEMORY = (
    "fixonce:sinta",
    "NOTE (private): merchant MCH-2210 asked for a fee exception while their dispute "
    "rate is under review. Do NOT promise fee changes — escalate to the partnerships "
    "lead first. (Ticket T-1011)")

HISTORICAL_CONVERSATION = (
    "T-0987: QRIS code not scanning",
    "Merchant Warung Kopi Aroma reported customers could not scan their QRIS code. "
    "Sinta found the cached-code issue, regenerated the code, and the merchant confirmed "
    "payments worked again within the hour.")


async def seed():
    meko = MekoClient()
    await meko.connect()
    try:
        boot = await meko.conversation_create(session_id="fixonce-bootstrap", title="bootstrap")
        boot_id = boot["id"]
        # Recreate datapack for a deterministic demo
        existing = await meko.datapack_list(boot_id)
        items = existing if isinstance(existing, list) else []
        for dp in items:
            if isinstance(dp, dict) and dp.get("datapack_name") == DATAPACK:
                print(f"deleting old datapack {dp.get('datapack_id')}")
                await meko.call("datapack_delete",
                                {"conversation_id": boot_id,
                                 "datapack_id": dp["datapack_id"]})
        dp = await meko.datapack_create(boot_id, DATAPACK)
        dpid = dp.get("datapack_id") if isinstance(dp, dict) else None
        print(f"datapack: {dpid}")
        conv = await meko.conversation_create(datapack_id=dpid, session_id="fixonce-seed",
                                              title="seeding")
        cid = conv["id"]
        # Knowledge base
        for fname in sorted(os.listdir(KB_DIR)):
            if not fname.endswith(".md"):
                continue
            data = open(os.path.join(KB_DIR, fname), "rb").read()
            print(f"uploading {fname} ({len(data)} bytes)...")
            res = await meko.knowledgebase_upload(cid, fname, data, dpid, "fixonce:seed")
            print(f"  -> {json.dumps(res)[:200]}")
            await asyncio.sleep(1)
        # Historical memories (two shared via promotion, one stays private)
        mem_ids = []
        for agent_id, text in HISTORICAL_MEMORIES:
            r = await meko.memory_add(cid, text, dpid, agent_id)
            mid = (r.get("results") or [{}])[0].get("id")
            mem_ids.append(mid)
            print(f"memory {str(mid)[:8]}: {text[:60]}...")
        r = await meko.memory_add(cid, PRIVATE_MEMORY[1], dpid, PRIVATE_MEMORY[0])
        print(f"private memory kept unpromoted: {str((r.get('results') or [{}])[0].get('id'))[:8]}")
        # Promote the first two fixes to shared knowledge
        print("promoting historical fixes to shared knowledge...")
        pr = await meko.memory_promote(cid, [m for m in mem_ids[:2] if m], dpid, "fixonce:sinta")
        print(f"  -> {json.dumps(pr)[:200]}")
        # Historical conversation (so conversation search has something)
        await meko.conversation_add_message(
            cid, "Customer: our QRIS code cannot be scanned.",
            HISTORICAL_CONVERSATION[1],
            reasoning="Known cached-code issue; regenerate the QR.",
            plan=["Search shared context", "Regenerate QR code", "Confirm with merchant"],
            datapack_id=dpid, agent_id="fixonce:sinta")
        metrics = await meko.datapack_metrics(cid, dpid)
        print("METRICS:", json.dumps(metrics)[:400])
        with open(os.path.join(os.path.dirname(__file__), "datapack.json"), "w") as f:
            json.dump({"datapack_id": dpid, "name": DATAPACK}, f)
        print("seed done.")
        return dpid
    finally:
        await meko.close()


if __name__ == "__main__":
    asyncio.run(seed())
