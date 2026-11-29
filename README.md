<p align="center">
  <img src="docs/assets/prismai-hero.png" alt="PrismAI — Copiloto Multi-Agente de Revisão Sistemática PRISMA 2020" width="100%" />
</p>

<p align="center">
  <a href="https://www.unicamp.br/" target="_blank">
    <img src="https://upload.wikimedia.org/wikipedia/pt/b/b2/UNICAMP_logo.svg" alt="Logo Oficial UNICAMP" height="68" />
  </a>
</p>

<h1 align="center">PrismAI — Copiloto Multi-Agente de Revisão Sistemática (PRISMA 2020)</h1>

<p align="center">
  <strong>Do protocolo PICO ao manuscrito PRISMA 2020, com evidência literal verificada e pontos de parada humana obrigatórios.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/UNICAMP-IC%20%C2%B7%20INF--0093-cc0000?style=for-the-badge" alt="UNICAMP IC INF-0093" />
  <img src="https://img.shields.io/badge/PRISMA-2020-0f766e?style=for-the-badge" alt="PRISMA 2020" />
  <img src="https://img.shields.io/badge/Python-3.12%2B-3776ab?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.12+" />
  <img src="https://img.shields.io/badge/FastAPI-0.115%2B-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/LangGraph-Multi--Agente-1e293b?style=for-the-badge" alt="LangGraph" />
  <img src="https://img.shields.io/badge/Next.js-16%20%C2%B7%20React%2019-000000?style=for-the-badge&logo=nextdotjs&logoColor=white" alt="Next.js 16" />
  <img src="https://img.shields.io/badge/PostgreSQL-16%20%2B%20RLS-336791?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL 16 + RLS" />
  <img src="https://img.shields.io/badge/License-MIT-22c55e?style=for-the-badge" alt="Licença MIT" />
</p>

---

## Origem Acadêmica — Entrega UNICAMP (INF-0093)

O **PrismAI** é um projeto desenvolvido como **entrega acadêmica da disciplina INF-0093** no **Instituto de Computação (IC) da Universidade Estadual de Campinas (UNICAMP)**, de autoria de **Thiago Nobre Mascarenhas**.

O trabalho nasceu dos entregáveis **E1 a E4** da disciplina — originalmente um pipeline multi-agente de triagem de título e abstract em notebook com avaliação estatística rigorosa — e evoluiu para uma arquitetura completa de produto de revisão sistemática cobrindo busca bibliográfica, deduplicação, dupla triagem, recuperação de texto completo, elegibilidade, extração Cochrane, risco de viés (RoB 2), meta-análise determinística, certeza da evidência (GRADE), relato PRISMA 2020 e revisão viva.

> *Nota institucional: o logotipo da UNICAMP é marca registrada da Universidade Estadual de Campinas e é exibido aqui estritamente para fins informativos e de identificação da origem acadêmica desta entrega.*

---

## Visão & Princípios Não Negociáveis

> **O PrismAI é um copiloto, nunca um piloto automático.**
> Cada decisão automatizada precisa estar ancorada em um **trecho literal localizável na fonte**, e todo ponto de risco metodológico interrompe o fluxo à espera de um revisor humano.

| Princípio | Como é garantido no código |
|---|---|
| **Fidelidade sobre fluência** | Nenhuma evidência é aceita sem verificação em `tools/literal.py` (casamento exato vs. parcial; consultas vazias ou curtas são rejeitadas). |
| **Determinístico separado de probabilístico** | Estatística de meta-análise (`synthesis/`), polaridade Cochrane RoB 2 (`checks/rob2.py`), invariantes do fluxo PRISMA (`report/flow.py`), parada estatística de Wilson (`eval/stopping.py`) e 4 de 5 domínios GRADE rodam em Python puro — o LLM lê e interpreta; o código calcula e decide. |
| **Assimetria explícita de erro** | Perder um estudo relevante custa muito mais do que revisar um falso positivo. O sistema modela explicitamente o dano ponderado (`core/errors.py`): **Falso Negativo = 5**, **Evidência Fabricada = 4**, **Confiança Descalibrada / Motivo Ausente = 3**, **Falso Positivo = 2**, **Abstenção Indevida = 1**. |
| **Degradação que se anuncia** | Toda fase devolve o envelope genérico `Resposta[T]` (`degradado`, `motivo_degradacao`, `alertas`) — uma resposta parcial ou com falha nunca se disfarça de resposta completa. |
| **Pontos de parada humana** | Ativação do protocolo, discordância entre triadores, qualquer decisão `uncertain`, confirmação de células numéricas na extração, aprovação de síntese/GRADE e redação de Discussão/Conclusão exigem revisão humana. |

