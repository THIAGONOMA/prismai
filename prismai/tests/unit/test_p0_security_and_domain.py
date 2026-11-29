"""Unit tests covering all Fase P0 fixes: stats, grounding, report audit, XSS, SSRF, path traversal, auth."""
from __future__ import annotations

from pathlib import Path

import pytest

from prismai.auth.jwt import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from prismai.connectors.pdf_fetcher import _is_safe_url, safe_storage_path
from prismai.core.models import PrismaFlowCounts, ReportSection
from prismai.graphs.report import _auditor_numerico, _extrair_numeros, _numeros_validos
from prismai.report.render import render_html
from prismai.synthesis.dist import chi2_sf
from prismai.synthesis.effects import efeito_estudo
from prismai.synthesis.plot import forest_data, funnel_data_for_plot
from prismai.tools.literal import localizar_trecho_em_documento, localizar_trecho_literal


class TestChi2SfP0:
    @pytest.mark.parametrize("x,df", [(1.0, 20), (5.0, 50), (0.1, 100), (10.0, 30)])
    def test_small_x_large_df_stays_valid_probability(self, x: float, df: int):
        p = chi2_sf(x, df)
        assert 0.0 <= p <= 1.0

    def test_chi2_sf_monotonic_decreasing(self):
        vals = [chi2_sf(x, 20) for x in (1.0, 5.0, 15.0, 25.0, 40.0)]
        assert vals == sorted(vals, reverse=True)

    def test_chi2_sf_known_critical_value(self):
        assert abs(chi2_sf(3.841, 1) - 0.05) < 0.002


class TestEffectsGuardsP0:
    def test_md_zero_sample_size_returns_error(self):
        res = efeito_estudo(
            {
                "n_intervencao": 0,
                "n_controle": 20,
                "media_intervencao": 5.0,
                "dp_intervencao": 1.0,
                "media_controle": 4.0,
                "dp_controle": 1.0,
            },
            "md",
        )
        assert "erro" in res

    def test_md_negative_sd_returns_error(self):
        res = efeito_estudo(
            {
                "n_intervencao": 20,
                "n_controle": 20,
                "media_intervencao": 5.0,
                "dp_intervencao": -1.0,
                "media_controle": 4.0,
                "dp_controle": 1.0,
            },
            "md",
        )
        assert "erro" in res

    @pytest.mark.parametrize("measure", ["rr", "or"])
    def test_binary_events_exceeding_n_returns_error(self, measure: str):
        res = efeito_estudo(
            {
                "eventos_intervencao": 25,
                "n_intervencao": 20,
                "eventos_controle": 5,
                "n_controle": 20,
            },
            measure,
        )
        assert "erro" in res

    @pytest.mark.parametrize("measure", ["rr", "or"])
    def test_binary_negative_events_returns_error(self, measure: str):
        res = efeito_estudo(
            {
                "eventos_intervencao": -1,
                "n_intervencao": 20,
                "eventos_controle": 5,
                "n_controle": 20,
            },
            measure,
        )
        assert "erro" in res


class TestPlotDataNullSafetyP0:
    def test_forest_data_empty_and_none_fields(self):
        data = forest_data([], {"pooled_effect": None, "i2": None}, "smd")
        assert data["studies"] == []
        assert data["pooled"]["yi"] is None
        assert data["i2"] is None

    def test_funnel_data_empty(self):
        data = funnel_data_for_plot([], 0.0)
        assert data["points"] == []


class TestLiteralGuardsP0:
    @pytest.mark.parametrize("bad_query", ["", "   ", "a", "12", "\n\t"])
    def test_localizar_trecho_literal_rejects_empty_or_short(self, bad_query: str):
        res = localizar_trecho_literal("This randomized controlled trial enrolled 120 students.", bad_query)
        assert res["encontrado"] is False
        assert res["parcial"] is False

    @pytest.mark.parametrize("bad_query", ["", "   ", "a", "ab"])
    def test_localizar_trecho_em_documento_rejects_empty_or_short(self, bad_query: str):
        sections = [{"title": "Methods", "page": 1, "start": 0, "text": "Randomized controlled trial."}]
        res = localizar_trecho_em_documento(sections, bad_query)
        assert res["encontrado"] is False
        assert res["parcial"] is False


