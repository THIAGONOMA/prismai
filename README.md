<p align="center">
  <img src="docs/assets/prismai-hero.png" alt="PrismAI — PRISMA 2020 Multi-Agent Systematic Review Copilot" width="100%" />
</p>

<p align="center">
  <a href="https://www.unicamp.br/" target="_blank">
    <img src="https://upload.wikimedia.org/wikipedia/pt/b/b2/UNICAMP_logo.svg" alt="UNICAMP Official Logo" height="68" />
  </a>
</p>

<h1 align="center">PrismAI — Multi-Agent Systematic Review Copilot (PRISMA 2020)</h1>

<p align="center">
  <strong>From PICO protocol to PRISMA 2020 manuscript, with verified literal evidence anchors and mandatory human-in-the-loop checkpoints.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/UNICAMP-IC%20%C2%B7%20INF--0093-cc0000?style=for-the-badge" alt="UNICAMP IC INF-0093" />
  <img src="https://img.shields.io/badge/PRISMA-2020-0f766e?style=for-the-badge" alt="PRISMA 2020" />
  <img src="https://img.shields.io/badge/Python-3.12%2B-3776ab?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.12+" />
  <img src="https://img.shields.io/badge/FastAPI-0.115%2B-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/LangGraph-Multi--Agent-1e293b?style=for-the-badge" alt="LangGraph" />
  <img src="https://img.shields.io/badge/Next.js-16%20%C2%B7%20React%2019-000000?style=for-the-badge&logo=nextdotjs&logoColor=white" alt="Next.js 16" />
  <img src="https://img.shields.io/badge/PostgreSQL-16%20%2B%20RLS-336791?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL 16 + RLS" />
  <img src="https://img.shields.io/badge/License-MIT-22c55e?style=for-the-badge" alt="MIT License" />
</p>

---

## Academic Origin — UNICAMP Deliverable (INF-0093)

**PrismAI** was developed as an **academic deliverable for course INF-0093** at the **Institute of Computing (IC), University of Campinas (UNICAMP)**, authored by **Thiago Nobre Mascarenhas**.

The project originated from course deliverables **E1 through E4**—initially a multi-agent title/abstract screening pipeline with rigorous statistical evaluation in notebooks—and evolved into a full-stack systematic review copilot covering bibliographic search, deduplication, dual screening, full-text PDF retrieval, eligibility assessment, Cochrane data extraction, Risk of Bias (RoB 2), deterministic meta-analysis, GRADE certainty of evidence, PRISMA 2020 reporting, and living reviews.

> *Institutional notice: the UNICAMP logo is a registered trademark of the University of Campinas and is displayed here solely for informational purposes to identify the academic origin of this deliverable.*

---

## Vision & Non-Negotiable Principles

> **PrismAI is a copilot, never an autopilot.**
> Every automated decision must be anchored to a **locatable literal excerpt from the source**, and every methodological risk point pauses the workflow for human review.

| Principle | How It Is Enforced in Code |
|---|---|
| **Fidelity over fluency** | No evidence is accepted without verification in `tools/literal.py` (exact vs. partial match distinction; empty or short queries are rejected). |
| **Deterministic separated from probabilistic** | Meta-analysis statistics (`synthesis/`), Cochrane RoB 2 signalling polarity (`checks/rob2.py`), PRISMA flow invariants (`report/flow.py`), Wilson stopping bounds (`eval/stopping.py`), and 4 of 5 GRADE domains run in pure Python—the LLM reads and interprets; deterministic code computes and decides. |
| **Explicit error asymmetry** | Missing a relevant study is far costlier than reviewing a false positive. Weighted harm is explicitly modeled (`core/errors.py`): **False Negative = 5**, **Fabricated Evidence = 4**, **Miscalibrated Confidence / Missing Reason = 3**, **False Positive = 2**, **Undue Abstention = 1**. |
| **Self-announcing degradation** | Every stage returns the generic `Resposta[T]` envelope (`degradado`, `motivo_degradacao`, `alertas`)—a partial or degraded result never disguises itself as complete. |
| **Mandatory human checkpoints** | Protocol activation, screener disagreements, any `uncertain` decision, confirmation of numeric cells in extraction, approval of synthesis/GRADE tables, and writing Discussion/Conclusion require human judgment. |

---

## PRISMA 2020 Methodological Workflow (F0 → F12)