---

## Fluxo Metodológico PRISMA 2020 (F0 → F12)

```mermaid
flowchart LR
    subgraph PREP["1. Protocolo & Entrada"]
        F0["F0 · Protocolo PICO"]
        F2["F2 · Busca OpenAlex / Crossref\nou Upload RIS / BibTeX / CSV"]
        F3["F3 · Deduplicação em Cascata\nDOI exato + Título fuzzy"]
    end

    subgraph SCREEN["2. Triagem & Texto Completo"]
        F4["F4 · Triagem Título/Abstract\nSimples ou Dupla + Kappa + Wilson"]
        F5["F5 · Recuperação de PDF\nUnpaywall -> PMC -> arXiv -> DOI\nGROBID + Checagem OCR"]
        F6["F6 · Elegibilidade Full-Text\nFan-out por critério + Consolidador"]
    end

    subgraph DATA["3. Extração & Síntese"]
        F7["F7 · Extração Cochrane\n28 campos + Verificador Numérico"]
        F8["F8 · Risco de Viés\nRoB 2 (5 domínios · 22 perguntas)"]
        F9["F9 · Meta-Análise Determinística\nSMD / MD / RR / OR · DL · Egger"]
        F10["F10 · Certeza GRADE\nSummary of Findings"]
    end

    subgraph OUT["4. Relato & Ciclo Contínuo"]
        F11["F11 · Relato PRISMA 2020\nFluxograma + Checklist + ZIP/DOCX"]
        F12["F12 · Revisão Viva\nRebusca + Detector de Impacto"]
    end

    F0 --> F2 --> F3 --> F4 --> F5 --> F6 --> F7 --> F8 --> F9 --> F10 --> F11 --> F12
```

---

## Arquitetura do Sistema

