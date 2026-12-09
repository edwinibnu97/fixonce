"""FixOnce agents: Raka (triage), Sinta (resolver), Bima (new hire).

Every agent talks to the SAME Meko datapack through MCP. Each agent keeps its
own Meko conversation per ticket, so the decision trace shows who did what.
The only thing agents share is the datapack — that is the whole point.
"""
import asyncio
import json
import time

DATAPACK_NAME = "fixonce-support"


def _best_score(search_res):
    """Highest relevance score across all buckets of a context_search result."""
    best = 0.0
    try:
        results = search_res.get("results", {}) if isinstance(search_res, dict) else {}
        for bucket in ("memory", "knowledge_base"):
            for hit in results.get(bucket) or []:
                s = hit.get("score", hit.get("rerank_score", 0)) or 0
                best = max(best, float(s))
        conv = results.get("conversation") or {}
        for hit in conv.get("hits") or []:
            s = hit.get("score", 0) or 0
            best = max(best, float(s))
    except Exception:
        pass
    return best


def _hits_text(search_res, limit=3):
    """Flatten the top hits into readable text for the LLM prompt."""
    out = []
    try:
        results = search_res.get("results", {}) if isinstance(search_res, dict) else {}
        for bucket in ("memory", "knowledge_base"):
            for hit in (results.get(bucket) or [])[:limit]:
                txt = hit.get("memory") or hit.get("chunk_text") or hit.get("text") or ""
                s = hit.get("score", hit.get("rerank_score", 0)) or 0
                out.append(f"[{bucket} score={float(s):.2f}] {txt}")
        conv = results.get("conversation") or {}
        for hit in (conv.get("hits") or [])[:limit]:
            txt = hit.get("text") or hit.get("output") or ""
            if txt:
                out.append(f"[conversation] {txt}")
    except Exception:
        pass
    return "\n".join(out) or "(no matching context found)"


class Agent:
    def __init__(self, name, agent_id, meko, llm, store, datapack_id, kb_tokens):
        self.name = name
        self.agent_id = agent_id
        self.meko = meko
        self.llm = llm
        self.store = store
        self.datapack_id = datapack_id
        self.kb_tokens = kb_tokens  # tokens of the whole knowledge base (stuffing baseline)

    def emit(self, kind, text, data=None):
        self.store.log(self.name, kind, text, data or {})
        print(f"[{self.name}] {kind}: {text}", flush=True)

    async def conversation(self, ticket_id):
        conv = await self.meko.conversation_create(
            datapack_id=self.datapack_id,
            session_id=f"{self.agent_id}:{ticket_id}",
            title=f"{self.name} on {ticket_id}")
        if not isinstance(conv, dict) or "id" not in conv:
            raise RuntimeError(f"Meko conversation_create failed: {conv}")
        return conv["id"]

    async def search(self, conv_id, query, ticket_id):
        self.emit("meko:context_search", f'context_search("{query}")', {"ticket": ticket_id})
        res = await self.meko.context_search(conv_id, query, self.datapack_id, self.agent_id)
        score = _best_score(res)
        saved = (res or {}).get("token_savings", {}) or {}
        sent = saved.get("tokens_sent")
        if sent is None:
            sent = sum((v or {}).get("tokens_sent", 0) for v in saved.values()
                       if isinstance(v, dict))
        self.emit("meko:result",
                  f"top relevance {score:.2f} · Meko sent {sent} tokens "
                  f"(saved {saved.get('tokens_saved', '?')})",
                  {"ticket": ticket_id, "score": score, "token_savings": saved})
        return res, score

    async def trace(self, conv_id, ticket_id, user_text, answer, reasoning, plan, tokens):
        await self.meko.conversation_add_message(
            conv_id, user_text, answer, reasoning=reasoning, plan=plan,
            metadata={"ticket": ticket_id, "agent": self.name, "tokens": tokens},
            datapack_id=self.datapack_id, agent_id=self.agent_id)
        self.emit("meko:trace", "decision trace written to Meko (reasoning + plan + tokens)",
                  {"ticket": ticket_id})


