"""Cost estimator tests (#73): counting client, benchmark integrity, report."""

from __future__ import annotations

import importlib.util
import json
import os
import re
from pathlib import Path

import pytest
from tests.fixtures.model_parameters import declared as declared_row

from tere4ai.elicit_features.elicitor import DEFAULT_PROMPT_VERSION
from tere4ai.eval.ablation_declaration import load_declaration

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location(
    "estimate_benchmark_cost", ROOT / "scripts" / "estimate_benchmark_cost.py"
)
est = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(est)

FULL_FILES_PRESENT = (est.BENCH_DIR / "scenarios.json").exists() and (
    est.BENCH_DIR / "qa_pairs.json"
).exists()


def test_elicitation_prompt_path_follows_the_default_prompt_version():
    assert est.ELICIT_PROMPT.name == f"{DEFAULT_PROMPT_VERSION}.md"
    assert est.ELICIT_PROMPT.exists()


@pytest.mark.skipif(not est.ELICIT_DUMP.is_file(), reason="layer1.json dump not built")
def test_the_elicitation_prompt_counted_is_the_rendered_one():
    """B10: v6 carries provision placeholders; the estimator counts the
    prompt rendered over the repository's dump (no model call), the size a
    live call sends, not the template's."""
    from tere4ai.elicit_features import render_prompt

    dump = json.loads(est.ELICIT_DUMP.read_text(encoding="utf-8"))
    system, _ = render_prompt(dump, ROOT / "data" / "snapshots")
    counted = est.elicit_system_prompt()
    assert counted == system
    assert "{{provision:" not in counted
    assert len(counted) > len(est.ELICIT_PROMPT.read_text(encoding="utf-8"))


def test_counting_client_records_and_replies():
    client = est.CountingClient("gpt-5.2", {"answer_text": "x", "citations": []})
    reply = client.complete("system prompt", "user text")
    assert json.loads(reply)["answer_text"] == "x"
    assert client.calls == 1
    assert client.prompt_chars == len("system prompt") + len("user text")


def test_tokens_use_the_tokenizers_own_ratio_not_four():
    assert est.tokens(412, "openai") == 100
    assert est.tokens(292, "anthropic") == 100
    assert est.tokens(400, "openai") != int(round(400 / 4.0))


@pytest.mark.skipif(not FULL_FILES_PRESENT, reason="full benchmark files not downloaded")
def test_full_benchmark_verifies_and_loads_all_items():
    from tere4ai.eval.harness import load_benchmark_items

    payload_path = est.verify_full_benchmark()
    try:
        items = load_benchmark_items(payload_path)
    finally:
        payload_path.unlink(missing_ok=True)
    kinds = [i["kind"] for i in items]
    assert kinds.count("classification") == 339
    assert kinds.count("qa") == 137


@pytest.mark.skipif(not FULL_FILES_PRESENT, reason="full benchmark files not downloaded")
def test_checksum_mismatch_is_fatal(tmp_path, monkeypatch):
    bad_dir = tmp_path / "benchmark"
    bad_dir.mkdir()
    for name in ("scenarios.json", "qa_pairs.json"):
        bad_dir.joinpath(name).write_text('{"data": []}', encoding="utf-8")
    monkeypatch.setattr(est, "BENCH_DIR", bad_dir)
    with pytest.raises(SystemExit, match="sha256"):
        est.verify_full_benchmark()


def test_observed_output_chars_reads_run2_checkpoint():
    out = est.observed_output_chars()
    assert "plain_llm" in out
    assert out["plain_llm"]["classification"] > 0


def test_elicitation_output_counts_features_and_quotes_when_the_file_has_quotes():
    """B10 final review: a v6 reply carries quotes beside the features, so
    the output size per item is the two together, each quote counted as the
    reply sends it (path to text; the offsets are added by the code)."""
    feats = {"a": {"flags": {"x": True}}, "b": {"domain": "banking"}}
    quotes = {"a": {"flags.x": {"text": "one two three", "start": 0, "end": 13}},
              "b": {"domain": {"text": "our bank site", "start": 4, "end": 17}}}
    mean, note = est.elicitation_output_chars({"features_by_item": feats, "quotes_by_item": quotes})
    sent = {"a": {"flags.x": "one two three"}, "b": {"domain": "our bank site"}}
    expected = [len(json.dumps(feats[k])) + len(json.dumps(sent[k])) for k in feats]
    assert mean == sum(expected) / 2
    assert note is None


def test_elicitation_output_counts_features_only_and_says_so_without_quotes():
    feats = {"a": {"flags": {"x": True}}, "b": {"domain": "banking"}}
    mean, note = est.elicitation_output_chars({"features_by_item": feats})
    assert mean == sum(len(json.dumps(v)) for v in feats.values()) / 2
    assert note is not None and "features only" in note and "no quotes" in note


def test_a_condition_the_july_checkpoint_lacks_takes_its_proxy_output_size():
    # B126: graph_runtime_judge was not run in July; its generator sees the
    # prompt of graph_no_judge, so it takes that condition's observed sizes
    # instead of a silent 0
    out = {"graph_no_judge": {"qa": 120.0, "classification": 80.0}}
    assert est.output_chars_for(out, "graph_runtime_judge") == (out["graph_no_judge"], "graph_no_judge")
    assert est.output_chars_for(out, "graph_no_judge") == (out["graph_no_judge"], None)
    assert est.output_chars_for(out, "plain_llm") == ({}, None)