```mermaid
flowchart TB
    subgraph WEB["Frontend · prismai-web (Next.js 16 · React 19 · TanStack Query)"]
        UI["Abas PRISMA: Protocolo, Triagem, Full-Text, Extração, Síntese, GRADE, Relatório, Living"]
        PLOTS["Visualizações SVG leves: PrismaFunnel, ForestPlot, FunnelPlot, RobTrafficLight"]
        STREAM["Hooks SSE: useJobStream + useReviewJob"]
    end

    subgraph API["API REST & Streaming · FastAPI"]
        ROUTERS["15 Routers REST (/v1/reviews, /v1/auth, /v1/jobs)"]
        SSE["SSE /v1/jobs/{id}/events (Queue / pg_notify)"]
        AUTH["Auth JWT + bcrypt"]
    end

    subgraph CORE["Núcleo PrismAI (Domínio + Agentes + Estatística)"]
        DOM["core/: Modelos Pydantic, Resposta[T], Taxonomia de Erros"]
        GRAPHS["graphs/: LangGraph (screening, eligibility, extraction, rob, synthesis, grade, report)"]
        CHECKS["checks/ & synthesis/: RoB 2, Numérico, GRADE, DL Pooling, Egger, Impacto"]
        TOOLS["tools/ & connectors/: Grounding Literal, BM25, OpenAlex, Crossref, PDF/GROBID"]
    end

    subgraph WORKER["Processamento Assíncrono · SAQ"]
        TASKS["queue/tasks.py: 10 tasks idempotentes com retomada por registro"]
    end

    subgraph INFRA["Persistência & Serviços Auxiliares"]
        PG["PostgreSQL 16 + Alembic (0001..0009) + FORCE RLS"]
        GROBID["GROBID 0.8.1 (TEI XML)"]
        PDFS["Volume de PDFs (confinamento seguro anti-traversal)"]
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

### Comunicação Multi-Agente & Grounding Literal (Triagem F4)

```mermaid
sequenceDiagram
    autonumber
    actor R as Revisor Humano
    participant API as FastAPI / Worker
    participant SUF as Tool: avaliar_suficiencia
    participant TRI as Agente Triador (PICO)
    participant LIT as Tool: localizar_trecho_literal
    participant AUD as Agente Auditor (Evidência)

    R->>API: Inicia triagem (simples ou dupla)
    API->>SUF: Avalia suficiência do abstract (LLM + pista heurística)
    SUF-->>TRI: Julgamento de suficiência
    TRI->>TRI: Avalia P, I, C, O e desenho via skill triar_pico.md
    TRI-->>AUD: Decisão candidata + motivos + trechos citados
    loop Para cada evidência candidata
        AUD->>LIT: Verifica existência literal no título/abstract
        LIT-->>AUD: Match exato (âncora) / parcial (rejeitado) / ausente
    end
    AUD-->>API: Resposta[ScreeningResult] (com degradado e alertas)
    alt Conflito entre triadores ou decisão uncertain
        API-->>R: Checkpoint humano obrigatório (fila de conflitos + kappa)
        R->>API: Decisão humana auditada com justificativa
    end
```

---

## Casos de Uso (Cases Práticos)

### Case 1 — Revisão Sistemática em Educação (Origem INF-0093 · Golden Set)
- **Pergunta PICO:** *"Tutores baseados em LLM melhoram o desempenho acadêmico de alunos de graduação em comparação ao ensino tradicional?"*
- **Fluxo:** importação de registros (OpenAlex/Crossref ou CSV/RIS/BibTeX) → deduplicação por DOI e título normalizado → triagem com **Triador + Auditor** (ou dupla triagem com dois modelos independentes, cálculo de $\kappa$ de Cohen e critério de parada de Wilson).
- **Garantia:** editoriais sem dados empíricos são excluídos por desenho; abstracts anedóticos ou vazios viram `uncertain` para decisão humana; nenhuma citação fabricada sobrevive ao Auditor.

### Case 2 — Ensaios Clínicos: Extração Cochrane, RoB 2 e Meta-Análise
- **Fluxo:** após elegibilidade em full-text (GROBID + checagem de OCR), o grafo de extração dispara *fan-out* por bloco temático (28 campos Cochrane em 6 blocos), executa verificação numérica determinística (`n_int + n_ctrl = n_total`, `SD > 0`, `eventos ≤ n`, `p ∈ [0,1]`) e audita cada âncora literal `(página, offset)`.
- **Risco de Viés & Síntese:** o grafo RoB 2 avalia os 5 domínios (22 *signalling questions*) respeitando a polaridade oficial Cochrane (`NI` nunca produz `low`); a síntese calcula efeitos contínuos (`SMD` Hedges *g*, `MD`) ou binários (`log RR`, `log OR` com correção de continuidade `0.5`), agrupamento de efeitos fixos/aleatórios (DerSimonian-Laird), $Q$, $I^2$, $\tau^2$, intervalo de predição, teste de Egger ($k \ge 10$), **Forest Plot**, **Funnel Plot** e tabela **GRADE / Summary of Findings**.

### Case 3 — Relato PRISMA 2020, Reprodutibilidade e Revisão Viva
- **Fluxo:** o contador determinístico de fluxo verifica 4 invariantes contábeis do PRISMA (se a soma não fecha, o sistema acusa a discrepância em vez de mascarar o número), preenche a checklist PRISMA 2020, redige Métodos e Resultados com auditoria numérica estrita e exporta **SVG, PNG, Markdown, HTML (anti-XSS), DOCX e pacote ZIP de reprodutibilidade**.
- **Revisão Viva:** agenda rebuscas incrementais e executa detector de impacto (`checks/impact.py`) para alertar mudanças de direção, significância, heterogeneidade ou certeza — sempre notificando o pesquisador sem reescrever conclusões sozinho.

---

## Como Executar

### 1. Subir tudo com Docker Compose (Recomendado)

```bash
cd prismai
docker compose up --build
```

| Serviço | Endereço | Papel |
|---|---|---|
| **Interface Web (`prismai-web`)** | `http://localhost:3000` | Fluxo visual completo PRISMA 2020 |
| **API FastAPI (`prismai`)** | `http://localhost:8000` | REST API + Docs OpenAPI (`/docs`) + SSE |
| **PostgreSQL 16** | `localhost:5432` | Banco relacional com migrações Alembic e RLS |
| **GROBID 0.8.1** | `http://localhost:8070` | Extração estruturada de PDFs (TEI XML) |