async def triage(agent: Agent, ticket: dict):
    """Raka: search Meko first, then classify. Returns (category, search_res, score)."""
    conv = await agent.conversation(ticket["id"])
    query = f"{ticket['subject']} {ticket['body']}"
    res, score = await agent.search(conv, query, ticket["id"])
    ctx = _hits_text(res)
    prompt = (f"Ticket {ticket['id']} from {ticket['customer']}:\n"
              f"Subject: {ticket['subject']}\nBody: {ticket['body']}\n\n"
              f"Shared context from Meko (relevance top {score:.2f}):\n{ctx}\n\n"
              "Classify this ticket. Reply in exactly this format:\n"
              "CATEGORY: <payments/qris-settlement | payments/refund | general>\n"
              "CONFIDENCE: <0-1>\nSUMMARY: <one line>\nNEXT: <one line>")
    out = await agent.llm.generate(
        "You are Raka, a support triage agent for NusaPay, an Indonesian payment company. "
        "Be concise and follow the format exactly.", prompt)
    agent.emit("llm:triage", out["text"].split("\n")[0], {"ticket": ticket["id"]})
    cat = "general"
    for line in out["text"].splitlines():
        if line.startswith("CATEGORY:"):
            cat = line.split(":", 1)[1].strip()
    agent.store.update_ticket(ticket["id"], category=cat, assignee="Raka")
    return cat, res, score, conv


async def resolve(agent: Agent, ticket: dict, conv_id, prior_res=None, prior_score=0.0):
    """Sinta: solve a novel issue, then TEACH Meko (memory + artifact + trace)."""
    query = f"{ticket['subject']} {ticket['body']}"
    if prior_res is None:
        prior_res, prior_score = await agent.search(conv_id, query, ticket["id"])
    # Knowledge base deep search (hybrid) for the runbook details
    kb = await agent.meko.knowledgebase_search(conv_id, query, agent.datapack_id, agent_id=agent.agent_id)
    kb_text = _hits_text({"results": {"knowledge_base": kb.get("results", []) if isinstance(kb, dict) else []}})
    agent.emit("meko:kb_search", "knowledgebase_search: runbook passages retrieved",
               {"ticket": ticket["id"]})
    ctx = _hits_text(prior_res)
    slice_tokens = agent.llm.count_tokens(ctx + "\n" + kb_text)
    agent.emit("meko:slice", f"context slice sent to LLM: {slice_tokens} tokens "
               f"(whole knowledge base: {agent.kb_tokens})",
               {"ticket": ticket["id"], "slice_tokens": slice_tokens,
                "baseline_tokens": agent.kb_tokens})
    prompt = (f"Ticket {ticket['id']} from {ticket['customer']}:\n"
              f"Subject: {ticket['subject']}\nBody: {ticket['body']}\n\n"
              f"Shared memory (top relevance {prior_score:.2f}):\n{ctx}\n\n"
              f"Knowledge base passages:\n{kb_text}\n\n"
              "Resolve the ticket. Reply in exactly this format:\n"
              "RESOLUTION: <what to do, with concrete steps>\n"
              "STEPS: <numbered steps>\n"
              "CUSTOMER_REPLY: <short reply in the customer's language (Bahasa Indonesia)>")
    out = await agent.llm.generate(
        "You are Sinta, a senior support resolver for NusaPay. Use the shared context; "
        "never tell a customer to pay twice. Follow the format exactly.", prompt)
    text = out["text"]
    agent.emit("llm:resolve", "resolution drafted from shared context",
               {"ticket": ticket["id"], "tokens": out["total_tokens"]})
    # Teach Meko: private memory first (governed: not shared until promoted)
    resolution = text.split("CUSTOMER_REPLY:")[0].replace("RESOLUTION:", "").strip()
    mem = await agent.meko.memory_add(
        conv_id, f"FIX for ticket {ticket['id']} ({ticket['subject']}): {resolution}",
        agent.datapack_id, agent.agent_id,
        metadata={"ticket": ticket["id"], "category": ticket.get("category", "")})
    mem_id = None
    try:
        mem_id = (mem.get("results") or [{}])[0].get("id")
    except Exception:
        pass
    agent.emit("meko:memory_add", f"fix saved as private memory (id {str(mem_id)[:8]}…)",
               {"ticket": ticket["id"], "memory_id": mem_id})
    # Versioned runbook artifact
    art = await agent.meko.artifact_put(
        conv_id, f"runbook-{ticket['id']}.md",
        f"# Runbook — {ticket['subject']}\n\nTicket: {ticket['id']}\nCustomer: {ticket['customer']}\n\n"
        f"## Resolution\n{resolution}\n".encode(),
        "text/markdown", agent.datapack_id, agent.agent_id)
    agent.emit("meko:artifact_put", "runbook artifact stored (versioned, retrievable whole)",
               {"ticket": ticket["id"]})
    # Decision trace
    await agent.trace(conv_id, ticket["id"], query, text,
                      reasoning=f"Top Meko relevance was {prior_score:.2f}; used shared memory + KB runbook.",
                      plan=["Search shared context in Meko", "Check knowledge base runbook",
                            "Draft resolution", "Save fix as memory + runbook artifact"],
                      tokens=out["total_tokens"])
    agent.store.update_ticket(ticket["id"], status="resolved", assignee="Sinta",
                              resolution=resolution, tokens_meko=slice_tokens,
                              tokens_baseline=agent.kb_tokens, resolved_at=time.time())
    return {"memory_id": mem_id, "tokens": slice_tokens, "text": text}