# ---------------------------------------------------------------- B120 task 1
# the price table and the declared models (spec F D-F29 discipline)

PRICES_PATH = ROOT / "config" / "model_prices.json"


def _price_row(**over):
    row = {
        "inference_backend": "openai", "currency": "USD",
        "input": "1.00", "output": "2.00", "batch_input": "0.50", "batch_output": "1.00",
        "pricing": {"url": "https://example.com/pricing", "read_on": "2026-10-04"},
        "quote": "mock line",
    }
    row.update(over)
    return row


def _write_prices(tmp_path, models):
    path = tmp_path / "prices.json"
    path.write_text(json.dumps({"schema_version": 1, "models": models}), encoding="utf-8")
    return path


@pytest.mark.parametrize("pricing", [
    {"read_on": "2026-10-04"},
    {"url": "https://example.com/p"},
    {"url": "http://example.com/p", "read_on": "2026-10-04"},
    {"url": "https://example.com/p", "read_on": "2026-W40-1"},
    {"url": "https://example.com/p", "read_on": "2026-13-45"},
])
def test_a_price_row_without_a_page_or_a_day_is_refused_by_name(tmp_path, pricing):
    path = _write_prices(tmp_path, {"mock-model": _price_row(pricing=pricing)})
    with pytest.raises(est.ConfigurationError, match="mock-model"):
        est.load_model_prices(path)


def test_a_price_row_missing_a_price_is_refused_by_name(tmp_path):
    row = _price_row()
    del row["batch_output"]
    path = _write_prices(tmp_path, {"mock-model": row})
    with pytest.raises(est.ConfigurationError, match="mock-model"):
        est.load_model_prices(path)


def test_a_valid_price_row_loads_as_decimals(tmp_path):
    prices = est.load_model_prices(_write_prices(tmp_path, {"mock-model": _price_row()}))
    assert prices["mock-model"]["input"] == 1.0 and prices["mock-model"]["batch_output"] == 1.0
    assert prices["mock-model"]["pricing"]["read_on"] == "2026-10-04"


def test_a_model_the_environment_names_without_a_price_row_is_refused(tmp_path):
    prices = est.load_model_prices(_write_prices(tmp_path, {"mock-model": _price_row()}))
    env = {"TERE4AI_GENERATOR_MODEL": "gpt-6-astra", "TERE4AI_JUDGE_MODEL": "claude-opus-5-5"}
    declared = est.declared_models(env)
    with pytest.raises(est.ConfigurationError, match="gpt-6-astra"):
        est.price_rows(prices, declared)


def test_declared_models_reads_the_two_ids_with_their_declared_rows():
    declared = est.declared_models(
        {"TERE4AI_GENERATOR_MODEL": "gpt-6-astra", "TERE4AI_JUDGE_MODEL": "claude-opus-5-5"})
    assert declared["generator"].model_id == "gpt-6-astra"
    assert declared["generator"].inference_backend == "openai" and declared["generator"].effort == "high"
    assert declared["judge"].model_id == "claude-opus-5-5"
    assert declared["judge"].inference_backend == "anthropic" and declared["judge"].effort == "high"


@pytest.mark.parametrize("missing", ["TERE4AI_GENERATOR_MODEL", "TERE4AI_JUDGE_MODEL"])
def test_declared_models_refuses_an_unset_model(missing):
    env = {"TERE4AI_GENERATOR_MODEL": "gpt-6-astra", "TERE4AI_JUDGE_MODEL": "claude-opus-5-5"}
    del env[missing]
    with pytest.raises(est.ConfigurationError, match=missing):
        est.declared_models(env)


def test_declared_models_refuses_a_model_without_a_declaration_row():
    with pytest.raises(est.ConfigurationError, match="no-such-model"):
        est.declared_models({"TERE4AI_GENERATOR_MODEL": "no-such-model",
                             "TERE4AI_JUDGE_MODEL": "claude-opus-5-5"})


def test_the_script_names_no_model():
    source = (ROOT / "scripts" / "estimate_benchmark_cost.py").read_text(encoding="utf-8")
    assert "gpt-" not in source and "claude-" not in source


def test_the_repository_price_file_loads_and_each_row_reads_its_day():
    prices = est.load_model_prices(PRICES_PATH)
    assert set(prices) == {"claude-opus-5-5", "gpt-6-astra", "gpt-6-sol", "gpt-5.6-luna", "gpt-5.6-terra",
                           "gpt-6-luna", "claude-fable-5-2"}
    # DEC-24: gpt-6-sol, the demo judge, read on the day its row was written
    # (D-G74 was decided 2026-10-06, so not before); gpt-5.6-luna and
    # gpt-5.6-terra, the B88 rehearsal models, read 2026-10-12; gpt-6-luna, the
    # model of the build 2026-10-13-gpt-6-luna-1, read 2026-10-13; claude-fable-5-2,
    # the elicitor of B193's comparison set, read 2026-12-02; the others 2026-10-04
    for model, row in prices.items():
        if model == "claude-fable-5-2":
            assert row["pricing"]["read_on"] == "2026-12-02"
        elif model == "gpt-6-sol":
            assert row["pricing"]["read_on"] >= "2026-10-06"
        elif model in ("gpt-5.6-luna", "gpt-5.6-terra"):
            assert row["pricing"]["read_on"] == "2026-10-12"
        elif model == "gpt-6-luna":
            assert row["pricing"]["read_on"] == "2026-10-13"
        else:
            assert row["pricing"]["read_on"] == "2026-10-04"
        assert row["pricing"]["url"].startswith("https://")
    assert (prices["gpt-6-sol"]["input"], prices["gpt-6-sol"]["output"]) == (2.0, 10.0)
    assert (prices["gpt-6-sol"]["batch_input"], prices["gpt-6-sol"]["batch_output"]) == (1.0, 5.0)
    assert (prices["claude-opus-5-5"]["input"], prices["claude-opus-5-5"]["output"]) == (4.0, 20.0)
    assert (prices["gpt-6-astra"]["input"], prices["gpt-6-astra"]["output"]) == (10.0, 50.0)
    assert (prices["gpt-5.6-luna"]["input"], prices["gpt-5.6-luna"]["output"]) == (0.2, 1.2)
    assert (prices["gpt-5.6-terra"]["input"], prices["gpt-5.6-terra"]["output"]) == (2.0, 12.0)
    assert (prices["gpt-6-luna"]["input"], prices["gpt-6-luna"]["output"]) == (0.1, 0.5)


