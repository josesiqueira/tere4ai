"""Unit tests for the MILESTONE3 HTTP facade (DEC-08, REF-31).

The facade calls the same pure functions the MCP server exposes over the
real committed graph dumps. All paid model constructors are monkeypatched
to FakeClient, so NO model API is ever called from this file. Runtime log
writes are redirected to tmp_path.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from tests.fixtures.model_parameters import declared, write_table
from tests.unit.test_explain_trace_spans import hleg_pair_listed_as_on_disk

import tere4ai.http_facade.app as facade
from tere4ai.align_hleg.hleg_source import REFUSAL_PREFIX
from tere4ai.elicit_features.elicitor import DOMAIN_DROP_OUTSIDE_REASON
from tere4ai.extract_norms.model_clients import FakeClient
from tere4ai.ingest.hleg_text import RECORD_FILE, TEXT_FILE
from tere4ai.judge import config as config_module
from tere4ai.judge.config import ModelConfigError
from tere4ai.mcp_server.removed_facts import domain_refusal
from tere4ai.mcp_server.tools import (
    BANNED_CLAIM_TERMS,
    SECTION_8_ENVELOPE_FIELDS,
    strip_verbatim_quote_fields,
)

# The judged dumps are published build artifacts (gitignored), so a fresh
# clone has none; skip cleanly instead of failing, checking the same dump
# location the facade itself resolves (default dir or TERE4AI_DUMP_DIR).
_DUMP_DIR = Path(os.environ.get(facade.DUMP_DIR_ENV) or facade.DEFAULT_DUMP_DIR)
pytestmark = pytest.mark.skipif(
    not all(
        (_DUMP_DIR / name).is_file()
        for name in ("layer1.json", "norms_core.json", "alignments_core.json")
    ),
    reason="graph dumps not present (published build artifacts; see README quick start)",
)

# Triage scenario: hospital emergency-department triage support. All
# prohibition-relevant flags are known false, so the deterministic ladder
# settles on high_risk via Annex III point 5(d) (emergency healthcare
# patient triage, B184) without a review downgrade.
TRIAGE_FEATURES = {
    "description": (
        "An AI triage assistant that prioritises emergency department "
        "patients by predicted urgency to support clinician decisions."
    ),
    # B185 (P19): healthcare to essential_services, the description states an
    # emergency healthcare patient triage system, Annex III point 5(d).
    "domain": "essential_services",
    "autonomy": "advisory",
    "flags": {
        "annex_iii_5d_emergency_calls": True,
        "subliminal_or_manipulative": False,
        "exploits_vulnerabilities": False,
        "social_scoring": False,
        "predictive_policing_profiling": False,
        "facial_image_scraping": False,
        "emotion_recognition_workplace_or_education": False,
        "biometric_categorisation": False,
        "real_time_remote_biometric_public": False,
        "annex_iii_6a_victim_risk": False,
        "annex_iii_6b_polygraphs": False,
        "annex_iii_6c_evidence_reliability": False,
        "annex_iii_6d_offending_risk": False,
        "annex_iii_6e_profiling": False,
        "generates_nonconsensual_intimate_material": False,
        "generates_csam": False,
    },
}

ACCEPTED_NORM_ID = "norm:eu-ai-act:article-9:paragraph-1:n1"
ACCEPTED_NORM_ID_2 = "norm:eu-ai-act:article-9:paragraph-2:n2"

SCORES = {
    "semantic_similarity": 0.9,
    "normative_relevance": 0.85,
    "operational_utility": 0.8,
    "evidence_strength": 0.75,
    "judge_confidence": 0.9,
}
JUDGE_ACCEPT = json.dumps(
    {"verdict": "accepted", "scores": SCORES, "rationale": "Grounded in the cited norms."}
)


@pytest.fixture()
def client():
    with TestClient(facade.create_app()) as test_client:
        yield test_client


@pytest.fixture()
def fake_models(monkeypatch, tmp_path):
    """Install FakeClient constructors so paid endpoints never hit a network."""
    # Runtime logs go to tmp_path, never the repo review queue.
    monkeypatch.setattr(
        "tere4ai.mcp_server.evidence.DEFAULT_LOG_PATH", tmp_path / "runtime_log.jsonl"
    )
    monkeypatch.setattr(
        "tere4ai.mcp_server.backlog.DEFAULT_LOG_PATH", tmp_path / "runtime_log.jsonl"
    )

    def install(gen_scripted: dict, judge_scripted: dict) -> None:
        monkeypatch.setattr(facade, "load_model_config", lambda env=None: None)
        monkeypatch.setattr(
            facade, "OpenAIGenerator", lambda cfg: FakeClient(gen_scripted, model="fake-generator")
        )
        monkeypatch.setattr(
            facade, "AnthropicJudge", lambda cfg: FakeClient(judge_scripted, model="fake-judge")
        )

    return install


def test_health_reports_graph_and_norms_builds(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["graph_version"].startswith("build-")
    assert body["norms_build"].startswith("build-")


# B99 (spec F D-F29): the effort and temperature come from the declared table
def test_health_names_the_runtime_judge_and_its_declared_effort_and_temperature(client, monkeypatch, tmp_path):
    monkeypatch.setattr(facade, "load_dotenv_once", lambda: None)
    for retired in config_module.RETIRED_EFFORT_VARIABLES:  # a developer shell cannot change the answer
        monkeypatch.delenv(retired, raising=False)
    monkeypatch.setenv("TERE4AI_JUDGE_MODEL", "claude-test-pinned")
    monkeypatch.setattr(config_module, "MODEL_PARAMETERS_PATH", write_table(
        tmp_path / "model_parameters.json", declared("claude-test-pinned", "anthropic", temperature="N/A")))
    body = client.get("/api/health").json()
    assert body["runtime_judge"] == {"model": "claude-test-pinned", "effort": "xhigh", "temperature": "N/A",
                                     "declaration_error": None}


# B99 (spec F D-F29): the effort and temperature come from the declared table
def test_health_reports_null_values_and_the_reason_for_an_undeclared_runtime_judge(client, monkeypatch, tmp_path):
    monkeypatch.setattr(facade, "load_dotenv_once", lambda: None)
    for retired in config_module.RETIRED_EFFORT_VARIABLES:  # a developer shell cannot change the answer
        monkeypatch.delenv(retired, raising=False)
    monkeypatch.setenv("TERE4AI_JUDGE_MODEL", "claude-test-pinned")
    monkeypatch.setattr(config_module, "MODEL_PARAMETERS_PATH", write_table(tmp_path / "model_parameters.json"))
    judge = client.get("/api/health").json()["runtime_judge"]
    assert judge["model"] == "claude-test-pinned" and judge["effort"] is None and judge["temperature"] is None
    assert judge["declaration_error"].startswith(
        "configuration error: config/model_parameters.json declares no row for model 'claude-test-pinned'")


def test_health_says_so_when_no_runtime_judge_is_configured(client, monkeypatch):
    monkeypatch.setattr(facade, "load_dotenv_once", lambda: None)
    monkeypatch.delenv("TERE4AI_JUDGE_MODEL", raising=False)
    assert client.get("/api/health").json()["runtime_judge"] == {
        "model": None, "effort": None, "temperature": None, "declaration_error": "TERE4AI_JUDGE_MODEL is not set"}


def test_health_loads_dotenv_before_reading_the_runtime_judge(client, monkeypatch):
    calls = []
    monkeypatch.setattr(facade, "load_dotenv_once", lambda: calls.append(1))
    client.get("/api/health")
    assert calls == [1]


def test_classify_triage_scenario_is_high_risk_with_annex_iii_citation(client):
    response = client.post("/api/classify", json={"features": TRIAGE_FEATURES})
    assert response.status_code == 200
    envelope = response.json()
    assert envelope["answer"]["risk_category"] == "high_risk"
    assert envelope["answer"]["annex_iii_category"] == "eu-ai-act:annex-iii:point-5"
    assert envelope["status"] == "potentially_applicable"
    assert "eu-ai-act:annex-iii:point-5" in envelope["source_nodes"]
    assert "eu-ai-act:article-6:paragraph-2" in envelope["source_nodes"]
    assert envelope["source_spans"]
    assert envelope["non_legal_advice_notice"]
    # Deterministic and free: no paid marker.
    assert facade.PAID_HEADER not in response.headers


def test_classify_high_risk_answer_carries_its_article_50_duty_through_the_facade(client):
    """DEC-18 (B36.2), research case 5 over HTTP: the list survives the
    serialization boundary beside high_risk."""
    features = {**TRIAGE_FEATURES, "flags": {**TRIAGE_FEATURES["flags"], "interacts_with_natural_persons": True}}
    envelope = client.post("/api/classify", json={"features": features}).json()
    assert envelope["answer"]["risk_category"] == "high_risk"
    assert envelope["answer"]["transparency_duties"] == ["eu-ai-act:article-50:paragraph-1"]
    assert "eu-ai-act:article-50:paragraph-1" in envelope["source_nodes"]


def test_classify_invalid_features_surfaces_schema_errors_cleanly(client):
    # Schema-invalid input is refused, not assessed, so it surfaces
    # rejected_as_unsupported. not_applicable is reserved for a well-formed
    # system that is genuinely out of scope; a consumer reading only status
    # must not mistake a rejected input for that benign determination.
    response = client.post(
        "/api/classify", json={"features": {"description": "short", "bogus_field": 1}}
    )
    assert response.status_code == 200
    envelope = response.json()
    assert envelope["status"] == "rejected_as_unsupported"
    assert envelope["answer"]["risk_category"] is None
    # DEC-18: no rule ran, so prohibited is unknown, and null survives the
    # serialization boundary (never coerced to false).
    assert envelope["answer"]["unacceptable_risk"] is None
    # DEC-18 (B36.2): the list is present on the rejected answer, empty.
    assert envelope["answer"]["transparency_duties"] == []
    assert any("schema validation" in fact for fact in envelope["missing_facts"])
    # B185 Task 6 (spec G D-G92 (9), ruling P14): a refused input carries no
    # Article 27(1) block; the key survives the serialization boundary, null.
    assert "fria" in envelope["answer"] and envelope["answer"]["fria"] is None

    # No regression: a well-formed, genuinely out-of-scope system still returns
    # not_applicable, keeping the rejection and the in-scope verdict distinct.
    from tere4ai.mcp_server.classify import (
        ANNEX_III_RELEVANT_FLAGS,
        ARTICLE_6_1_FLAGS,
        PROHIBITION_RELEVANT_FLAGS,
    )

    all_false = dict.fromkeys(
        (
            *PROHIBITION_RELEVANT_FLAGS,
            *ANNEX_III_RELEVANT_FLAGS,
            *ARTICLE_6_1_FLAGS,
        ),
        False,
    )
    valid = client.post(
        "/api/classify",
        json={
            "features": {
                "description": "Movie recommendation engine for a streaming service.",
                "flags": all_false,
            }
        },
    )
    assert valid.status_code == 200
    valid_envelope = valid.json()
    assert valid_envelope["status"] == "not_applicable"
    assert valid_envelope["answer"]["risk_category"] == "minimal_risk"


def test_requirements_returns_grouped_accepted_norms(client):
    classification = client.post("/api/classify", json={"features": TRIAGE_FEATURES}).json()
    response = client.post("/api/requirements", json={"classification": classification})
    assert response.status_code == 200
    envelope = response.json()
    grouped = envelope["answer"]["requirements_by_article"]
    assert "article-9" in grouped
    assert all(
        entry["norm_id"] and entry["source_span_id"] for entry in grouped["article-9"]
    )
    summary = envelope["answer"]["summary"]
    assert summary["returned"] == summary["total_accepted_in_scope"] > 0
    assert envelope["status"] == "applicable_missing_evidence"
    assert "eu-ai-act:article-9" in envelope["source_nodes"]


def test_evidence_unknown_norm_id_returns_clean_404(client, fake_models):
    fake_models({}, {})
    response = client.post(
        "/api/evidence",
        json={
            "norm_id": "norm:eu-ai-act:article-999:n1",
            "artifact_type": "test_report",
            "content": "some evidence text",
        },
    )
    assert response.status_code == 404
    body = response.json()
    assert "unknown norm_id" in body["error"]
    assert "Traceback" not in json.dumps(body)


def test_evidence_known_norm_passes_envelope_through_with_paid_header(client, fake_models):
    quote = "We maintain a documented risk management system"
    content = quote + " reviewed quarterly with tracked mitigations."
    gen_response = json.dumps(
        {
            "assessment": "satisfied",
            "quotes": [quote],
            "gaps": [],
            "rationale": "The plan documents the risk management system.",
        }
    )
    fake_models(
        {ACCEPTED_NORM_ID: gen_response},
        {"evaluate_project_evidence": JUDGE_ACCEPT},
    )
    response = client.post(
        "/api/evidence",
        json={
            "norm_id": ACCEPTED_NORM_ID,
            "artifact_type": "risk_management_plan",
            "content": content,
        },
    )
    assert response.status_code == 200
    assert response.headers[facade.PAID_HEADER] == "true"
    envelope = response.json()
    assert envelope["status"] == "satisfied_with_evidence"
    assert envelope["judge_verdict"] == "accepted"
    assert envelope["answer"]["assessment"] == "satisfied"
    assert envelope["answer"]["quotes"] == [quote]
    assert envelope["answer"]["judge_rationale"] == "Grounded in the cited norms."
    assert envelope["source_nodes"] == ["eu-ai-act:article-9:paragraph-1"]
    assert envelope["source_spans"] == [{"span_id": "span:009.001"}]


def test_tailored_requirements_cite_only_input_norm_ids(client, fake_models):
    gen_response = json.dumps(
        {
            "tailored_requirements": [
                {
                    "title": "Establish the risk management system",
                    "description": "Stand up a documented, maintained risk process.",
                    "norm_ids": [ACCEPTED_NORM_ID],
                    "suggested_evidence": ["risk_management_plan"],
                    "priority": "must",
                },
                {
                    "title": "Hallucinated tailored requirement",
                    "description": "Cites a norm outside the input set.",
                    "norm_ids": ["norm:eu-ai-act:article-999:n1"],
                    "suggested_evidence": [],
                    "priority": "must",
                },
            ]
        }
    )
    fake_models(
        {"UNTRUSTED PROJECT CONTEXT": gen_response},
        {"generate_tailored_requirements": JUDGE_ACCEPT},
    )
    response = client.post(
        "/api/tailored-requirements",
        json={
            "norm_ids": [ACCEPTED_NORM_ID, ACCEPTED_NORM_ID_2],
            "system_context": "Hospital triage support system, advisory only.",
        },
    )
    assert response.status_code == 200
    assert response.headers[facade.PAID_HEADER] == "true"
    envelope = response.json()
    input_ids = {ACCEPTED_NORM_ID, ACCEPTED_NORM_ID_2}
    assert envelope["answer"]["tailored_requirements"], "at least one tailored requirement must survive"
    for tailored_requirement in envelope["answer"]["tailored_requirements"]:
        assert set(tailored_requirement["norm_ids"]) <= input_ids
    # The hallucinated citation never surfaces; it is dropped and counted.
    assert envelope["answer"]["dropped_tailored_requirements"] == 1
    assert envelope["status"] == "applicable_missing_evidence"
    assert envelope["judge_verdict"] == "accepted"


def test_tailored_requirements_unknown_norm_ids_return_clean_404(client, fake_models):
    fake_models({}, {})
    response = client.post(
        "/api/tailored-requirements",
        json={"norm_ids": ["norm:nope:n1"], "system_context": "ctx"},
    )
    assert response.status_code == 404
    assert response.json()["unknown_norm_ids"] == ["norm:nope:n1"]


def test_missing_dumps_yield_clean_503_payload(tmp_path):
    with TestClient(facade.create_app(tmp_path)) as bad_client:
        health = bad_client.get("/api/health")
        assert health.status_code == 503
        assert health.json()["ok"] is False
        assert "graph dumps unavailable" in health.json()["error"]
        classify = bad_client.post("/api/classify", json={"features": TRIAGE_FEATURES})
        assert classify.status_code == 503
        assert "graph dumps unavailable" in classify.json()["error"]
        assert "Traceback" not in classify.text


def test_model_config_error_returns_clean_json_error(client, monkeypatch):
    message = (
        "missing model configuration: OPENAI_API_KEY (generator API key). "
        "Set these in .env (see .env.example); the pipeline never falls "
        "back to defaults."
    )

    def raise_config_error(env=None):
        raise ModelConfigError(message)

    monkeypatch.setattr(facade, "load_model_config", raise_config_error)
    response = client.post(
        "/api/evidence",
        json={
            "norm_id": ACCEPTED_NORM_ID,
            "artifact_type": "risk_management_plan",
            "content": "some evidence",
        },
    )
    assert response.status_code == 503
    body = response.json()
    assert body["error"] == message
    assert "Traceback" not in response.text


def test_elicit_returns_a_proposal_envelope(client, fake_models):
    """Elicitation returns a requires_human_review envelope with features."""
    features = {
        "description": "A spam filter for a small team inbox, quarantines mail retrievably.",
        "domain": "email",
        "autonomy": "full",
        "flags": {
            "annex_iii_5a_public_benefits": False,
            "creditworthiness_evaluation": False,
            "life_health_insurance_risk_pricing": False,
            "annex_iii_5d_emergency_calls": False,
            "subliminal_or_manipulative": False,
            "exploits_vulnerabilities": False,
            "social_scoring": False,
            "predictive_policing_profiling": False,
            "facial_image_scraping": False,
            "emotion_recognition_workplace_or_education": False,
            "biometric_categorisation": False,
            "real_time_remote_biometric_public": False,
            "annex_iii_6a_victim_risk": False,
            "annex_iii_6b_polygraphs": False,
            "annex_iii_6c_evidence_reliability": False,
            "annex_iii_6d_offending_risk": False,
            "annex_iii_6e_profiling": False,
        },
    }
    # B10: the default prompt is v6, whose reply carries "features" and a
    # quote of the description per fact. The answer gains quotes, dropped
    # and the prompt record over the served build; the one flag quoted with
    # words the description does not have is dropped and named once.
    quote = "A spam filter for a small team inbox"
    quotes = {"domain": quote, "autonomy": quote}
    quotes.update({f"flags.{name}": quote for name in features["flags"]})
    quotes["flags.social_scoring"] = "it never scores anyone socially"
    gen_response = json.dumps({"features": features, "quotes": quotes})
    fake_models(
        {"spam filter": gen_response},
        {},
    )
    resp = client.post(
        "/api/elicit",
        json={"description": "A spam filter for a small team inbox, "
                             "quarantines mail retrievably."},
    )
    assert resp.status_code == 200
    env = resp.json()
    assert env["status"] == "requires_human_review"
    assert resp.headers.get(facade.PAID_HEADER) == "true"
    answer = env["answer"]
    assert set(answer) == {"features", "quotes", "dropped", "notes", "prompt"}
    # B185 (DEC-33): the proposed domain "email" is not a value of the schema,
    # so the elicitor drops it before the quote check and names it first.
    assert "domain" not in answer["features"] and "domain" not in answer["quotes"]
    assert answer["quotes"]["autonomy"] == {"text": quote, "start": 0, "end": len(quote)}
    assert answer["dropped"] == [
        {"path": "domain", "reason": DOMAIN_DROP_OUTSIDE_REASON.format(refusal=domain_refusal("email"))},
        {"path": "flags.social_scoring", "reason": "quote not in the description"},
    ]
    assert "social_scoring" not in answer["features"]["flags"]
    # B160: to v8 (deployer_kind).
    # B184: to v9 (DEC-32).
    # B185: to v10 (DEC-33).
    # B187: to v11 (DEC-34).
    # B191: to v12 (DEC-35).
    assert answer["prompt"]["version"] == "v12"
    assert re.fullmatch(r"[0-9a-f]{64}", answer["prompt"]["template_sha256"])
    served = client.app.state.served.dump["build"]["build_id"]
    assert answer["prompt"]["graph_version"] == served == env["graph_version"]
    named = [m for m in env["missing_facts"] if "social_scoring" in m]
    assert named == ["flags.social_scoring dropped: quote not in the description"]


def test_elicit_names_a_proposed_fact_outside_the_schema_in_the_notes(client, fake_models):
    """B184 fix round 1 (M7): a flag the schema does not define is not kept,
    and the answer's notes name it, as the MCP tool's answer does."""
    quote = "A spam filter for a small team inbox"
    gen_response = json.dumps({
        "features": {"flags": {"social_scoring": False, "employment_decisions": False}},
        "quotes": {"flags.social_scoring": quote, "flags.employment_decisions": quote},
    })
    fake_models({"spam filter": gen_response}, {})
    resp = client.post(
        "/api/elicit",
        json={"description": "A spam filter for a small team inbox, "
                             "quarantines mail retrievably."},
    )
    assert resp.status_code == 200
    answer = resp.json()["answer"]
    assert answer["features"]["flags"] == {"social_scoring": False}
    assert answer["dropped"] == []
    assert [n for n in answer["notes"] if "employment_decisions" in n] == [
        "flags.employment_decisions was proposed but is not a fact of the schema; it was not kept"
    ]


def test_elicit_degrades_without_model_config(client, monkeypatch):
    """Missing model config returns clean 503."""
    message = (
        "missing model configuration: OPENAI_API_KEY (generator API key). "
        "Set these in .env (see .env.example); the pipeline never falls "
        "back to defaults."
    )

    def raise_config_error(env=None):
        raise ModelConfigError(message)

    monkeypatch.setattr(facade, "load_model_config", raise_config_error)
    resp = client.post(
        "/api/elicit",
        json={"description": "A spam filter for a small team inbox, "
                             "quarantines mail retrievably."},
    )
    assert resp.status_code == 503
    assert "error" in resp.json()


def test_elicit_rejects_short_description(client):
    resp = client.post("/api/elicit", json={"description": "hi"})
    assert resp.status_code == 422


def test_discovery_endpoints(client):
    r = client.get("/llms.txt")
    assert r.status_code == 200
    assert "does not certify" in r.text and "classify" in r.text

    r = client.get("/.well-known/tere4ai.json")
    assert r.status_code == 200
    doc = r.json()
    assert doc["endpoints"]["evidence"]["paid"] is True
    assert doc["endpoints"]["classify"]["paid"] is False
    assert "compliant" not in " ".join(doc["status_vocabulary"])


def test_discovery_advertises_exactly_the_real_api_routes(client):
    """The .well-known endpoints block must match the app's real /api routes.

    That block is a hand-maintained literal in the facade, so it can drift
    from reality: an added, renamed, or removed endpoint would silently make
    the agent-readiness contract lie. This pins the advertisement to the
    actual FastAPI routes in both directions, so drift fails the build
    (architecture Section 8 honesty; the agent-readiness surface, task 36).
    """
    import re

    from fastapi.routing import APIRoute

    def _template(path: str) -> str:
        # Normalise FastAPI path-converter annotations ({id:path}) to the
        # human-facing template ({id}) the discovery doc advertises; the
        # converter is an internal routing detail, not part of the contract.
        return re.sub(r"\{(\w+):[^}]+\}", r"{\1}", path)

    doc = client.get("/.well-known/tere4ai.json").json()
    advertised = {
        (meta["method"], _template(meta["path"])) for meta in doc["endpoints"].values()
    }
    real_api = {
        (method, _template(route.path))
        for route in client.app.routes
        if isinstance(route, APIRoute) and route.path.startswith("/api/")
        for method in route.methods
        if method in {"GET", "POST"}
    }
    assert advertised == real_api, (
        f"discovery drift: advertised-not-real={advertised - real_api}, "
        f"real-not-advertised={real_api - advertised}"
    )


# Explanation and trace endpoints (deterministic, free) ------------------------


def test_explain_endpoint_returns_full_explanation(client):
    response = client.post("/api/explain", json={"norm_id": ACCEPTED_NORM_ID})
    assert response.status_code == 200
    envelope = response.json()
    dump = client.app.state.served.dump
    if hleg_pair_listed_as_on_disk(dump):
        assert envelope["status"] == "satisfied_with_evidence"
        assert not any(f.startswith(REFUSAL_PREFIX) for f in envelope["missing_facts"])
    else:
        assert envelope["status"] == "requires_human_review"
        assert any(f.startswith(REFUSAL_PREFIX) and TEXT_FILE in f and RECORD_FILE in f
                   for f in envelope["missing_facts"])
    answer = envelope["answer"]
    assert answer["norm_id"] == ACCEPTED_NORM_ID
    assert "risk management system" in answer["source"]["text"]
    assert answer["hleg_alignments"]["accepted"]
    assert answer["span_trace"]
    assert envelope["non_legal_advice_notice"]
    # Deterministic and free: no paid marker.
    assert facade.PAID_HEADER not in response.headers


def test_explain_endpoint_unknown_norm_is_clean_envelope(client):
    response = client.post(
        "/api/explain", json={"norm_id": "norm:eu-ai-act:article-999:n1"}
    )
    assert response.status_code == 200
    envelope = response.json()
    assert envelope["status"] == "not_applicable"
    assert envelope["answer"]["found"] is False
    assert envelope["missing_facts"]
    assert "Traceback" not in response.text


def test_trace_endpoint_hleg_id_returns_reified_chains(client):
    response = client.post(
        "/api/trace", json={"id": "hleg:technical-robustness-and-safety"}
    )
    assert response.status_code == 200
    envelope = response.json()
    answer = envelope["answer"]
    assert answer["mode"] == "hleg_target"
    assert answer["assertion_count"] >= 1
    for assertion in answer["assertions"]:
        assert assertion["mapping_run"]["generator_model"]
        assert assertion["judge_run"]["judge_model"]
        assert assertion["evidence"]["source_evidence_span_ids"]
        assert assertion["evidence"]["target_evidence_span_ids"]
    assert facade.PAID_HEADER not in response.headers


def test_trace_endpoint_unknown_id_is_clean_envelope(client):
    response = client.post("/api/trace", json={"id": "hleg:no-such-requirement"})
    assert response.status_code == 200
    envelope = response.json()
    assert envelope["status"] == "not_applicable"
    assert envelope["answer"]["found"] is False


def test_trace_batch_passes_through_one_envelope_per_unique_id(client):
    unknown = "norm:eu-ai-act:article-999:n1"
    response = client.post(
        "/api/trace/batch",
        json={"ids": [ACCEPTED_NORM_ID, unknown, ACCEPTED_NORM_ID]},
    )
    assert response.status_code == 200
    envelopes = response.json()["envelopes"]
    # Duplicate ids collapse to one envelope each.
    assert set(envelopes) == {ACCEPTED_NORM_ID, unknown}
    # Every entry is a full Section 8 envelope, the unknown id included.
    for envelope in envelopes.values():
        assert set(envelope) == set(SECTION_8_ENVELOPE_FIELDS)
    known = envelopes[ACCEPTED_NORM_ID]
    assert known["answer"]["found"] is True
    assert known["answer"]["mode"] == "norm"
    assert known["answer"]["assertion_count"] >= 1
    # The unknown id degrades to its own clean envelope; it never fails the
    # batch or raises.
    degraded = envelopes[unknown]
    assert degraded["status"] == "not_applicable"
    assert degraded["answer"]["found"] is False
    assert degraded["missing_facts"]
    # Deterministic and free: no paid marker.
    assert facade.PAID_HEADER not in response.headers


def test_trace_batch_top_level_carries_notice_and_version(client):
    """C8 fix: the batch wrapper is itself a user-facing response, so its
    top-level object must carry the legal notice and graph_version alongside
    the per-item envelopes. These assertions fail before the fix (the wrapper
    had only the 'envelopes' key) and pass after it; the inner envelopes stay
    untouched."""
    response = client.post("/api/trace/batch", json={"ids": [ACCEPTED_NORM_ID]})
    assert response.status_code == 200
    body = response.json()
    assert body["non_legal_advice_notice"]
    assert body["graph_version"].startswith("build-")
    # Inner envelopes are unchanged: still one full Section 8 envelope per id.
    assert set(body["envelopes"][ACCEPTED_NORM_ID]) == set(SECTION_8_ENVELOPE_FIELDS)


def test_trace_batch_rejects_empty_ids(client):
    response = client.post("/api/trace/batch", json={"ids": []})
    assert response.status_code == 422


def test_trace_batch_system_fields_have_no_banned_terms(client):
    """DEC-08 scoped scan over the batch payload: after scrubbing the
    verbatim-quote fields (alignment quotes, rationales), no banned claim
    term may remain anywhere in the response."""
    response = client.post("/api/trace/batch", json={"ids": [ACCEPTED_NORM_ID]})
    assert response.status_code == 200
    serialized = json.dumps(strip_verbatim_quote_fields(response.json())).lower()
    for term in BANNED_CLAIM_TERMS:
        assert term not in serialized
        assert term.replace(" ", "_") not in serialized


def test_elicit_system_fields_have_no_banned_terms(client, fake_models):
    """DEC-08 scoped scan over the elicit payload: after scrubbing the
    verbatim-quote fields, no banned claim term may remain anywhere in
    the response."""
    features = {
        "description": "A spam filter for a small team inbox, quarantines mail retrievably.",
        "domain": "email",
        "autonomy": "full",
        "flags": {
            "annex_iii_5a_public_benefits": False,
            "creditworthiness_evaluation": False,
            "life_health_insurance_risk_pricing": False,
            "annex_iii_5d_emergency_calls": False,
            "subliminal_or_manipulative": False,
            "exploits_vulnerabilities": False,
            "social_scoring": False,
            "predictive_policing_profiling": False,
            "facial_image_scraping": False,
            "emotion_recognition_workplace_or_education": False,
            "biometric_categorisation": False,
            "real_time_remote_biometric_public": False,
            "annex_iii_6a_victim_risk": False,
            "annex_iii_6b_polygraphs": False,
            "annex_iii_6c_evidence_reliability": False,
            "annex_iii_6d_offending_risk": False,
            "annex_iii_6e_profiling": False,
        },
    }
    # B10: the default prompt is v6, whose reply carries "features" and a
    # quote of the description per fact; without the quotes the answer would
    # be None and the scan would pass over an empty payload.
    quote = "A spam filter for a small team inbox"
    quotes = {"domain": quote, "autonomy": quote}
    quotes.update({f"flags.{name}": quote for name in features["flags"]})
    gen_response = json.dumps({"features": features, "quotes": quotes})
    fake_models(
        {"spam filter": gen_response},
        {},
    )
    response = client.post(
        "/api/elicit",
        json={"description": "A spam filter for a small team inbox, "
                             "quarantines mail retrievably."},
    )
    assert response.status_code == 200
    # B185 (DEC-33): the proposed domain "email" is dropped by the elicitor.
    assert "domain" not in response.json()["answer"]["features"]
    assert {"path": "domain", "reason": DOMAIN_DROP_OUTSIDE_REASON.format(refusal=domain_refusal("email"))} in (
        response.json()["answer"]["dropped"]
    )
    serialized = json.dumps(strip_verbatim_quote_fields(response.json())).lower()
    for term in BANNED_CLAIM_TERMS:
        assert term not in serialized
        assert term.replace(" ", "_") not in serialized


def test_span_endpoint_returns_verified_slice(client):
    response = client.get("/api/span/span:009.001")
    assert response.status_code == 200
    body = response.json()
    assert body["span_id"] == "span:009.001"
    assert "risk management system" in body["text"]
    assert len(body["sha256"]) == 64
    assert facade.PAID_HEADER not in response.headers


def test_span_endpoint_carries_section_8_envelope(client):
    """C8 fix: the span route is user-facing, so its response must carry the
    Section 8 legal notice, status, and graph_version, while still exposing the
    verified span bytes and checksum for existing consumers. These assertions
    fail before the fix (the route returned a bare span object) and pass after
    it (the slice is wrapped in the envelope and merged with the flat fields)."""
    response = client.get("/api/span/span:009.001")
    assert response.status_code == 200
    body = response.json()
    # Section 8 envelope keys now present at the top level.
    assert body["non_legal_advice_notice"]
    assert body["status"] == "satisfied_with_evidence"
    assert body["graph_version"].startswith("build-")
    # The verified span bytes and checksum are still there for existing
    # consumers (data merged back at the top level, not removed).
    assert body["span_id"] == "span:009.001"
    assert "risk management system" in body["text"]
    assert len(body["sha256"]) == 64


def test_span_endpoint_refuses_hleg_spans_of_a_build_not_made_on_the_text(client):
    # D-G75 (8) and (9): the tracked build lists the v1 copy, not the derived text and its record.
    if hleg_pair_listed_as_on_disk(client.app.state.served.dump):
        pytest.skip("the served build already lists the derived text (after B74)")
    response = client.get("/api/span/span:hleg:req2")
    assert response.status_code == 503
    assert response.json()["error"].startswith(REFUSAL_PREFIX)


def test_span_endpoint_unknown_span_returns_clean_404(client):
    response = client.get("/api/span/span:no-such-span")
    assert response.status_code == 404
    body = response.json()
    assert body["span_id"] == "span:no-such-span"
    assert "does not match any node" in body["error"]
    assert "Traceback" not in response.text


# Demo session endpoints (read-only replay data, env-gated) ----------------------


def _sessions_env(monkeypatch, tmp_path):
    (tmp_path / "s1-spamguard.jsonl").write_text('{"seq": 1}\n')
    monkeypatch.setenv("TERE4AI_DEMO_SESSIONS_DIR", str(tmp_path))


def test_demo_sessions_disabled_without_env(client, monkeypatch):
    monkeypatch.delenv("TERE4AI_DEMO_SESSIONS_DIR", raising=False)
    assert client.get("/api/demo/sessions").status_code == 404


def test_demo_sessions_lists_jsonl_files(client, monkeypatch, tmp_path):
    _sessions_env(monkeypatch, tmp_path)
    resp = client.get("/api/demo/sessions")
    assert resp.status_code == 200
    assert resp.json() == {"sessions": ["s1-spamguard.jsonl"]}


def test_demo_session_serves_raw_jsonl(client, monkeypatch, tmp_path):
    _sessions_env(monkeypatch, tmp_path)
    resp = client.get("/api/demo/sessions/s1-spamguard.jsonl")
    assert resp.status_code == 200
    assert resp.text == '{"seq": 1}\n'


def test_demo_session_rejects_escape_and_unknown(client, monkeypatch, tmp_path):
    _sessions_env(monkeypatch, tmp_path)
    assert client.get(
        "/api/demo/sessions/..%2F..%2Fetc%2Fpasswd"
    ).status_code in (400, 404)
    assert client.get("/api/demo/sessions/nope.jsonl").status_code == 404
    assert client.get("/api/demo/sessions/evil.txt").status_code == 400


# Redteam fix: a JSON body carrying the non-standard literals NaN, Infinity,
# or -Infinity used to crash every free POST endpoint with an uncaught 500.
# Python's json module accepts those literals, Pydantic then rejects the
# value, and FastAPI's default RequestValidationError handler tried to echo
# the offending parsed float back inside its 422 body, where the strict
# response encoder (allow_nan=False) raised ValueError and escaped as a 500.
# Two shapes are covered per endpoint: the literal as the entire raw body
# (a "whole field value" from the parser's perspective, since the body model
# itself fails to bind) and the literal nested inside a JSON object as one
# field's value. Content is sent as raw bytes because httpx's own json=
# encoder rejects non-finite floats before the request ever reaches the app.
NON_FINITE_ATTACK_BODIES = [
    pytest.param("/api/classify", b"NaN", id="classify-whole-body-nan"),
    pytest.param("/api/classify", b"Infinity", id="classify-whole-body-infinity"),
    pytest.param("/api/classify", b"-Infinity", id="classify-whole-body-neg-infinity"),
    pytest.param(
        "/api/classify", b'{"features": NaN}', id="classify-nested-field-nan"
    ),
    pytest.param(
        "/api/classify",
        b'{"features": Infinity}',
        id="classify-nested-field-infinity",
    ),
    pytest.param(
        "/api/classify",
        b'{"features": -Infinity}',
        id="classify-nested-field-neg-infinity",
    ),
    pytest.param("/api/trace/batch", b"NaN", id="trace-batch-whole-body-nan"),
    pytest.param(
        "/api/trace/batch", b"Infinity", id="trace-batch-whole-body-infinity"
    ),
    pytest.param(
        "/api/trace/batch", b"-Infinity", id="trace-batch-whole-body-neg-infinity"
    ),
    pytest.param(
        "/api/trace/batch",
        b'{"ids": ["norm:eu-ai-act:article-9:paragraph-1:n1", NaN]}',
        id="trace-batch-nested-list-nan",
    ),
    pytest.param(
        "/api/trace/batch",
        b'{"ids": ["norm:eu-ai-act:article-9:paragraph-1:n1", Infinity]}',
        id="trace-batch-nested-list-infinity",
    ),
    pytest.param(
        "/api/trace/batch",
        b'{"ids": ["norm:eu-ai-act:article-9:paragraph-1:n1", -Infinity]}',
        id="trace-batch-nested-list-neg-infinity",
    ),
]


@pytest.mark.parametrize("path, body", NON_FINITE_ATTACK_BODIES)
def test_non_finite_json_literals_degrade_to_clean_422_never_500(client, path, body):
    response = client.post(
        path, content=body, headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 422

    # The body must be valid, parseable JSON: this is exactly what raised
    # ValueError and crashed the response encoder before the fix.
    parsed = response.json()
    assert "detail" in parsed

    text = response.text
    assert "Traceback" not in text
    # No absolute filesystem path (a repo path or a site-packages frame)
    # should ever leak into a client-facing error payload.
    assert str(facade._PROJECT_ROOT) not in text
    assert re.search(r"/[\w./-]+\.py", text) is None
    # The sanitizer's honest placeholder should be the only trace of the
    # rejected value, never the raw NaN/Infinity literal echoed back.
    assert "non-finite number rejected" in text

    # No poisoned app state: a normal, well-formed request on the same
    # client still succeeds right after the attack.
    follow_up = client.post("/api/classify", json={"features": TRIAGE_FEATURES})
    assert follow_up.status_code == 200


def test_schema_endpoint_serves_features_schema_with_version(client):
    response = client.get("/api/schema/system_features")
    assert response.status_code == 200
    body = response.json()
    assert body["schema"]["$schema"].startswith("http")
    assert "flags" in body["schema"]["properties"]
    assert len(body["schema_sha256"]) == 64
    assert body["graph_version"]


def test_coverage_endpoint_returns_structural_coverage(client):
    response = client.get("/api/coverage")
    assert response.status_code == 200
    body = response.json()
    assert body["graph_version"]
    assert "articles" in json.dumps(body)


def test_alignments_endpoint_lists_accepted_and_orphan_norms(client):
    response = client.get("/api/alignments")
    assert response.status_code == 200
    body = response.json()
    assert len(body["accepted"]) > 400
    assert all(a["judge_verdict"] == "accepted" for a in body["accepted"][:5])
    assert len(body["norms_without_alignment"]) > 0
    assert isinstance(body["norms_without_alignment"][0], str)


def test_report_endpoint_renders_html_from_session_jsonl(client):
    fixture = (
        Path(__file__).resolve().parents[1]
        / "fixtures" / "demo_sessions" / "spamguard-classify.jsonl"
    )
    response = client.post(
        "/api/report", json={"session_jsonl": fixture.read_text(encoding="utf-8")}
    )
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    # The actual honesty notice text (NON_LEGAL_ADVICE_NOTICE, mcp_server/tools.py)
    # reads "does not certify EU AI Act compliance and does not replace legal
    # review", never the literal phrase "legal advice": check for that instead.
    assert "does not certify eu ai act compliance" in response.text.lower()
    # Provenance must be a stable name, never a random temp filename leaked
    # into the report header or an untitled session's h1 fallback.
    assert "posted-session.jsonl" in response.text


def test_report_endpoint_rejects_empty_and_oversized(client):
    assert client.post("/api/report", json={"session_jsonl": ""}).status_code == 422
    big = "x" * (10 * 1024 * 1024 + 1)
    assert client.post("/api/report", json={"session_jsonl": big}).status_code == 422


def test_schema_endpoint_degrades_cleanly_on_malformed_schema_file(monkeypatch, tmp_path):
    # A corrupted checkout (bad JSON, not just a missing file) must degrade to
    # the same clean 503 the route already returns for a missing file, never
    # crash the whole facade at startup (json.loads raises JSONDecodeError,
    # a ValueError subclass, which the original except OSError did not catch).
    bad_schema = tmp_path / "system_features.schema.json"
    bad_schema.write_text("{not valid json", encoding="utf-8")
    monkeypatch.setattr(facade, "FEATURES_SCHEMA_PATH", bad_schema)
    with TestClient(facade.create_app()) as broken_client:
        response = broken_client.get("/api/schema/system_features")
    assert response.status_code == 503
    assert "features schema unavailable" in response.json()["error"]


# A lone UTF-16 surrogate is legal JSON (an escaped \ud800) and parses to a
# Python str, but that str cannot be encoded as UTF-8. Before the B63 guard
# it passed Pydantic and reached the response encoder, or the error-detail
# encoder, and surfaced as an uncaught UnicodeEncodeError, a raw 500. Same
# class as the NaN/Infinity hole above. One case per POST route, with the
# surrogate at a top-level string, inside a list, and inside a free dict.
LONE_SURROGATE = '"\\ud800"'
LONE_SURROGATE_ATTACK_BODIES = [
    pytest.param(
        "/api/classify",
        '{"features": {"purpose": ' + LONE_SURROGATE + "}}",
        id="classify-nested-dict",
    ),
    pytest.param(
        "/api/requirements",
        '{"classification": {}, "actor": ' + LONE_SURROGATE + "}",
        id="requirements-actor",
    ),
    pytest.param(
        "/api/requirements",
        '{"classification": {"answer": ' + LONE_SURROGATE + "}}",
        id="requirements-nested-dict",
    ),
    pytest.param("/api/explain", '{"norm_id": ' + LONE_SURROGATE + "}", id="explain"),
    pytest.param("/api/trace", '{"id": ' + LONE_SURROGATE + "}", id="trace"),
    pytest.param(
        "/api/trace/batch",
        '{"ids": ["norm:eu-ai-act:article-9:paragraph-1:n1", ' + LONE_SURROGATE + "]}",
        id="trace-batch-nested-list",
    ),
    pytest.param(
        "/api/report", '{"session_jsonl": ' + LONE_SURROGATE + "}", id="report"
    ),
    pytest.param(
        "/api/evidence",
        '{"norm_id": ' + LONE_SURROGATE + ', "artifact_type": "a", "content": "b"}',
        id="evidence-norm-id",
    ),
    pytest.param(
        "/api/evidence",
        '{"norm_id": "n", "artifact_type": "a", "content": ' + LONE_SURROGATE + "}",
        id="evidence-content",
    ),
    pytest.param(
        "/api/tailored-requirements",
        '{"norm_ids": [' + LONE_SURROGATE + '], "system_context": "c"}',
        id="backlog-nested-list",
    ),
    pytest.param(
        "/api/tailored-requirements",
        '{"norm_ids": ["n"], "system_context": ' + LONE_SURROGATE + "}",
        id="backlog-system-context",
    ),
    pytest.param(
        "/api/elicit", '{"description": ' + LONE_SURROGATE + "}", id="elicit"
    ),
]


@pytest.mark.parametrize("path, body", LONE_SURROGATE_ATTACK_BODIES)
def test_lone_surrogate_strings_degrade_to_clean_422_never_500(client, path, body):
    response = client.post(
        path, content=body, headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 422

    parsed = response.json()
    assert "detail" in parsed
    text = response.text
    assert "Traceback" not in text
    assert str(facade._PROJECT_ROOT) not in text
    assert re.search(r"/[\w./-]+\.py", text) is None
    # The guard's message is the only trace of the rejected value; the raw
    # surrogate is never echoed back (it could not be encoded anyway).
    assert facade.UNENCODABLE_STRING_MESSAGE in text
    assert "\ud800" not in text
    assert "\\ud800" not in text

    follow_up = client.post("/api/classify", json={"features": TRIAGE_FEATURES})
    assert follow_up.status_code == 200


def test_utf8_guard_accepts_legitimate_non_ascii_text(client):
    # Real non-ASCII (accents, an emoji, a paired surrogate that JSON
    # decodes to one astral code point) is valid UTF-8 and must pass the
    # guard untouched: an unknown id is a clean envelope, not a 422.
    response = client.post(
        "/api/explain",
        content='{"norm_id": "norm:\\u00e4\\u00f6:\\ud83d\\ude00"}',
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code == 200
    envelope = response.json()
    assert envelope["status"] == "not_applicable"
    assert envelope["answer"]["found"] is False


def test_health_build_ids_carry_the_publication_chain_of_the_served_dumps(client):
    """B74: the id the dashboard pins a campaign to must change when the
    norms are re-extracted, so it is the chained id publish_layer23 stamps,
    recomputed over the exact files this facade serves."""
    from tere4ai.graph_store.build_chain import build_chain, chained_build_id

    body = client.get("/api/health").json()
    chain = build_chain(
        _DUMP_DIR / "layer1.json",
        _DUMP_DIR / "norms_core.json",
        _DUMP_DIR / "alignments_core.json",
    )
    base = json.loads((_DUMP_DIR / "norms_core.json").read_text(encoding="utf-8"))["build"]["build_id"]
    # Each legacy file is stamped from its own build: since B132 the graph is
    # the Act as amended, while the dev norms were extracted on the 2024
    # build, until B74 extracts them again on this one.
    graph_base = json.loads((_DUMP_DIR / "layer1.json").read_text(encoding="utf-8"))["build"]["build_id"]
    assert body["norms_build"] == chained_build_id(base, chain)
    assert body["graph_version"] == chained_build_id(graph_base, chain)
    assert body["graph_version"].count("+chain-") == 1


def test_units_serves_every_core_unit_with_all_candidates(client):
    """B77 plan 1, Task 1: the Layer 2 annotation queue is every core source
    unit in the Act's order, each with every candidate norm and its judge
    run, rejected and pending ones included (spec G Section 5)."""
    response = client.get("/api/units")
    assert response.status_code == 200
    body = response.json()
    assert body["graph_version"].startswith("build-")
    assert isinstance(body["core_nodes"], list) and body["core_nodes"]
    units = body["units"]
    assert len(units) == 424  # the core source units of the Act as amended, Article 4a in scope (B132)
    first = units[0]
    for key in ("id", "type", "span_id", "article_id", "text", "candidates"):
        assert key in first
    assert first["type"] in ("Paragraph", "Point", "AnnexItem")
    verdicts = {c["judge_verdict"] for u in units for c in u["candidates"]}
    assert verdicts <= {"accepted", "rejected", "needs_human_review"}
    assert "rejected" in verdicts
    candidate = next(c for u in units for c in u["candidates"])
    for key in ("norm_id", "deontic_type", "modal", "action", "object", "conditions", "exceptions",
                "extractor_model", "judge_verdict", "judge"):
        assert key in candidate
    # B99 (spec F D-F29): the candidate's judge gains the additive key "temperature".
    # B81 item 41 (spec G D-G39): and "prompt_sha256_reason", null beside a recorded hash.
    assert set(candidate["judge"]) == {
        "run_id", "model", "prompt_version", "verdict", "scores", "rationale",
        "completed_at", "prompt_sha256", "prompt_sha256_reason", "effort", "temperature",
    }
    # B84: the fixture is a pre-B84 dump, so no run carries judge_effort;
    # None, never invented (spec F D-F22).
    assert candidate["judge"]["effort"] is None
    # B99 (spec F D-F29): nor judge_temperature; None, never invented.
    assert candidate["judge"]["temperature"] is None


def test_units_keeps_the_dump_order_and_groups_by_source_node(client):
    body = client.get("/api/units").json()
    ids = [u["id"] for u in body["units"]]
    assert len(ids) == len(set(ids))
    for unit in body["units"]:
        for candidate in unit["candidates"]:
            assert candidate["norm_id"].startswith(f"norm:{unit['id']}:")


def test_units_503_without_a_core_node_list(tmp_path):
    """A dump directory without core_nodes.txt cannot say which units are
    the core; the answer is a clean 503, never an empty queue."""
    import json as _json
    (tmp_path / "layer1.json").write_text(_json.dumps({"build": {"build_id": "build-x"}, "nodes": [], "edges": []}))
    (tmp_path / "norms_core.json").write_text(_json.dumps({"build": {"build_id": "build-x"}, "norms": [], "judge_runs": []}))
    with TestClient(facade.create_app(dump_dir=tmp_path)) as test_client:
        response = test_client.get("/api/units")
    assert response.status_code == 503
    assert response.json() == {"error": "core node list unavailable"}


def test_tailored_requirements_refuse_a_norm_on_a_deleted_unit_before_any_model_call(client, monkeypatch):
    """B132 (D-G68 (3)): never a backlog from wording the Omnibus deleted; the
    refusal comes before the paid clients are built."""
    def no_paid_clients():
        raise AssertionError("a paid client was built")

    monkeypatch.setattr(facade, "_build_paid_clients", no_paid_clients)
    norms = client.app.state.served.norms
    norm = next(n for n in norms["norms"] if n.get("judge_verdict") == "accepted")
    moved = {**norm, "norm_id": "norm:eu-ai-act:article-10:paragraph-5:n9",
             "source_node_id": "eu-ai-act:article-10:paragraph-5"}
    monkeypatch.setitem(norms, "norms", [*norms["norms"], moved])
    response = client.post("/api/tailored-requirements", json={"norm_ids": [moved["norm_id"]], "system_context": "ctx"})
    assert response.status_code == 422
    assert response.json()["refused_norm_ids"] == [moved["norm_id"]]
    assert "Deleted by Regulation (EU) 2026/1744" in response.json()["error"]


def test_the_old_routes_are_gone(client):
    assert client.post("/api/backlog", json={"norm_ids": ["x"], "system_context": "c"}).status_code == 404
    assert client.post("/api/backlog/judge", json={"norm_ids": ["x"], "system_context": "c"}).status_code == 404
    endpoints = client.get("/.well-known/tere4ai.json").json()["endpoints"]
    assert "tailored_requirements" in endpoints and "tailored_requirements_judge" in endpoints
    assert "backlog" not in endpoints and "backlog_judge" not in endpoints
