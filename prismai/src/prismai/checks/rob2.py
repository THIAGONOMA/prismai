"""RoB 2 domain definitions and deterministic judgment logic."""
from __future__ import annotations


def _q(qid: str, text: str) -> dict:
    return {"id": qid, "text": text}


ROB2_DOMAINS: list[dict] = [
    {
        "id": "D1",
        "name": "Randomization process",
        "description": "Bias arising from the randomization process",
        "questions": [
            _q("1.1", "Was the allocation sequence random?"),
            _q("1.2", "Was the allocation sequence concealed until participants were enrolled?"),
            _q("1.3", "Did baseline differences suggest a problem with randomization?"),
        ],
    },
    {
        "id": "D2",
        "name": "Deviations from intended interventions",
        "description": "Bias due to deviations from intended interventions",
        "questions": [
            _q("2.1", "Were participants aware of their assigned intervention?"),
            _q("2.2", "Were carers/deliverers aware of the assigned intervention?"),
            _q("2.3", "Were there deviations from intended intervention due to trial context?"),
            _q("2.4", "Were these deviations likely to have affected the outcome?"),
            _q("2.5", "Were deviations from intended intervention balanced between groups?"),
            _q("2.6", "Was an appropriate analysis used to estimate assignment effect?"),
            _q("2.7", "Was there potential for a substantial impact on the result?"),
        ],
    },
    {
        "id": "D3",
        "name": "Missing outcome data",
        "description": "Bias due to missing outcome data",
        "questions": [
            _q("3.1", "Were data available for all or nearly all participants randomized?"),
            _q("3.2", "Is there evidence the result was not biased by missing outcome data?"),
            _q("3.3", "Could missingness in the outcome depend on its true value?"),
            _q("3.4", "Is it likely that missingness depended on its true value?"),
        ],
    },
    {
        "id": "D4",
        "name": "Measurement of the outcome",
        "description": "Bias in measurement of the outcome",
        "questions": [
            _q("4.1", "Was the method of measuring the outcome inappropriate?"),
            _q("4.2", "Could measurement of the outcome have differed between groups?"),
            _q("4.3", "Were outcome assessors aware of intervention received?"),
            _q("4.4", "Could assessment be influenced by knowledge of intervention?"),
            _q("4.5", "Is it likely assessment was influenced by knowledge of intervention?"),
        ],
    },
    {
        "id": "D5",
        "name": "Selection of the reported result",
        "description": "Bias in selection of the reported result",
        "questions": [
            _q("5.1", "Were data analysed per a pre-specified analysis plan?"),
            _q("5.2", "Is the result likely selected from multiple outcome measurements?"),
            _q("5.3", "Is the result likely selected from multiple eligible analyses?"),
        ],
    },
]


# RoB 2 signalling questions where "Y"/"PY" indicates potential risk of bias
# (reverse-coded relative to questions where "Y"/"PY" indicates low risk).
_RISK_ON_YES: frozenset[str] = frozenset({
    "1.3",
    "2.1", "2.2", "2.3", "2.4", "2.7",
    "3.3", "3.4",
    "4.1", "4.2", "4.3", "4.4", "4.5",
    "5.2", "5.3",
})


def julgar_dominio(domain_id: str, answers: list[dict]) -> str:
    """Map signalling question answers to domain judgment respecting RoB 2 polarity.

    NI (No Information) or empty answers never produce 'low' — minimum is some_concerns.
    """
    if not answers:
        return "some_concerns"

    has_high_signal = False
    has_concern_signal = False

    for item in answers:
        qid = str(item.get("question_id", ""))
        ans = item.get("answer", "NI")

        if ans == "NI":
            has_concern_signal = True
            continue

        if qid in _RISK_ON_YES:
            if ans == "Y":
                has_high_signal = True
            elif ans == "PY":
                has_concern_signal = True
            elif ans not in ("N", "PN"):
                has_concern_signal = True
        else:
            if ans == "N":
                has_high_signal = True
            elif ans == "PN":
                has_concern_signal = True
            elif ans not in ("Y", "PY"):
                has_concern_signal = True

    if has_high_signal:
        return "high"
    if has_concern_signal:
        return "some_concerns"
    return "low"


def julgar_geral(domain_judgments: list[str]) -> str:
    """Combine domain judgments into overall RoB judgment.

    low if non-empty and all low; high if any high or 3+ some_concerns; else some_concerns.
    """
    if not domain_judgments:
        return "some_concerns"
    if all(j == "low" for j in domain_judgments):
        return "low"
    n_high = sum(1 for j in domain_judgments if j == "high")
    n_concerns = sum(1 for j in domain_judgments if j == "some_concerns")
    if n_high >= 1 or n_concerns >= 3:
        return "high"
    return "some_concerns"
