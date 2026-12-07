# LifeOS + MetaLoop

Personal operating system: ingests activity, produces a daily ranked list of
**Opportunities to follow**, learns from how you and the people you deal with
respond, and improves itself weekly through an **eval-gated** MetaLoop. Runs
fully offline on the sample fixtures in this repo.

## Built with Grok / Grok Bot

LifeOS was specified and iterated with Grok Bot in Ricardo Havranek's home lab:
the daily/weekly loops, the eval gate, and the optional OpenAI-compatible LLM
hook (`LLM_BASE_URL`) that can point at a local engine or at a hosted model
such as Grok. This snapshot is sanitized (example hosts only, no live secrets).

Personal operating system: ingests activity, produces a daily ranked list of **Opportunities to follow**, learns from how you and the people you deal with respond, and improves itself weekly through an **eval-gated** MetaLoop. Runs fully offline on sample fixtures.

```mermaid
flowchart LR
  subgraph Connectors
    CAL[calendar] & EM[email] & NO[notes] & GH[github] & AI[ai_chats] & CA[calls] & AU[app_usage] & IN[infra]
  end
  Connectors --> R[Ranker\nweights in config.yaml] --> D[reports/daily/YYYY-MM-DD.md]
  R --> S[(SQLite: opportunities, actions, outcomes, proposals)]
  API[HTTP API :8787\norbit.example.com] <--> S
  S --> RF[lifeos reflect\nadjusts source weights] --> R
  S --> ML[metaloop weekly]
  Connectors --> ML
  ML --> P[proposals/YYYY-WW/*.md]
  ML --> E[evals: golden fixtures + live metrics]
  E -->|ship only if no regression| R
  ML --> W[reports/weekly/YYYY-WW.md]
  LLM[(optional OpenAI-compatible LLM\nLLM_BASE_URL)] -.-> ML
```

## CLI
| command | does |
|---|---|
| `lifeos daily [--day D]` | fetch signals, rank, write daily report, log suggested actions |
| `lifeos reflect` | adjust `source_weights` from acceptance rates |
| `lifeos outcome ID --accepted 1 --person X --response "..." --sentiment 0.8` | record result |
| `lifeos serve` | JSON API |
| `metaloop weekly` | proposals + eval gate + weekly reflection |
| `metaloop eval` | print metrics; non-zero exit if precision@3 < threshold |

## API (LAN only)
- `GET /api/health`, `GET /api/opportunities/today`, `GET /api/reports/daily/latest`, `GET /api/reports/weekly/latest`
- `POST /api/feedback {"opportunity_id":"email:e1","status":"accepted|dismissed","note":"...","person":"...","sentiment":0.5}`

## Evals
Metrics: opportunity precision@3 (golden `evals/golden/ranking.json`), opportunity acceptance, action success, response sentiment, proposal acceptance. A config proposal auto-ships only if precision@3 does not regress; functionality proposals are written as specs for an implementation PR that must pass CI (`pytest` + `metaloop eval`).

## Connectors
`lifeos/connectors`: every source has a fixture-backed stub. Add a live one by subclassing `Connector` and registering in `REGISTRY`. Secrets go in `.env` (see `.env.example`), never in git.

## LLM
Deterministic by default. Set `LLM_BASE_URL` (e.g. the on-prem Spark vLLM `/v1`) to enable LLM summaries.

## Run
```
pip install -e .[dev] && pytest && lifeos daily && metaloop weekly
cp .env.example .env && docker compose up -d --build   # daily 06:30 PT, weekly Sun 19:00 PT
```