# ---------------------------------------------------------------- B120 task 2
# dry runs of the build steps: counting clients, the real pipelines, mock data

from tere4ai.extract_norms import pipeline as extract_pipeline  # noqa: E402

DUMPS = ROOT / "data" / "graph_dumps"
B74_NORMS = DUMPS / "norms_core.b74.json"


def _unit_node(node_id, text, span):
    return {"id": node_id, "layer": 1, "type": "Paragraph", "text": text, "amendment": "unchanged",
            "source_span": {"span_id": span}}


def _mock_dump():
    """Mock data: one Article holding two paragraphs."""
    return {
        "build": {"build_id": "build-mock"},
        "nodes": [
            {"id": "eu-ai-act:article-9", "layer": 1, "type": "Article", "number": "9",
             "title": "Mock article"},
            _unit_node("eu-ai-act:article-9:paragraph-1",
                       "1. A risk management system shall be established.", "span:009.001"),
            _unit_node("eu-ai-act:article-9:paragraph-2",
                       "2. The risk management system shall be documented.", "span:009.002"),
        ],
        "edges": [],
    }


def _mock_norm(node_id, n=1, verdict="accepted"):
    return {
        "norm_id": f"norm:{node_id}:n{n}", "layer": 2, "type": "NormativeStatement",
        "source_node_id": node_id, "source_span_id": "span:009.001",
        "deontic_type": "obligation", "modal": "shall", "actor_explicit": None,
        "actor_inferred": "provider", "actor_inference_source_node_id": node_id,
        "action": "establish", "object": "a risk management system",
        "target_system_category": None, "conditions": [], "exceptions": [],
        "lifecycle_phase_ids": [], "judge_verdict": verdict,
        "source_text": "1. A risk management system shall be established.",
    }


def _mock_judge_run(norm):
    return {"id": norm["judge_run_id"], "verdict": "accepted",
            "scores": {"semantic_similarity": 0.9}, "rationale": "mock rationale"}


def test_every_ratio_has_a_value_and_a_source():
    assert est.RATIOS
    for name, ratio in est.RATIOS.items():
        assert isinstance(ratio["value"], float) and ratio["value"] > 0, name
        assert isinstance(ratio["source"], str) and ratio["source"].strip(), name


def test_the_counting_client_scripts_a_reply_per_call_and_counts_its_characters():
    client = est.CountingClient("mock", lambda system, user: {"echo": user})
    client.complete("s", "abc")
    client.complete("s", "defg")
    assert client.calls == 2 and client.last_user == "defg"
    assert client.out_chars == len(json.dumps({"echo": "abc"})) + len(json.dumps({"echo": "defg"}))


def test_the_extraction_dry_run_calls_the_generator_once_per_unit_with_the_real_prompt(tmp_path):
    dump = _mock_dump()
    ids = ["eu-ai-act:article-9"]
    norm = _mock_norm("eu-ai-act:article-9:paragraph-1")
    lines, candidates = est.extraction_lines(dump, ids, [norm], [], tmp_path)
    units = extract_pipeline.expand_source_units(dump, ids)
    system = extract_pipeline.load_prompt("extract_norms", extract_pipeline.DEFAULT_PROMPT_VERSION)
    gen = lines["generator"]
    assert gen["calls"] == len(units) == 2
    assert gen["in_chars"] == sum(
        len(system) + len(extract_pipeline._generator_user_message(u)) for u in units)
    # the scripted July reply for the unit with a norm, an empty list for the other
    assert gen["out_chars"] > 2 * len('{"norms": []}')


