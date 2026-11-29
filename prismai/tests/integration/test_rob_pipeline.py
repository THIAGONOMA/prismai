"""Integration test for the RoB graph with a fake LLM."""
from __future__ import annotations

import json

from prismai.core.models import RobResult
from prismai.graphs.rob import assess_rob


class FakeRobLLM:
    """Returns low-risk answers respecting Cochrane RoB 2 signalling polarity."""

    def invoke(self, prompt: str):
        import re

        from prismai.checks.rob2 import _RISK_ON_YES

        questions = re.findall(r"- (\d+\.\d+):", prompt)
        data = [
            {
                "question_id": q,
                "answer": "N" if q in _RISK_ON_YES else "Y",
                "reasoning": "Evidence supports favorable assessment.",
                "evidence_text": "randomized controlled trial with adequate blinding",
            }
            for q in questions
        ]

        class Resp:
            pass

        r = Resp()
        r.content = json.dumps(data)
        return r


_DOC = {
    "record_id": "rec-rob-1",
    "content_text": (
        "This was a randomized controlled trial with adequate blinding. "
        "All participants completed the study with no missing data."
    ),
    "sections": [
        {
            "title": "Methods",
            "page": 1,
            "start": 0,
            "text": (
                "This was a randomized controlled trial with adequate blinding. "
                "All participants completed the study with no missing data."
            ),
        },
    ],
}

_RECORD = {"id": "rec-rob-1", "titulo": "RoB Test", "abstract": "..."}


def test_rob_pipeline_all_low():
    resp, metrics = assess_rob(_DOC, _RECORD, FakeRobLLM())
    assert isinstance(resp.resultado, RobResult)
    assert resp.resultado.instrument == "rob2"
    assert resp.resultado.overall == "low"
    assert len(resp.resultado.domains) == 5
    for d in resp.resultado.domains:
        assert d.judgment == "low"
        assert all(a.evidence is not None for a in d.answers)
    assert "latencia_s" in metrics


class HighRiskLLM:
    """Returns high-risk answer for first question of each domain."""

    def invoke(self, prompt: str):
        import re

        from prismai.checks.rob2 import _RISK_ON_YES

        questions = re.findall(r"- (\d+\.\d+):", prompt)
        data = []
        for i, q in enumerate(questions):
            high_ans = "Y" if q in _RISK_ON_YES else "N"
            low_ans = "N" if q in _RISK_ON_YES else "Y"
            data.append({
                "question_id": q,
                "answer": high_ans if i == 0 else low_ans,
                "reasoning": "Test reasoning.",
                "evidence_text": "randomized controlled trial with adequate blinding",
            })

        class Resp:
            pass

        r = Resp()
        r.content = json.dumps(data)
        return r


def test_rob_pipeline_high_risk():
    resp, metrics = assess_rob(_DOC, _RECORD, HighRiskLLM())
    assert resp.resultado.overall == "high"
    for d in resp.resultado.domains:
        assert d.judgment in ("high", "some_concerns")