```mermaid
flowchart LR
    subgraph PREP["1. Protocol & Ingestion"]
        F0["F0 · PICO Protocol"]
        F2["F2 · OpenAlex / Crossref Search\nor RIS / BibTeX / CSV Upload"]
        F3["F3 · Cascading Deduplication\nExact DOI + Fuzzy Title"]
    end

    subgraph SCREEN["2. Screening & Full-Text"]
        F4["F4 · Title/Abstract Screening\nSingle or Dual + Kappa + Wilson"]
        F5["F5 · PDF Retrieval\nUnpaywall -> PMC -> arXiv -> DOI\nGROBID + OCR Confidence"]
        F6["F6 · Full-Text Eligibility\nPer-Criterion Fan-out + Consolidator"]
    end

    subgraph DATA["3. Extraction & Synthesis"]
        F7["F7 · Cochrane Extraction\n28 Fields + Numeric Verifier"]
        F8["F8 · Risk of Bias\nRoB 2 (5 Domains · 22 Questions)"]
        F9["F9 · Deterministic Meta-Analysis\nSMD / MD / RR / OR · DL · Egger"]
        F10["F10 · GRADE Certainty\nSummary of Findings"]
    end

    subgraph OUT["4. Reporting & Living Cycle"]
        F11["F11 · PRISMA 2020 Report\nFlow Diagram + Checklist + ZIP/DOCX"]
        F12["F12 · Living Review\nIncremental Search + Impact Detector"]
    end

    F0 --> F2 --> F3 --> F4 --> F5 --> F6 --> F7 --> F8 --> F9 --> F10 --> F11 --> F12
```

---

## System Architecture

```mermaid
flowchart TB
    subgraph WEB["Frontend · prismai-web (Next.js 16 · React 19 · TanStack Query)"]
        UI["PRISMA Tabs: Protocol, Screening, Full-Text, Extraction, Synthesis, GRADE, Report, Living"]
        PLOTS["Lightweight SVG Charts: PrismaFunnel, ForestPlot, FunnelPlot, RobTrafficLight"]
        STREAM["SSE Hooks: useJobStream + useReviewJob"]
    end

    subgraph API["REST API & Streaming · FastAPI"]
        ROUTERS["15 REST Routers (/v1/reviews, /v1/auth, /v1/jobs)"]
        SSE["SSE /v1/jobs/{id}/events (Queue / pg_notify)"]
        AUTH["JWT Auth + bcrypt"]
    end

    subgraph CORE["PrismAI Core (Domain + Agents + Statistics)"]
        DOM["core/: Pydantic Models, Resposta[T], Error Taxonomy"]
        GRAPHS["graphs/: LangGraph (screening, eligibility, extraction, rob, synthesis, grade, report)"]
        CHECKS["checks/ & synthesis/: RoB 2, Numeric, GRADE, DL Pooling, Egger, Impact"]
        TOOLS["tools/ & connectors/: Literal Grounding, BM25, OpenAlex, Crossref, PDF/GROBID"]
    end

    subgraph WORKER["Async Processing · SAQ"]
        TASKS["queue/tasks.py: 10 Idempotent Tasks with Record-Level Resume"]
    end

    subgraph INFRA["Persistence & Auxiliary Services"]
        PG["PostgreSQL 16 + Alembic (0001..0009) + FORCE RLS"]
        GROBID["GROBID 0.8.1 (TEI XML)"]
        PDFS["PDF Storage Volume (Path-Traversal Confined)"]
    end

    WEB --> API
    STREAM -.->|"SSE"| SSE
    API --> CORE
    API --> WORKER
    WORKER --> CORE
    API --> PG
    WORKER --> PG
    TOOLS --> GROBID
    TOOLS --> PDFS
```

### Multi-Agent Communication & Literal Grounding (Screening F4)

```mermaid
sequenceDiagram
    autonumber
    actor R as Human Reviewer
    participant API as FastAPI / Worker
    participant SUF as Tool: avaliar_suficiencia
    participant TRI as Screener Agent (PICO)
    participant LIT as Tool: localizar_trecho_literal
    participant AUD as Auditor Agent (Evidence)

    R->>API: Start screening (single or dual)
    API->>SUF: Assess abstract sufficiency (LLM + heuristic hint)
    SUF-->>TRI: Sufficiency judgment
    TRI->>TRI: Evaluate P, I, C, O & study design via triar_pico.md
    TRI-->>AUD: Candidate decision + reasons + quoted excerpts
    loop For each candidate quote
        AUD->>LIT: Verify literal presence in title/abstract
        LIT-->>AUD: Exact match (anchor) / partial (rejected) / missing
    end
    AUD-->>API: Resposta[ScreeningResult] (with degradado & alertas)
    alt Screener conflict or uncertain decision
        API-->>R: Mandatory human checkpoint (conflict queue + kappa)
        R->>API: Audited human decision with rationale
    end
```

---

## Practical Use Cases