def test_the_extraction_dry_run_counts_judge_input_from_the_pipelines_own_message(tmp_path):
    dump = _mock_dump()
    ids = ["eu-ai-act:article-9"]
    norm = _mock_norm("eu-ai-act:article-9:paragraph-1")
    lines, candidates = est.extraction_lines(dump, ids, [norm], [], tmp_path)
    judge_system = extract_pipeline.load_prompt("judge_norms", extract_pipeline.DEFAULT_PROMPT_VERSION)
    unit = extract_pipeline.expand_source_units(dump, ids)[0]
    nodes = extract_pipeline._index_nodes(dump)
    candidate = {k: norm[k] for k in ("deontic_type", "modal", "actor_explicit", "actor_inferred",
                                      "actor_inference_source_node_id", "action", "object",
                                      "conditions", "exceptions") if k in norm}
    candidate["requirement_type"] = None
    one = len(judge_system) + len(extract_pipeline._judge_user_message(
        unit, candidate, extract_pipeline._inference_source_block(dump, nodes, unit, candidate)))
    judge = lines["judge"]
    # one candidate in the mock: judge calls = units x candidates per unit, at the mean input
    assert candidates == pytest.approx(2 * est.RATIOS["candidates_per_unit"]["value"])
    assert judge["calls"] == round(candidates)
    assert judge["in_chars"] == pytest.approx(judge["calls"] * one, rel=0.02)


def test_the_alignment_dry_run_calls_the_generator_once_per_accepted_norm(tmp_path):
    accepted = [_mock_norm("eu-ai-act:article-9:paragraph-1"),
                _mock_norm("eu-ai-act:article-9:paragraph-2")]
    rejected = _mock_norm("eu-ai-act:article-9:paragraph-2", n=2, verdict="rejected")
    hleg = [{"id": "hleg:transparency", "name": "Transparency",
             "description": "Mock description of transparency.",
             "source_span": {"span_id": "span:hleg:req4"}}]
    assertions = [{"source_norm_id": accepted[0]["norm_id"], "target_id": "hleg:transparency",
                   "relation_type": "supports", "source_quote": "risk management system",
                   "target_quote": "transparency", "rationale": "mock", "judge_run_id": "j1"}]
    judge_runs = [{"id": "j1", "judge_kind": "mapping", "verdict": "accepted",
                   "scores": {"semantic_similarity": 0.9}, "rationale": "mock rationale",
                   "corrected_relation_type": None}]
    lines = est.alignment_lines(accepted + [rejected], hleg, assertions, judge_runs,
                                accepted_norms=10, tmp_dir=tmp_path)
    gen = lines["generator"]
    assert gen["calls"] == 10  # scaled from the dry run's 2 accepted norms
    assert lines["dry_generator_calls"] == 2
    assert gen["out_chars"] > 0
    assert lines["judge"]["calls"] == round(10 * est.RATIOS["align_judge_per_accepted"]["value"])
    assert lines["judge"]["in_chars"] > 0 and lines["judge"]["out_chars"] > 0


def test_the_tailored_requirements_dry_run_makes_one_call_per_component(tmp_path):
    norms = [_mock_norm("eu-ai-act:article-25:paragraph-1")]
    norms[0]["norm_id"] = "norm:eu-ai-act:article-25:paragraph-1:n1"
    lines = est.tailored_requirements_lines(norms, "Mock system description.", tmp_path)
    assert lines["generator"]["calls"] == 1 and lines["judge"]["calls"] == 1
    assert lines["generator"]["in_chars"] > 0 and lines["judge"]["in_chars"] > 0


# spec G D-G82 (12), rulings R8, R9, R21: the estimate regenerates from the
# tracked tree and prices the every-role click. DEC-24 (spec G D-G74 (9)): the
# frozen judge reply size counts DEC-07's judge only, the demo judge's lines left out.
def test_the_judge_reply_size_is_a_frozen_ratio_with_its_source():
    entry = est.RATIOS["runtime_judge_reply_chars"]
    assert entry["value"] == 636.6847826086956
    assert "non-demo" in entry["source"]
    assert "1,104" in entry["source"] and "2026-07-08" in entry["source"] and "2026-09-23" in entry["source"]
    assert not hasattr(est, "RUNTIME_LOG") and not hasattr(est, "observed_judge_reply_chars")


def test_the_tailored_requirements_generator_output_scales_with_the_norms_sent(tmp_path):
    base = _mock_norm("eu-ai-act:article-25:paragraph-1")
    norms = [dict(base, norm_id=f"norm:eu-ai-act:article-25:paragraph-1:n{i}") for i in range(1, 5)]
    two = est.tailored_requirements_lines(norms[:2], "Mock system description.", tmp_path, judge_reply_chars=600.0)
    four = est.tailored_requirements_lines(norms, "Mock system description.", tmp_path, judge_reply_chars=600.0)
    assert four["generator"]["out_chars"] == pytest.approx(2 * two["generator"]["out_chars"])
    assert est.RATIOS["tailored_requirements_generator_measured_norms"]["value"] == 2.0


def test_the_tailored_requirements_step_sends_every_ai_act_roles_norms_and_the_unsettled_ones():
    b74 = json.loads(B74_NORMS.read_text(encoding="utf-8"))
    dump = json.loads(est.ELICIT_DUMP.read_text(encoding="utf-8"))
    norms = est.every_role_tailored_requirements_norms(b74["norms"], dump)
    ids = {n["norm_id"].split("article-25:")[1] for n in norms}
    assert len(norms) == 18
    assert "paragraph-1:n7" in ids and "paragraph-4:n8" in ids          # addressee not settled
    assert "paragraph-4:n2" not in ids and "paragraph-4:n4" not in ids  # a third-party supplier, the AI Office
    assert all(n.get("source_text") for n in norms)


@pytest.mark.skipif(not est.ELICIT_DUMP.is_file(), reason="layer1.json dump not built")
def test_the_extraction_dry_run_expands_core_nodes_to_424_units():
    dump = json.loads(est.ELICIT_DUMP.read_text(encoding="utf-8"))
    ids = est.core_node_ids()
    assert len(ids) == 30
    assert len(extract_pipeline.expand_source_units(dump, ids)) == 424


