"""API E2E contract & security tests validating all Fase P0 fixes."""
from __future__ import annotations

from pathlib import Path

import httpx
import pytest

from prismai.api.deps import get_repo, reset_repo
from prismai.api.jobs import reset_jobs
from prismai.api.main import app
from prismai.api.routers.auth import reset_auth_store
from prismai.config import settings


@pytest.fixture(autouse=True)
def _clean_state():
    reset_repo()
    reset_jobs()
    reset_auth_store()
    yield
    reset_repo()
    reset_jobs()
    reset_auth_store()


@pytest.fixture()
def client():
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")


@pytest.mark.asyncio
async def test_auth_register_and_login_json_contract(client):
    async with client:
        r_reg = await client.post(
            "/v1/auth/register",
            json={"org_name": "unicamp", "username": "thiago", "password": "secret-password-long-" + "x" * 80},
        )
        assert r_reg.status_code == 201
        assert "access_token" in r_reg.json()

        r_tok = await client.post(
            "/v1/auth/token",
            json={"username": "thiago", "password": "secret-password-long-" + "x" * 80},
        )
        assert r_tok.status_code == 200
        assert "access_token" in r_tok.json()

        r_bad = await client.post(
            "/v1/auth/token",
            json={"username": "thiago", "password": "wrong"},
        )
        assert r_bad.status_code == 401


@pytest.mark.asyncio
async def test_import_runs_endpoint_contract(client):
    async with client:
        r404 = await client.get("/v1/reviews/missing/import-runs")
        assert r404.status_code == 404

        await client.post("/v1/reviews", json={"id": "rev-imp"})
        await client.post(
            "/v1/reviews/rev-imp/records",
            json={"records": [{"id": "r1", "titulo": "Study 1", "abstract": "Abstract 1"}]},
        )
        r = await client.get("/v1/reviews/rev-imp/import-runs")
        assert r.status_code == 200
        runs = r.json()
        assert len(runs) == 1
        assert runs[0]["imported"] == 1
        assert runs[0]["duplicates"] == 0


@pytest.mark.asyncio
async def test_eligibility_extraction_and_synthesis_config_contracts(client):
    async with client:
        await client.post("/v1/reviews", json={"id": "rev-contracts"})
        repo = get_repo()

        await repo.add_eligibility_decision(
            "rev-contracts",
            {"record_id": "rec-1", "decision": "include", "confidence": "high", "reasons": ["ok"]},
        )
        r_elig = await client.get("/v1/reviews/rev-contracts/eligibility")
        assert r_elig.status_code == 200
        assert r_elig.json()[0]["record_id"] == "rec-1"

        await repo.add_extraction(
            "rev-contracts",
            {
                "record_id": "rec-1",
                "schema_version": "cochrane-default-v2",
                "status": "completed",
                "cells": [
                    {
                        "field": "n_total",
                        "block": "populacao",
                        "value": 120,
                        "value_type": "integer",
                        "page": 2,
                        "start_offset": 10,
                        "end_offset": 30,
                        "evidence_text": "120 students enrolled",
                        "confidence": "high",
                    }
                ],
            },
        )
        r_ext_list = await client.get("/v1/reviews/rev-contracts/extraction")
        assert r_ext_list.status_code == 200
        assert len(r_ext_list.json()) == 1

        r_ext_one = await client.get("/v1/reviews/rev-contracts/extraction/rec-1")
        assert r_ext_one.status_code == 200
        cell = r_ext_one.json()["cells"][0]
        assert cell["page"] == 2
        assert cell["evidence_text"] == "120 students enrolled"

        cfg = {
            "version": "v1",
            "outcomes": [{"key": "nota", "nome": "Nota final", "tipo": "continuous", "measure": "smd"}],
        }
        r_cfg_set = await client.post("/v1/reviews/rev-contracts/synthesis-config", json={"config": cfg})
        assert r_cfg_set.status_code == 200

        r_cfg_get = await client.get("/v1/reviews/rev-contracts/synthesis-config")
        assert r_cfg_get.status_code == 200
        assert r_cfg_get.json()["config"]["outcomes"][0]["key"] == "nota"


@pytest.mark.asyncio
async def test_document_upload_security_validation(client, tmp_path: Path, monkeypatch):
    monkeypatch.setattr(settings, "pdf_storage_path", str(tmp_path))
    async with client:
        await client.post("/v1/reviews", json={"id": "rev-sec"})

        # Reject non-PDF payload
        r_bad = await client.post(
            "/v1/reviews/rev-sec/documents/rec-1/upload",
            files={"file": ("evil.pdf", b"<html>not a pdf</html>", "application/pdf")},
        )
        assert r_bad.status_code == 400

        # Valid PDF with traversal-like record_id stays confined inside tmp_path
        r_ok = await client.post(
            "/v1/reviews/rev-sec/documents/..%2F..%2Fevil/upload",
            files={"file": ("paper.pdf", b"%PDF-1.4\n%test\n", "application/pdf")},
        )
        assert r_ok.status_code == 201
        saved = list(tmp_path.rglob("*.pdf"))
        assert len(saved) == 1
        assert saved[0].resolve().is_relative_to(tmp_path.resolve())


@pytest.mark.asyncio
async def test_report_html_escapes_xss(client):
    async with client:
        await client.post("/v1/reviews", json={"id": "rev-xss"})
        repo = get_repo()
        await repo.add_report(
            "rev-xss",
            {
                "kind": "prisma",
                "status": "draft",
                "flow_counts": {},
                "checklist": {"itens": [], "n_atendidos": 0},
                "sections": [{"key": "resultados", "titulo": "Resultados", "corpo": "<script>alert(1)</script>"}],
            },
        )
        r = await client.get("/v1/reviews/rev-xss/report.html")
        assert r.status_code == 200
        assert "<script>" not in r.text
        assert "&lt;script&gt;" in r.text