class TestReportNumericAuditorP0:
    def test_extracts_negative_numbers(self):
        nums = _extrair_numeros("O efeito agrupado foi -0.45 (IC 95%: -0.82 a -0.08).")
        assert -0.45 in nums
        assert 95.0 in nums
        assert -0.82 in nums
        assert -0.08 in nums

    def test_preserves_rounded_negative_and_prisma_constants(self):
        dossie = {
            "syntheses": [
                {"outcome_key": "pain", "pooled_effect": -0.45678, "ci_low": -0.823, "ci_high": -0.089, "i2": 24.64}
            ],
            "grade": [],
            "import_runs": [],
            "records": [{"id": "r1"}],
            "eligibility": [],
            "extractions": [],
            "rob": [],
        }
        flow = PrismaFlowCounts(identificados_total=10, estudos_incluidos=1)
        valid = _numeros_validos(dossie, flow)
        section = ReportSection(
            key="resultados",
            titulo="Resultados",
            corpo="Seguindo PRISMA 2020, o efeito foi -0.46 (IC 95%: -0.82 a -0.09, I2=24.6%).",
            numeros_citados=_extrair_numeros(
                "Seguindo PRISMA 2020, o efeito foi -0.46 (IC 95%: -0.82 a -0.09, I2=24.6%)."
            ),
        )
        audited = _auditor_numerico(section, valid)
        assert audited.flags == []
        assert "[REMOVIDO]" not in audited.corpo

    def test_removes_fabricated_number(self):
        flow = PrismaFlowCounts(identificados_total=10)
        valid = _numeros_validos({}, flow)
        corpo = "Foram identificados 10 estudos e 987654 participantes."
        section = ReportSection(
            key="metodos",
            titulo="Métodos",
            corpo=corpo,
            numeros_citados=_extrair_numeros(corpo),
        )
        audited = _auditor_numerico(section, valid)
        assert len(audited.flags) == 1
        assert "[REMOVIDO]" in audited.corpo
        assert "987654" not in audited.corpo


class TestRenderHtmlXssP0:
    def test_escapes_script_and_html_tags(self):
        report = {
            "sections": [
                {"titulo": "Resultados", "corpo": "<script>alert('xss')</script><img src=x onerror=alert(1)>"}
            ]
        }
        html_out = render_html(report, PrismaFlowCounts(), {"itens": [], "n_atendidos": 0})
        assert "<script>" not in html_out
        assert "&lt;script&gt;" in html_out
        assert "<img " not in html_out


class TestStorageAndSsrfSecurityP0:
    @pytest.mark.parametrize(
        "review_id,record_id",
        [
            ("../../etc", "passwd"),
            ("rev-1", "../../etc/passwd"),
            ("rev-1", "/etc/shadow"),
            ("rev-1", "10.1234/journal.pone.0123456"),
            ("rev-1", "https://openalex.org/W2741809807"),
        ],
    )
    def test_safe_storage_path_always_confined(self, tmp_path: Path, review_id: str, record_id: str):
        dest = safe_storage_path(str(tmp_path), review_id, record_id)
        assert dest.resolve().is_relative_to(tmp_path.resolve())
        assert dest.suffix == ".pdf"

    @pytest.mark.parametrize(
        "url",
        [
            "file:///etc/passwd",
            "ftp://example.com/a.pdf",
            "http://localhost/secret.pdf",
            "http://127.0.0.1:8000/secret.pdf",
            "http://169.254.169.254/latest/meta-data/",
            "http://10.0.0.1/internal.pdf",
            "http://metadata.google.internal/computeMetadata/v1/",
        ],
    )
    def test_ssrf_blocks_unsafe_urls(self, url: str):
        assert _is_safe_url(url) is False


class TestAuthJwtAndBcryptP0:
    def test_hash_and_verify_standard_and_long_password(self):
        for pw in ("senha-segura-123", "p" * 120):
            hashed = hash_password(pw)
            assert hashed != pw
            assert verify_password(pw, hashed) is True
            assert verify_password(pw + "x", hashed) is False

    def test_jwt_roundtrip_contains_claims(self):
        token = create_access_token(org_id="org-1", sub="pesquisador")
        payload = decode_access_token(token)
        assert payload["org_id"] == "org-1"
        assert payload["sub"] == "pesquisador"
        assert "iat" in payload
        assert "exp" in payload