@pytest.mark.skipif(not (B74_NORMS.is_file() and est.ELICIT_DUMP.is_file()),
                    reason="the aborted extraction's dump is not on disk")
def test_the_characters_per_token_ratios_recompute_from_the_aborted_run():
    measured = est.recompute_chars_per_token()
    for model_developer in ("openai", "anthropic"):
        assert measured[model_developer] == pytest.approx(est.RATIOS[f"chars_per_token_{model_developer}"]["value"],
                                                   rel=0.01)


def test_the_default_reasoning_share_is_billed_output_against_the_visible_reply():
    gen_norms = [{"source_node_id": f"u{i}", "deontic_type": "obligation"} for i in range(2)]
    payload = {
        "build": {"extraction_usage": {"generator": {"calls": 4, "output_tokens": 4 * 100},
                                       "judge": {"calls": 2, "output_tokens": 2 * 200}},
                  "prompt_version": "v1"},
        "stats": {"source_units": 4},
        "norms": gen_norms,
        "judge_runs": [{"verdict": "accepted", "scores": {}, "rationale": "r" * 100},
                       {"verdict": "accepted", "scores": {}, "rationale": "r" * 100}],
    }
    shares = est.default_reasoning_shares(payload)
    assert 0 < shares["generator"] < 1 and 0 < shares["judge"] < 1
    visible = sum(len(json.dumps({"norms": [{"deontic_type": "obligation"}]})) for _ in range(2))
    visible += 2 * len(json.dumps({"norms": []}))
    expected = 1 - (visible / 4 / est.RATIOS["chars_per_token_openai"]["value"]) / 100
    assert shares["generator"] == pytest.approx(expected)


# ---------------------------------------------------------------- B120 task 3
# the token model, the report, the regeneration (mock data throughout)

N_MOCK_ITEMS = [
    {"id": "bench:scenario:0", "kind": "classification", "system_text": "x" * 400,
     "system_features": None},
    {"id": "bench:qa:1", "kind": "qa", "question": "q"},
]


def _fake_run_eval(subset, names, generator_factory, judge_factory, **_kwargs):
    gen = generator_factory()
    for _item in subset:
        gen.complete("system", "user")
    judge = judge_factory()
    if "graph_runtime_judge" in names:
        for item in subset:
            if item["kind"] != "classification":  # spec G D-G84 (4)
                judge.complete("system", "user")


def _mock_inputs():
    norm = _mock_norm("eu-ai-act:article-9:paragraph-1")
    norm["judge_run_id"] = "judgerun:mock"
    return {
        "dump": _mock_dump(),
        "node_ids": ["eu-ai-act:article-9"],
        "july_norms": [norm],
        "july_judge_runs": [_mock_judge_run(norm)],
        "assertions": [{"source_norm_id": norm["norm_id"], "target_id": "hleg:transparency",
                        "relation_type": "supports", "source_quote": "risk management system",
                        "target_quote": "transparency", "rationale": "mock", "judge_run_id": "j1"}],
        "alignment_judge_runs": [{"id": "j1", "judge_kind": "mapping", "verdict": "accepted",
                                  "scores": {}, "rationale": "mock", "corrected_relation_type": None}],
        "hleg_nodes": [{"id": "hleg:transparency", "name": "Transparency",
                        "description": "Mock description of transparency.",
                        "source_span": {"span_id": "span:hleg:req4"}}],
        "reasoning_low": {"generator": 0.3, "judge": 0.4},
        "ablation_items": N_MOCK_ITEMS,
        "development_items": N_MOCK_ITEMS * 2,
        "repetitions": load_declaration()["repetitions"],
        "full_items": N_MOCK_ITEMS * 3,
        "full_note": None,
        "out_chars": {"graph_no_judge": {"qa": 4000.0, "classification": 800.0},
                      "plain_llm": {"qa": 900.0, "classification": 300.0}},
        "judge_reply_chars": 700.0,
        "elicit_system_chars": 20000,
        "elicit_out_chars": 300.0,
        "elicit_note": None,
        "tailored_requirements_norms": [dict(_mock_norm("eu-ai-act:article-25:paragraph-1"),
                                             norm_id="norm:eu-ai-act:article-25:paragraph-1:n1")],
    }


@pytest.fixture
def mock_report(tmp_path, monkeypatch):
    monkeypatch.setenv("TERE4AI_GENERATOR_MODEL", "gpt-6-astra")
    monkeypatch.setenv("TERE4AI_JUDGE_MODEL", "claude-opus-5-5")
    monkeypatch.setattr(est, "load_dotenv_once", lambda: None)
    monkeypatch.setattr(est, "OUT_PATH", tmp_path / "estimate.md")
    monkeypatch.setattr(est, "load_inputs", _mock_inputs)
    monkeypatch.setattr(est, "STRATEGY_NAMES", ("plain_llm", "graph_no_judge", "graph_runtime_judge"))
    monkeypatch.setattr(est, "run_eval", _fake_run_eval)
    assert est.main() == 0
    return (tmp_path / "estimate.md").read_text(encoding="utf-8")