### Case 1 — Education Systematic Review (INF-0093 Origin · Golden Set)
- **PICO Question:** *"Do LLM-based tutors improve academic performance of undergraduate students compared to traditional teaching?"*
- **Workflow:** record ingestion (OpenAlex/Crossref or CSV/RIS/BibTeX) → cascading deduplication (exact DOI + normalized fuzzy title) → screening with **Screener + Auditor** (or dual screening with two independent models, Cohen's $\kappa$, and Wilson statistical stopping).
- **Guarantee:** editorials without empirical data are excluded by study design; anecdotal or empty abstracts are flagged as `uncertain` for human review; no fabricated citation survives the Auditor.

### Case 2 — Clinical Trials: Cochrane Extraction, RoB 2 & Meta-Analysis
- **Workflow:** following full-text eligibility (GROBID TEI XML + OCR confidence check), the extraction graph fans out across thematic blocks (28 Cochrane fields in 6 blocks), runs deterministic numeric consistency checks (`n_int + n_ctrl = n_total`, `SD > 0`, `events ≤ n`, `p ∈ [0, 1]`), and audits every literal anchor `(page, offset)`.
- **Risk of Bias & Synthesis:** the RoB 2 graph evaluates all 5 domains (22 signalling questions) respecting official Cochrane polarity (`NI` never yields `low`); synthesis computes continuous (`SMD` Hedges' *g*, `MD`) or binary (`log RR`, `log OR` with `0.5` continuity correction) effects, fixed/random-effects pooling (DerSimonian-Laird), $Q$, $I^2$, $\tau^2$, prediction interval, Egger's publication bias test ($k \ge 10$), **Forest Plot**, **Funnel Plot**, and **GRADE / Summary of Findings**.

### Case 3 — PRISMA 2020 Reporting, Reproducibility & Living Reviews
- **Workflow:** the deterministic flow counter validates 4 PRISMA accounting invariants (reporting discrepancies explicitly rather than silently adjusting counts), populates the PRISMA 2020 checklist, drafts Methods and Results under strict numeric auditing, and exports **SVG, PNG, Markdown, XSS-safe HTML, DOCX, and a full ZIP reproducibility package**.
- **Living Review:** schedules incremental searches and runs the deterministic impact detector (`checks/impact.py`) to flag shifts in effect direction, statistical significance, heterogeneity, or certainty—always notifying the researcher without rewriting conclusions autonomously.

---

## Quick Start

### 1. Run Everything with Docker Compose (Recommended)

```bash
cd prismai
docker compose up --build
```

| Service | URL | Role |
|---|---|---|
| **Web Interface (`prismai-web`)** | `http://localhost:3000` | Full PRISMA 2020 visual workflow |
| **FastAPI Backend (`prismai`)** | `http://localhost:8000` | REST API + OpenAPI Docs (`/docs`) + SSE |
| **PostgreSQL 16** | `localhost:5432` | Relational database with Alembic migrations & RLS |
| **GROBID 0.8.1** | `http://localhost:8070` | Structured PDF layout extraction (TEI XML) |

> Credentials in `docker-compose.yml` are strictly for local development. Configure `PRISMAI_JWT_SECRET`, `OPENAI_API_KEY`, and `ANTHROPIC_API_KEY` via `.env` (untracked; see [`prismai/.env.example`](prismai/.env.example)).

### 2. Local Development (Without Docker for API/Web)

```bash
# Terminal 1 — Database & API
cd prismai
uv sync --all-extras
cp .env.example .env
make db-up
make api

# Terminal 2 — SAQ Worker
cd prismai && make worker

# Terminal 3 — Next.js Frontend
cd prismai-web && npm install && npm run dev
```

### 3. Quick API Walkthrough (cURL)

```bash
# 1. Register an organization & user to obtain a JWT
curl -X POST http://localhost:8000/v1/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"org_name": "unicamp-ic", "username": "researcher", "password": "choose-a-strong-password"}'

# 2. Create a review and define its PICO protocol
curl -X POST http://localhost:8000/v1/reviews \
  -H 'Content-Type: application/json' \
  -d '{"id": "llm-education-review"}'

curl -X POST http://localhost:8000/v1/reviews/llm-education-review/protocol \
  -H 'Content-Type: application/json' \
  -d '{
    "pergunta": "Do LLM-based tutors improve academic performance?",
    "P": "Undergraduate students",
    "I": "LLM-based tutor or chatbot",
    "C": "Traditional teaching",
    "O": "Academic performance (grades, pass rate, or retention)",
    "desenho": "Empirical study",
    "inclusao": ["Undergraduate students", "Uses LLM as tutor"],
    "exclusao": ["Editorial or opinion piece without empirical data"]
  }'
```

---

## Repository Structure

| Path | Description |
|---|---|
| [`prismai/`](prismai/) | Python backend package: FastAPI API, agents, LangGraph workflows, bibliographic connectors, pure-Python statistics, SAQ queue, Alembic migrations, and test suite ([package README](prismai/README.md)). |
| [`prismai-web/`](prismai-web/) | Next.js 16 + React 19 + Tailwind CSS v4 + TanStack Query frontend ([web README](prismai-web/README.md)). |
| [`prismai/tests/TEST_CASES.md`](prismai/tests/TEST_CASES.md) | Complete multi-level test case matrix (Unit, Repository Contract, Agentic Integration, E2E API/Security, and Frontend). |
| [`docs/assets/`](docs/assets/) | Documentation visual assets. |

---

## Multi-Level Test Suite

| Level | Scope | Command |
|---|---|---|
| **Unit** | Statistics (`dist`, `effects`, `pooling`, `bias`), RoB 2, GRADE, literal grounding, XSS, SSRF, Path Traversal, `bcrypt 5` | `cd prismai && uv run pytest tests/unit -v` |
| **Contract** | `InMemoryRepository` × `PostgresRepository` parity | `cd prismai && uv run pytest tests/contract -v` |
| **Integration & API E2E** | LangGraph pipelines with `FakeLLM`, REST contracts, upload/HTML security, RLS, and idempotent resume | `cd prismai && uv run pytest tests/integration -v -m "not slow"` |
| **LLM Evaluation** | Synthetic golden set & minimal pairs (requires `OPENAI_API_KEY`) | `cd prismai && make eval` |
| **Frontend** | HTTP ↔ FastAPI contracts and scientific visualization invariants | `cd prismai-web && npx tsc --noEmit && npm run lint && npx vitest run` |

See the full test case catalog (`TC-U01` → `TC-FE02`) in [`prismai/tests/TEST_CASES.md`](prismai/tests/TEST_CASES.md).

---

## Known Limitations & Roadmap

In keeping with the project's commitment to methodological transparency:
- **Real human-labeled corpus:** the screening evaluation set (`eval/golden/casos.yaml`) is still the synthetic course golden set; measuring recall $\ge 0.98$ on $\ge 200$ human-labeled records remains a critical validation milestone.
- **Protocol versioning & Boolean query generation (F0/F1):** protocols currently persist one row per review (no version history or PROSPERO export), and search executes the user-supplied query without automated database-specific Boolean string generation.
- **Production hardening roadmap:** Phase P0 (critical data/methodology fixes, RoB 2 polarity, `chi2_sf`, grounding, upload/XSS/SSRF security, and API↔Web contract alignment) is complete; upcoming phases cover full Postgres/Auth/RLS/SAQ/SSE wiring in the API (P1), Application/Use-Case layer & segregated repositories (P2), and an async LLM gateway with full telemetry and LangGraph checkpointing (P3).

---

## References

- **PRISMA 2020:** Page, M. J., McKenzie, J. E., Bossuyt, P. M., et al. (2021). *The PRISMA 2020 statement: an updated guideline for reporting systematic reviews*. **BMJ**, 372:n71. https://doi.org/10.1136/bmj.n71
- **RoB 2:** Sterne, J. A. C., Savović, J., Page, M. J., et al. (2019). *RoB 2: a revised tool for assessing risk of bias in randomised trials*. **BMJ**, 366:l4898. https://doi.org/10.1136/bmj.l4898
- **Cochrane Handbook:** Higgins, J. P. T., Thomas, J., Chandler, J., et al. (2023). *Cochrane Handbook for Systematic Reviews of Interventions* (version 6.4). Cochrane.
- **GRADE:** Guyatt, G. H., Oxman, A. D., Vist, G. E., et al. (2008). *GRADE: an emerging consensus on rating quality of evidence and strength of recommendations*. **BMJ**, 336(7650), 924–926.
- **Meta-Analysis (DerSimonian-Laird):** DerSimonian, R., & Laird, N. (1986). *Meta-analysis in clinical trials*. **Controlled Clinical Trials**, 7(3), 177–188.
- **Publication Bias (Egger's Test):** Egger, M., Davey Smith, G., Schneider, M., & Minder, C. (1997). *Bias in meta-analysis detected by a simple, graphical test*. **BMJ**, 315(7109), 629–634.
- **GROBID:** Lopez, P. (2009). *GROBID: Combining automatic bibliographic data recognition and term extraction for scholarship publications*. **ECDL 2009**, LNCS 5714, 473–474.

---

<p align="center">
  Developed by <strong>Thiago Nobre Mascarenhas</strong> · <strong>INF-0093 · Institute of Computing — UNICAMP</strong> · <a href="prismai/LICENSE">MIT License</a>
</p>