async def resolve_from_memory(agent: Agent, ticket: dict):
    """Bima: brand-new agent, zero local knowledge. Resolves purely from Meko."""
    conv = await agent.conversation(ticket["id"])
    query = f"{ticket['subject']} {ticket['body']}"
    res, score = await agent.search(conv, query, ticket["id"])
    ctx = _hits_text(res)
    slice_tokens = agent.llm.count_tokens(ctx)
    agent.emit("meko:slice", f"context slice sent to LLM: {slice_tokens} tokens "
               f"(whole knowledge base: {agent.kb_tokens})",
               {"ticket": ticket["id"], "slice_tokens": slice_tokens,
                "baseline_tokens": agent.kb_tokens})
    prompt = (f"You are Bima, a support agent on your FIRST day at NusaPay. You have no prior "
              f"knowledge. Ticket {ticket['id']} from {ticket['customer']}:\n"
              f"Subject: {ticket['subject']}\nBody: {ticket['body']}\n\n"
              f"Everything you know comes from the shared context below (top relevance {score:.2f}):\n{ctx}\n\n"
              "Resolve the ticket using ONLY that shared context. Reply in exactly this format:\n"
              "RESOLUTION: <what to do, with concrete steps>\n"
              "STEPS: <numbered steps>\n"
              "CUSTOMER_REPLY: <short reply in Bahasa Indonesia>\n"
              "SOURCE: <which shared memory or document you used>")
    out = await agent.llm.generate(
        "You are Bima, a first-day support agent. You only know what the shared memory tells "
        "you. If the context is empty, say so honestly. Follow the format exactly.", prompt)
    text = out["text"]
    agent.emit("llm:resolve", f"resolved from shared memory alone (relevance {score:.2f})",
               {"ticket": ticket["id"], "tokens": out["total_tokens"], "score": score})
    resolution = text.split("CUSTOMER_REPLY:")[0].replace("RESOLUTION:", "").strip()
    await agent.trace(conv, ticket["id"], query, text,
                      reasoning=f"First day, no local knowledge. Shared memory relevance {score:.2f}.",
                      plan=["Search shared context in Meko", "Apply the shared fix",
                            "Reply to customer"],
                      tokens=out["total_tokens"])
    agent.store.update_ticket(ticket["id"], status="resolved", assignee="Bima",
                              resolution=resolution, tokens_meko=slice_tokens,
                              tokens_baseline=agent.kb_tokens, resolved_at=time.time())
    return {"tokens": slice_tokens, "score": score, "text": text}


async def close_gap(agent: Agent, ticket: dict, conv_id, gap_text: str, doc_name: str, doc_bytes: bytes):
    """Self-learning loop: a low-relevance search says what is missing; ingest it; re-search."""
    agent.emit("meko:gap", f"gap detected: {gap_text}", {"ticket": ticket["id"]})
    await agent.meko.knowledgebase_upload(conv_id, doc_name, doc_bytes,
                                          agent.datapack_id, agent.agent_id)
    agent.emit("meko:ingest", f"missing document ingested into knowledge base: {doc_name}",
               {"ticket": ticket["id"]})
    await asyncio.sleep(2)  # let indexing catch up
    res, score = await agent.search(conv_id, f"{ticket['subject']} {ticket['body']}", ticket["id"])
    agent.emit("meko:gap_closed", f"re-search after ingest: relevance now {score:.2f}",
               {"ticket": ticket["id"], "score": score})
    return res, score