def test_the_report_names_both_models_with_effort_and_each_price_with_its_page_and_day(mock_report):
    for text in ("gpt-6-astra", "claude-opus-5-5", "effort high",
                 "https://developers.openai.com/api/docs/pricing",
                 "https://platform.claude.com/docs/en/about-claude/pricing",
                 "read 2026-10-04"):
        assert text in mock_report
    assert "10.00 USD in" in mock_report and "20.00 USD out" in mock_report


def test_the_report_says_the_xhigh_shares_are_an_upper_reading_at_the_declared_high(mock_report):
    # B167: both models declare high since 2026-10-12; the central share and the
    # tailored requirements call were measured at xhigh, and nothing at high
    for component in ("generator", "judge"):
        line = next(x for x in mock_report.splitlines()
                    if x.startswith(f"- {component}: the central share") and "upper reading" in x)
        assert "measured at effort xhigh; nothing is measured at effort high" in line
        assert "an upper reading at high, stated, not measured" in line
    assert ("- generator: the central share and the tailored requirements generator's one measured call "
            "(tailored_requirements_generator_billed_tokens) were measured at effort xhigh") in mock_report


def test_no_upper_reading_line_at_xhigh_or_for_a_measured_component():
    pair = {"generator": declared_row("gen-x", "openai", effort="xhigh"),
            "judge": declared_row("judge-y", "anthropic", effort="high")}
    lines = est._effort_reading_lines({"declared": pair})
    assert len(lines) == 1 and lines[0].startswith("- judge:") and "tailored requirements" not in lines[0]
    assert est._effort_reading_lines({"declared": pair, "measured": {"judge": {"share": 0.5}}}) == []


def test_the_report_has_one_row_per_step_and_component(mock_report):
    for step in ("Layer 2 extraction", "Layer 3 alignment", "Tailored requirements",
                 "E6 elicitation", "E6 ablation, first run",
                 "E6 ablation, each repetition after the first", "E6 main run, N = 11",
                 "E6 pilot run, 5 repetitions", "E6 development set elicitation"):
        assert step in mock_report
    row = next(line for line in mock_report.splitlines() if line.startswith("| Layer 2 extraction | generator"))
    assert len(row.split("|")) == 11  # step, model component, calls, in, visible, billed, low, central, high


def test_the_report_prices_the_first_run_the_later_repetitions_the_main_run_and_the_pilot(mock_report):
    for words in ("E6 ablation, first run", "E6 ablation, each repetition after the first",
                  "E6 main run, N = 11", "E6 pilot run, 5 repetitions", "E6 development set elicitation",
                  "the most the pilot run's rule allows", "spec G D-G84 (5)",
                  "a random sample of the development set (the REF-15 items outside the frozen sample) "
                  "with the frozen sample's composition", "B150 Q10"):
        assert words in " ".join(mock_report.split())
    assert "provisional ten" not in mock_report
    assert "every item outside the frozen sample" not in " ".join(mock_report.split())
    assert re.search(r"\"E6 development set elicitation\" prices the pilot run's sample, \d+ scenarios drawn from "
                     r"outside the frozen sample, a different set from the \d+ scenarios \"E6 elicitation\" prices",
                     " ".join(mock_report.split()))


def _per_kind(gen, judge):
    zero = {"gen_calls": 0, "gen_in": 0, "gen_out": 0.0, "judge_calls": 0, "judge_in": 0, "judge_out": 0.0,
            "max_chars": 0}
    return {"classification": dict(zero, gen_calls=gen[0], judge_calls=judge[0]),
            "qa": dict(zero, gen_calls=gen[1], judge_calls=judge[1])}


def test_a_later_repetition_leaves_out_the_run_once_conditions_classification_cases():
    per = {"plain_llm": _per_kind((4, 2), (0, 0)), "graph_full": _per_kind((4, 2), (0, 2))}
    first = est.ablation_lines(per)
    later = est.ablation_lines(per, frozenset({"graph_full"}))
    assert (first["generator"]["calls"], first["judge"]["calls"]) == (12, 2)
    assert (later["generator"]["calls"], later["judge"]["calls"]) == (8, 2)


def test_the_main_run_is_the_first_run_plus_n_minus_one_later_repetitions(tmp_path, monkeypatch):
    monkeypatch.setenv("TERE4AI_GENERATOR_MODEL", "gpt-6-astra")
    monkeypatch.setenv("TERE4AI_JUDGE_MODEL", "claude-opus-5-5")
    monkeypatch.setattr(est, "STRATEGY_NAMES", ("plain_llm", "graph_no_judge", "graph_runtime_judge"))
    monkeypatch.setattr(est, "run_eval", _fake_run_eval)
    declared = est.declared_models(os.environ)
    res = est.compute(_mock_inputs(), declared, est.price_rows(est.load_model_prices(), declared), tmp_path)
    for f, later, main in zip(res["first_rep"], res["later_rep"], res["main_rows"]):
        assert main["calls"] == f["calls"] + 10 * later["calls"]
        assert main["cost"]["central"] == pytest.approx(f["cost"]["central"] + 10 * later["cost"]["central"])
    for row in res["pilot_rows"] + res["dev_elicit_rows"]:
        assert row["cost"]["central"] > 0
    assert res["development"]["per_risk_level"] == 8 and res["development"]["seed"] == 20261011  # B150 Q10
    expected = sum(r["cost"]["central"] for r in res["build_rows"] + res["main_rows"] + res["pilot_rows"]
                   + res["dev_elicit_rows"])
    assert res["total"]["central"] == pytest.approx(expected)


