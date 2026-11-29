# Catálogo Completo de Casos de Teste — PrismAI (Todos os Níveis)

Este documento registra a matriz de testes do PrismAI em todos os níveis (Unitário, Contrato de Repositório, Integração Agêntica/LangGraph, API E2E & Segurança e Frontend/Contratos Full-Stack), incluindo a cobertura completa das correções da **Fase P0**.

---

## Como Executar

```bash
# 1. Backend — Unitários (determinísticos, sem rede/banco)
cd prismai && uv run pytest tests/unit -v

# 2. Backend — Integração & Contratos (API E2E, grafos com FakeLLM, contratos)
cd prismai && uv run pytest tests/integration tests/contract -v -m "not slow"

# 3. Backend — Lint
cd prismai && uv run ruff check src tests

# 4. Backend — Avaliação com LLM real (requer OPENAI_API_KEY)
cd prismai && uv run pytest tests/eval -v -s

# 5. Frontend — Typecheck, lint e testes (após instalar vitest)
cd prismai-web && npx tsc --noEmit && npm run lint && npx vitest run
```

---

## Matriz de Casos de Teste por Nível

### Nível 1 — Testes Unitários (`prismai/tests/unit/`)

| ID | Módulo / Cenário | O que valida | Arquivo |
|---|---|---|---|
| **TC-U01** | Distribuição Qui-Quadrado (`chi2_sf`) | Probabilidades sempre em `[0, 1]` para `x < a + 1` (`df=20, 50, 100`), monotonicidade decrescente e valor crítico `χ²(3.841, 1) ≈ 0.05` | `tests/unit/test_p0_security_and_domain.py`, `tests/unit/test_dist.py` |
| **TC-U02** | Tamanhos de efeito (`efeito_estudo`) | Guards para `n <= 0`, `sd < 0`, `eventos > n` e `eventos < 0` em `md`, `rr` e `or` retornam `{"erro": ...}` sem exceção | `tests/unit/test_p0_security_and_domain.py`, `tests/unit/test_effects.py` |
| **TC-U03** | Dados de gráficos (`forest_data`, `funnel_data_for_plot`) | Lista vazia de estudos, `pooled_effect=None`, `i2=None` sem crash | `tests/unit/test_p0_security_and_domain.py` |
| **TC-U04** | Polaridade Cochrane RoB 2 (`julgar_dominio`, `julgar_geral`) | Perguntas invertidas (`1.3`, `2.1`–`2.4`, `2.7`, `3.3`–`3.4`, `4.1`–`4.5`, `5.2`–`5.3`), `NI` nunca `low`, listas vazias nunca `low` | `tests/unit/test_rob2.py` |
| **TC-U05** | Grounding literal (`localizar_trecho_literal` / `em_documento`) | Rejeita `""`, espaços e consultas `< 3` chars (`encontrado=False, parcial=False`); mantém match exato e parcial separados | `tests/unit/test_p0_security_and_domain.py`, `tests/unit/test_literal.py`, `tests/unit/test_literal_document.py` |
| **TC-U06** | Auditor numérico do relatório (`graphs/report.py`) | Extrai negativos (`-0.45`), preserva arredondamentos (`-0.46`) e constantes `95`/`2020`/`2`, remove números inventados (`987654`) | `tests/unit/test_p0_security_and_domain.py` |
| **TC-U07** | Renderização HTML anti-XSS (`render_html`) | Escapa `<script>` e `<img>` em seções do manuscrito | `tests/unit/test_p0_security_and_domain.py` |
| **TC-U08** | Path Traversal & SSRF (`safe_storage_path`, `_is_safe_url`) | Confina `../../etc/passwd`, `/etc/shadow`, DOIs com `/` e URLs OpenAlex dentro do diretório base; bloqueia `file://`, `localhost`, `127.0.0.1`, `169.254.169.254`, `10.0.0.1` | `tests/unit/test_p0_security_and_domain.py` |
| **TC-U09** | Auth `bcrypt 5` & JWT (`auth/jwt.py`) | Hash/verify de senhas comuns e longas (`> 72` bytes sem erro), claims `org_id`, `sub`, `iat`, `exp` | `tests/unit/test_p0_security_and_domain.py` |