> As credenciais do `docker-compose.yml` são exclusivas para desenvolvimento local. Defina `PRISMAI_JWT_SECRET`, `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` via `.env` (não versionado; veja [`prismai/.env.example`](prismai/.env.example)).

### 2. Desenvolvimento Local (sem Docker para API/Web)

```bash
# Terminal 1 — Banco e API
cd prismai
uv sync --all-extras
cp .env.example .env
make db-up
make api

# Terminal 2 — Worker SAQ
cd prismai && make worker

# Terminal 3 — Frontend Next.js
cd prismai-web && npm install && npm run dev
```

### 3. Exemplo Rápido via API (cURL)

```bash
# 1. Criar conta (org + usuário) e obter JWT
curl -X POST http://localhost:8000/v1/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"org_name": "unicamp-ic", "username": "pesquisador", "password": "escolha-uma-senha-forte"}'

# 2. Criar revisão e definir protocolo PICO
curl -X POST http://localhost:8000/v1/reviews \
  -H 'Content-Type: application/json' \
  -d '{"id": "revisao-llm-educacao"}'

curl -X POST http://localhost:8000/v1/reviews/revisao-llm-educacao/protocol \
  -H 'Content-Type: application/json' \
  -d '{
    "pergunta": "Tutores baseados em LLM melhoram o desempenho acadêmico?",
    "P": "Alunos de graduação",
    "I": "Tutor ou chatbot baseado em LLM",
    "C": "Ensino tradicional",
    "O": "Desempenho acadêmico (nota, aprovação ou retenção)",
    "desenho": "Estudo empírico",
    "inclusao": ["Alunos de graduação", "Uso de LLM como tutor"],
    "exclusao": ["Editorial ou opinião sem dados empíricos"]
  }'
```

---

## Estrutura do Repositório

| Pasta / Arquivo | Descrição |
|---|---|
| [`prismai/`](prismai/) | Pacote Python: API FastAPI, agentes, grafos LangGraph, conectores, estatística pura, fila SAQ, migrações Alembic e suíte de testes ([README técnico](prismai/README.md)). |
| [`prismai-web/`](prismai-web/) | Interface web em Next.js 16 + React 19 + Tailwind CSS v4 + TanStack Query ([README web](prismai-web/README.md)). |
| [`planoMaster.md`](planoMaster.md) | Documento vivo de desenho do produto (F0–F12) e registro de milestones (M0–M8). |
| [`prismai/tests/TEST_CASES.md`](prismai/tests/TEST_CASES.md) | Catálogo completo de casos de teste em todos os níveis (Unitário, Contrato, Integração Agêntica, API E2E/Segurança e Frontend). |
| [`docs/assets/`](docs/assets/) | Recursos visuais da documentação. |

---

## Suíte de Testes (Todos os Níveis)