def test_a_scenario_without_facts_is_given_a_stand_in_so_its_explanation_call_is_counted(tmp_path, monkeypatch):
    seen = []
    monkeypatch.setattr(est, "run_eval", lambda subset, names, **kw: seen.extend(subset))
    monkeypatch.setattr(est, "STRATEGY_NAMES", ("graph_no_judge",))
    items = [dict(N_MOCK_ITEMS[0]), dict(N_MOCK_ITEMS[1])]
    est.ablation_dry_run(items, {}, 700.0, tmp_path)
    scenario = next(i for i in seen if i["kind"] == "classification")
    assert scenario["system_features"] == {"description": "x" * 400, "flags": {}}
    assert items[0]["system_features"] is None  # the caller's items are not changed


def test_the_report_states_the_campaigns_cost_nothing_and_excludes_the_calibration_runs(mock_report):
    assert "Campaigns: 0 USD" in mock_report
    assert "calibration judge runs" in mock_report and "excluded" in mock_report
    assert "D-F17" in mock_report and "B68" in mock_report


def test_the_report_says_how_it_regenerates_and_what_one_tailored_requirements_click_sends(mock_report):
    # B147 final fix wave (task 2 review, Minor 1; final review seat two, P3 1 and 7)
    flat = " ".join(mock_report.split())
    assert ("Regenerate with TERE4AI_GENERATOR_MODEL=gpt-6-astra and TERE4AI_JUDGE_MODEL=claude-opus-5-5 "
            "exported") in flat
    assert "the repository's .env, when present, is loaded" in flat
    assert "an exported variable wins over the file, and no other variable it may set reaches a figure" in flat
    assert "1 of the article's accepted norms in the aborted B74 extraction" in flat
    assert "The tailored requirements step prices one click on CredScore Article 25" in flat
    assert "The tailored requirements judge's input is counted over the dry run's one-entry reply" in flat
    assert ("- The tailored requirements generator's central output is the one measured call scaled by the norms "
            "sent over the norms that call sent, see tailored_requirements_generator_billed_tokens and "
            "tailored_requirements_generator_measured_norms (a planning assumption, no source).") in flat
    assert re.search(r"leaves out about [\d,]+ input tokens \(the generator's visible output\), "
                     r"about [\d.]+ USD at the judge's input price", flat)


def test_the_report_has_a_batch_line_and_names_each_ratio_with_its_source(mock_report):
    assert "Batch" in mock_report and "not in the total" in mock_report
    for name, ratio in est.RATIOS.items():
        assert ratio["source"] in mock_report, name
    assert "reasoning share" in mock_report


def test_the_report_ends_with_the_total_and_its_band(mock_report):

    match = re.search(r"Total for the B74 sequence: ([\d.,]+) USD \(band ([\d.,]+) to ([\d.,]+)\)", mock_report)
    assert match
    total, low, high = (float(g.replace(",", "")) for g in match.groups())
    assert low < total < high


def test_the_report_counts_tokens_with_the_model_developer_ratio(mock_report):
    # the elicitation row: 1 call, 20000 + 400 characters in, at the generator's ratio
    row = next(line for line in mock_report.splitlines() if line.startswith("| E6 elicitation"))
    in_tokens = int(row.split("|")[4].strip().replace(",", ""))
    assert in_tokens == round(20400 / est.RATIOS["chars_per_token_openai"]["value"])


def test_the_report_has_no_dash_sentence_breaks(mock_report):
    assert "\u2014" not in mock_report and "\u2013" not in mock_report


# ---------------------------------------------------------------- B120 final review fixes

def test_the_extraction_output_scales_the_candidate_payload_to_the_projected_count(tmp_path):
    """The mock has 2 units and 1 historical candidate; the projection is 2 x 1.247
    candidates. The per-call JSON overhead stays one per unit."""
    dump = _mock_dump()
    norm = _mock_norm("eu-ai-act:article-9:paragraph-1")
    lines, candidates = est.extraction_lines(dump, ["eu-ai-act:article-9"], [norm], [], tmp_path)
    overhead = len(json.dumps({"norms": []}))
    one = len(json.dumps(est._norm_reply([norm]))) - overhead
    assert candidates != 1
    assert lines["generator"]["out_chars"] == pytest.approx(2 * overhead + candidates * one)


def test_the_alignment_rationale_is_a_labelled_proxy_with_its_bound(tmp_path):
    accepted = [_mock_norm("eu-ai-act:article-9:paragraph-1")]
    hleg = [{"id": "hleg:transparency", "name": "Transparency", "description": "Mock transparency.",
             "source_span": {"span_id": "span:hleg:req4"}}]
    assertions = [{"source_norm_id": accepted[0]["norm_id"], "target_id": "hleg:transparency",
                   "relation_type": "supports", "source_quote": "risk management system",
                   "target_quote": "transparency", "rationale": "r" * 500}]
    lines = est.alignment_lines(accepted, hleg, assertions, [], accepted_norms=1, tmp_dir=tmp_path)
    proxy = lines["rationale_proxy"]
    assert proxy["gen_out_chars"] == pytest.approx(500 * lines["generator"]["calls"] / 1)
    assert proxy["judge_in_chars"] == pytest.approx(500 * lines["judge"]["calls"])


