# FixOnce — Never Solve It Twice

**ContextCon 2026 · Theme 02: Agentic Support · Built on [Meko](https://mekodata.ai) by YugabyteDB**

One agent fixes it. Every agent remembers it.

> A support team where a fix learned on Monday is never re-derived on Tuesday.
> Three agents — Raka (triage), Sinta (resolver), Bima (first-day new hire) — share
> **one Meko datapack**. No agent keeps a private copy of what another agent learned.

🎥 **Demo video:** [fixonce-demo.mp4 (78 s, in this repo)](video/fixonce-demo.mp4) — YouTube link to be added after upload (see [`SUBMISSION.md`](SUBMISSION.md)).

## The problem

Support agents re-solve the same issues over and over. Each agent keeps its own
history, so the team pays the full reasoning + token cost every single time — and
the customer gets a slower, less consistent answer.

## The idea

Give the whole support desk **one shared memory** — a Meko datapack — and make
every agent read and write it through a single MCP endpoint:

| Agent | Role | What it does with Meko |
|---|---|---|
| **Raka** | Triage | `context_search` first, then classifies and routes |
| **Sinta** | Resolver | Solves novel issues, then **teaches** Meko: private memory + versioned runbook artifact + decision trace, then **promotes** the memory to shared knowledge |
| **Bima** | New hire | First day, zero local knowledge — resolves repeat tickets **purely from shared memory** |

A fourth behaviour closes the loop: when `context_search` comes back with low
relevance, the agent names the gap, ingests the missing document into the
knowledge base, and re-searches. **The system learns.**

## The demo (3 acts, ~2 minutes)

**Act 1 — Solve it once.** Ticket T-1041: a QRIS payment stuck at `processing`.
Sinta resolves it from the runbook, saves the fix as a private memory, stores a
versioned runbook artifact, writes a decision trace (reasoning + plan + tokens),
and promotes the memory to shared knowledge.

**Act 2 — Never solve it twice.** Ticket T-1042, next day, same issue, different
customer. Bima — first day, no local knowledge — finds Sinta's fix at **0.98
relevance** and resolves it in seconds.

**Act 3 — Close the gap.** Ticket T-1043: a refund to a *different* bank account.
Top relevance **0.32** — Meko cannot answer. The gap is named, the missing
document is ingested into the knowledge base, and the re-search jumps to **0.96**.

## Measured results (live, from the demo run)

| Ticket | Agent | Context sent | Stuffing the KB | Saved | Top relevance |
|---|---|---|---|---|---|
| T-1041 | Sinta | 923 tokens | 26,400 | 96.5% | 0.99 |
| T-1042 | Bima | 539 tokens | 26,400 | 98.0% | 0.98 |
| T-1043 | Sinta | 397 tokens | 26,400 | 98.5% | 0.32 → **0.96** after ingest |
| **Total** | | **1,859** | **79,200** | **97.7%** | |

Meko's own `datapack_metrics`: **78% context efficiency** (24,600 sent vs 85,400
saved across all searches in the run). Numbers vary slightly per run because the
LLM picks different phrasings; the mechanism is deterministic.

## How Meko is used (judging: Use of Meko, 30%)

All six parts of the Meko context, through the MCP tools:

- **Conversations** — one conversation per agent per ticket; every turn stored with
  reasoning, plan and token counts (`conversation_create`, `conversation_add_message`).
  These are the **decision traces**: anyone can answer "why did the agent do that?"
  in under two minutes.
- **Memory** — fixes saved as memories (`memory_add`), with an explicit governance
  step: private first, then **promoted to collective knowledge** (`memory_promote`).
  One seeded memory deliberately stays private to show the boundary.
- **Knowledge** — 5 seeded documents (runbooks, refund policy, product manual),
  hybrid search (`knowledgebase_search`, `knowledgebase_upload_document`); the gap
  document is ingested live during the demo.
- **Artifacts** — versioned runbooks, retrievable whole by content hash
  (`artifact_put` / `artifact_get`), instead of pasted back into the prompt.