| Nível | Escopo | Comando |
|---|---|---|
| **Unitário** | Estatística (`dist`, `effects`, `pooling`, `bias`), RoB 2, GRADE, grounding literal, XSS, SSRF, Path Traversal, `bcrypt 5` | `cd prismai && uv run pytest tests/unit -v` |
| **Contrato** | Paridade `InMemoryRepository` × `PostgresRepository` | `cd prismai && uv run pytest tests/contract -v` |
| **Integração & API E2E** | Grafos LangGraph com `FakeLLM`, contratos REST, segurança de upload/HTML, RLS e retomada | `cd prismai && uv run pytest tests/integration -v -m "not slow"` |
| **Avaliação LLM** | Golden set sintético e pares mínimos (requer `OPENAI_API_KEY`) | `cd prismai && make eval` |
| **Frontend** | Contratos HTTP ↔ FastAPI e invariantes de visualizações científicas | `cd prismai-web && npx tsc --noEmit && npm run lint && npx vitest run` |

Veja a matriz detalhada de casos (`TC-U01` → `TC-FE02`) em [`prismai/tests/TEST_CASES.md`](prismai/tests/TEST_CASES.md).

---

## Limites Conhecidos & Próximos Passos

Em linha com a transparência metodológica do projeto:
- **Corpus real rotulado:** o conjunto de avaliação (`eval/golden/casos.yaml`) ainda é o golden set sintético do curso; o aceite de recall $\ge 0{,}98$ em $\ge 200$ registros reais rotulados por humanos segue como dependência crítica.
- **Protocolo e busca booleana (F0/F1):** o protocolo mantém uma linha por revisão (sem histórico de versões nem exportação PROSPERO) e a busca executa a query informada pelo pesquisador (sem geração automática de string booleana por base).
- **Endurecimento de produção em curso:** a Fase P0 (bugs críticos de dados, polaridade RoB 2, `chi2_sf`, grounding, segurança de upload/XSS/SSRF e alinhamento de contratos API↔Web) foi concluída; as próximas fases cobrem ligação plena de Postgres/Auth/RLS/SAQ/SSE na API (P1), camada de Use Cases + repositórios segregados (P2) e gateway LLM assíncrono com telemetria completa e checkpointer LangGraph (P3).

---

## Referências Bibliográficas

- **PRISMA 2020:** Page, M. J., McKenzie, J. E., Bossuyt, P. M., et al. (2021). *The PRISMA 2020 statement: an updated guideline for reporting systematic reviews*. **BMJ**, 372:n71. https://doi.org/10.1136/bmj.n71
- **RoB 2:** Sterne, J. A. C., Savović, J., Page, M. J., et al. (2019). *RoB 2: a revised tool for assessing risk of bias in randomised trials*. **BMJ**, 366:l4898. https://doi.org/10.1136/bmj.l4898
- **Cochrane Handbook:** Higgins, J. P. T., Thomas, J., Chandler, J., et al. (2023). *Cochrane Handbook for Systematic Reviews of Interventions* (version 6.4). Cochrane.
- **GRADE:** Guyatt, G. H., Oxman, A. D., Vist, G. E., et al. (2008). *GRADE: an emerging consensus on rating quality of evidence and strength of recommendations*. **BMJ**, 336(7650), 924–926.
- **Meta-análise (DerSimonian-Laird):** DerSimonian, R., & Laird, N. (1986). *Meta-analysis in clinical trials*. **Controlled Clinical Trials**, 7(3), 177–188.
- **Viés de Publicação (Teste de Egger):** Egger, M., Davey Smith, G., Schneider, M., & Minder, C. (1997). *Bias in meta-analysis detected by a simple, graphical test*. **BMJ**, 315(7109), 629–634.
- **GROBID:** Lopez, P. (2009). *GROBID: Combining automatic bibliographic data recognition and term extraction for scholarship publications*. **ECDL 2009**, LNCS 5714, 473–474.

---

<p align="center">
  Desenvolvido por <strong>Thiago Nobre Mascarenhas</strong> · <strong>INF-0093 · Instituto de Computação — UNICAMP</strong> · Licença <a href="prismai/LICENSE">MIT</a>
</p>