def test_the_report_labels_the_rationale_substitution_as_a_proxy(mock_report):
    assert "a proxy, and the cost without it" in mock_report and "judge's rationale" in mock_report
    assert "direction of the proxy's error is unknown" in mock_report
    assert "Sensitivity calculation" in mock_report
    section = mock_report.split("## Alignment rationale")[1].split("## Reference")[0]
    assert "errs high" not in section and "inside the stated band" not in section


# B133: a measured reasoning share replaces the declared band for its model component.


def _declared_pair():
    class _M:
        def __init__(self, model_id):
            self.model_id = model_id
    return {"generator": _M("gen-x"), "judge": _M("judge-y")}


def _usage(reasoning, output, replies=2, with_usage=2):
    return {"calls": replies, "input_tokens": 10, "output_tokens": output, "replies_with_usage": with_usage,
            "reasoning_tokens": reasoning, "replies_with_reasoning": replies}


def _record(tmp_path, executions, name="rec.json"):
    path = tmp_path / name
    path.write_text(json.dumps({"executions": executions}), encoding="utf-8")
    return path


def test_a_measured_share_replaces_the_declared_band_for_its_component_only(tmp_path):
    path = _record(tmp_path, [
        {"models": {"generator_model": "gen-x", "judge_model": "judge-y"},
         "usage": {"generator": _usage(30, 100), "judge": None}},
        {"models": {"generator_model": "other", "judge_model": "judge-y"},
         "usage": {"generator": _usage(90, 100)}},
    ])
    measured = est.measured_reasoning([path], _declared_pair())
    assert set(measured) == {"generator"}
    assert measured["generator"]["share"] == 0.3 and measured["generator"]["replies"] == 2
    bands = est.reasoning_bands({"generator": 0.1, "judge": 0.2}, measured)
    assert bands["generator"] == {"low": 0.3, "central": 0.3, "high": 0.3}
    assert bands["judge"]["low"] == 0.2 and bands["judge"]["high"] == est.ratio("reasoning_share_high")
    lines = est._reasoning_share_lines({"bands": bands, "measured": measured}, {"generator": "g", "judge": "j"})
    assert "measured 0.300" in lines[0] and "2 replies" in lines[0] and "30 reasoning tokens of 100" in lines[0]
    assert lines[1].startswith("- judge: low 0.200 (j)")


def test_an_incomplete_execution_is_ignored(tmp_path):
    models = {"generator_model": "gen-x", "judge_model": "judge-y"}
    no_keys = {"calls": 2, "input_tokens": 1, "output_tokens": 50, "replies_with_usage": 2}
    partial = _usage(5, 50, replies=1, with_usage=2)
    path = _record(tmp_path, [{"models": models, "usage": {"generator": no_keys, "judge": partial}}])
    assert est.measured_reasoning([path], _declared_pair()) == {}


def test_a_measured_path_that_is_missing_or_not_a_record_is_refused_by_name(tmp_path):
    with pytest.raises(SystemExit, match="nope.json"):
        est.measured_reasoning([tmp_path / "nope.json"], _declared_pair())
    bad = tmp_path / "bad.json"
    bad.write_text("not json", encoding="utf-8")
    with pytest.raises(SystemExit, match="bad.json"):
        est.measured_reasoning([bad], _declared_pair())
    empty = _record(tmp_path, "x", name="noexec.json")
    with pytest.raises(SystemExit, match="noexec.json"):
        est.measured_reasoning([empty], _declared_pair())


def test_without_measured_usage_the_bands_are_the_declared_ones():
    assert est.reasoning_bands({"generator": 0.1}) == est.reasoning_bands({"generator": 0.1}, {})
    assert est.reasoning_bands({"generator": 0.1})["generator"]["low"] == 0.1


def test_the_alignment_estimate_reads_the_default_judge_prompt(tmp_path):
    """B163 (DEC-28, R14): the judge's input is the default judge_alignment
    file (v2 until B174, v3 since 2026-10-15), plus the pipeline's own
    message; the file is read from disk."""
    accepted = [_mock_norm("eu-ai-act:article-9:paragraph-1")]
    hleg = [{"id": "hleg:transparency", "name": "Transparency", "description": "Mock transparency.",
             "source_span": {"span_id": "span:hleg:req4"}}]
    assertions = [{"source_norm_id": accepted[0]["norm_id"], "target_id": "hleg:transparency",
                   "relation_type": "supports", "source_quote": "risk management system",
                   "target_quote": "transparency", "rationale": "mock"}]
    lines = est.alignment_lines(accepted, hleg, assertions, [], accepted_norms=1, tmp_dir=tmp_path)
    v2 = (ROOT / "prompts" / "judge_alignment" / "v3.md").read_text(encoding="utf-8")  # the default (B174)
    candidate = {k: assertions[0][k] for k in ("target_id", "relation_type", "source_quote", "target_quote", "rationale")}
    message = len(est.align_pipeline._judge_user_message(accepted[0], hleg[0], candidate))
    # B163 final review F10: the estimate carries the default file read from disk, and not v1's text
    v1 = (ROOT / "prompts" / "judge_alignment" / "v1.md").read_text(encoding="utf-8")
    assert len(v1) != len(v2)
    assert lines["judge"]["in_chars"] == pytest.approx(lines["judge"]["calls"] * (len(v2) + message))
    assert lines["judge"]["in_chars"] != pytest.approx(lines["judge"]["calls"] * (len(v1) + message))