- **Traces** — every resolution writes reasoning + plan + tokens; the dashboard
  shows the live feed of every Meko call.
- **Self-learning** — low-relevance searches are explained as gaps, filled by
  ingest, and re-measured (0.32 → 0.96).
- **Metrics** — `datapack_metrics` (context size, efficiency, relevance) powers the
  dashboard KPIs; `context_search` itself reports `token_savings` per call.

## Architecture

```
                ┌─────────────────────────────────────────┐
                │  FixOnce dashboard (FastAPI + 1 HTML)   │
                │  tickets · live agent feed · Meko panel │
                └──────────────┬──────────────────────────┘
                               │  HTTP (local demo)
        ┌──────────────────────┼──────────────────────┐
        ▼                      ▼                      ▼
   ┌─────────┐           ┌───────────┐          ┌──────────┐
   │  Raka   │           │   Sinta   │          │   Bima   │
   │ triage  │           │ resolver  │          │ new hire │
   └────┬────┘           └─────┬─────┘          └────┬─────┘
        │  MCP (streamable HTTP, one session)         │
        └──────────────────────┬──────────────────────┘
                               ▼
              ┌─────────────────────────────────┐
              │  Meko (open source, local)      │
              │  datapack: fixonce-support      │
              │  memory · knowledge · artifacts │
              │  conversations · traces · metrics│
              │  http://127.0.0.1:7777/mcp    │
              └─────────────────────────────────┘
        LLM: Google Gemini free tier (gemini-3.5-flash-lite),
        swappable via fixonce/llm.py (scripted fallback if no key).
```

## Quickstart

```bash
# 1. Install Meko (open source, one binary, no account, no card)
curl -fsSL https://mekodata.ai/install.sh | sh
meko start

# 2. Clone + install deps
git clone https://github.com/edwinibnu97/fixonce.git
cd fixonce
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt

# 3. Seed the datapack (knowledge docs + historical memories)
PYTHONPATH=. .venv/bin/python -m fixonce.seed

# 4. Run (serves http://127.0.0.1:8899) — needs GEMINI_API_KEY for the real
#    LLM; without it the app runs in clearly-labelled scripted mode.
GEMINI_API_KEY=... ./run.sh
# or: ./run.sh   (reuses the key from ~/workspace/pr-gatekeeper/.env if present)

# 5. Open the dashboard and press ▶ Run demo
```

Get a free Gemini key (no card) at https://aistudio.google.com/apikey.

## Project structure

```
fixonce/
  app.py            FastAPI server + dashboard API
  agents.py         Raka / Sinta / Bima (all Meko MCP calls live here)
  meko_client.py    Async MCP client for the local Meko server
  llm.py            Gemini provider (+ labelled scripted fallback)
  demo.py           The 3-act scenario the video records
  seed.py           Datapack seeding: KB docs + historical memories
  store.py          SQLite: tickets, live event feed, metrics
  static/index.html Dashboard (single file, no build step, no CDN)
  data/knowledge/   Seeded knowledge-base documents (NusaPay, fictional)
  data/gap-docs/    The document ingested live to close the gap (Act 3)
```

## Why this wins

- **Use of Meko (30%)** — every part of the context, including promotion
  governance and the self-learning gap loop; the "new hire with zero knowledge"
  beat is the purest possible proof that the memory is *shared*.
- **Impact (25%)** — support rework is a real, measurable cost; the demo measures
  it in tokens and in resolutions.
- **Technical (20%)** — real MCP integration against a real Meko server, not a
  mock; reproducible in 5 minutes from a clean checkout.
- **Innovation (15%)** — the memory-promotion governance step and the measured
  gap-closing loop, not just "RAG with extra steps".
- **Presentation (10%)** — live dashboard, recorded demo under 5 minutes, this README.

## Notes

- NusaPay is a fictional Indonesian payment company created for the demo.
- The Gemini key is never committed; `.env` handling is documented in
  `.env.example`. Meko runs locally with no account; Meko Cloud free tier also
  works (same MCP tools, `https://mcp.mekodata.ai/mcp`).
- License: MIT.