### Nível 2 — Testes de Contrato de Persistência (`prismai/tests/contract/`)

| ID | Cenário | O que valida | Arquivo |
|---|---|---|---|
| **TC-C01** | Paridade `InMemoryRepository` × `PostgresRepository` | Ciclo de vida de reviews, protocolo, registros, decisões multi-screener, conflitos, documentos, elegibilidade, extrações, RoB, síntese, GRADE, import runs, relatório e living | `tests/contract/test_repository_contract.py` |

### Nível 3 — Testes de Integração de Grafos Agênticos (`prismai/tests/integration/`)

| ID | Pipeline / Grafo | O que valida | Arquivo |
|---|---|---|---|
| **TC-I01** | Extração LangGraph (`extract_data`) | Zero duplicação de células (regressão `operator.add` 2× → exatamente 11 células únicas), zero flags falsas em dados limpos, sinalização de célula sem citação literal (`degradado=True`, `needs_human_confirmation=True`, `"sem citação literal"`) | `tests/integration/test_extraction_pipeline.py`, `tests/integration/test_extraction_anchor.py` |
| **TC-I02** | RoB 2 LangGraph (`assess_rob`) | Polaridade correta nos 5 domínios (`low` para estudo sem viés, `high` para estudo com viés) e preservação obrigatória de `SignallingAnswer.evidence` | `tests/integration/test_rob_pipeline.py` |
| **TC-I03** | Relatório (`draft_report`) | Geração de Métodos/Resultados com auditoria numérica e remoção de números inventados | `tests/integration/test_report_pipeline.py`, `tests/integration/test_export.py` |
| **TC-I04** | Triagem simples, dupla, elegibilidade, síntese, GRADE, living e RLS | Fluxos ponta a ponta sem rede (com FakeLLM) e isolamento multi-tenant RLS + retomada idempotente | `tests/integration/test_{deterministic,dual_screening,eligibility,synthesis,grade,living}_pipeline.py`, `test_rls.py`, `test_resume.py` |

### Nível 4 — Testes E2E de API & Segurança (`prismai/tests/integration/test_api_p0_contracts.py`)

| ID | Endpoint / Fluxo | O que valida |
|---|---|---|
| **TC-A01** | `POST /v1/auth/register` + `POST /v1/auth/token` | Contrato JSON (compatível com `prismai-web`), senha `> 72` bytes, rejeição `401` em credenciais inválidas |
| **TC-A02** | `GET /v1/reviews/{id}/import-runs` | `404` em review inexistente, `200` com `imported` e `duplicates` reais após importação |
| **TC-A03** | `GET /v1/reviews/{id}/eligibility` | Retorna `200` com `record_id` populado |
| **TC-A04** | `GET /v1/reviews/{id}/extraction` e `/{record_id}` | Listagem e detalhe preservando `page`, `start_offset`, `end_offset`, `evidence_text` |
| **TC-A05** | `POST/GET /v1/reviews/{id}/synthesis-config` | Persistência e leitura da configuração de desfechos |
| **TC-A06** | `POST /v1/reviews/{id}/documents/{record_id}/upload` | Rejeita arquivo não-PDF (`400`) e confina `record_id` com traversal (`..%2F..%2Fevil`) dentro de `pdf_storage_path` |
| **TC-A07** | `GET /v1/reviews/{id}/report.html` | Resposta HTML escapa `<script>` (proteção contra Stored XSS) |

### Nível 5 — Testes de Frontend & Contratos Full-Stack (`prismai-web/src/__tests__/`)

| ID | Cenário | O que valida | Arquivo |
|---|---|---|---|
| **TC-FE01** | Contratos HTTP (`authApi`, `documentsApi`, `extractionApi`, `synthesisApi`, `searchApi`) | `authApi.login` envia JSON; URLs alinhadas (`/eligibility`, `/extraction`, `/synthesis-config`, `/import-runs`) | `prismai-web/src/__tests__/api-contracts.test.ts` |
| **TC-FE02** | Visualizações científicas (`RobTrafficLight`, `ForestPlot`, `FunnelPlot`) | Domínios `D1`–`D5`, `I²` sem multiplicação duplicada por 100, tolerância a `null` e listas vazias | `prismai-web/src/__tests__/prisma-visuals-and-jobs.test.ts` |
