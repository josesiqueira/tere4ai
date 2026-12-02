"""scripts/elicit_benchmark_features.py is a terminal run (spec F D-F30, B101
ruling S4): it builds its generator with the terminal policy, and an inference
backend stop or refusal keeps the checkpoint and prints the command that resumes it.
Offline: the model config, the client and the elicitor are replaced.

B10: the run elicits with elicit() over the build load_active serves, and
every checkpoint entry and the output carry the quotes, the dropped facts and
the prompt record; a resume under another prompt is refused like one under
other models."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import shlex
from pathlib import Path

import pytest
from tests.fixtures.model_parameters import declared
from tests.unit.anthropic_mock_sdk import install
from tests.unit.anthropic_mock_sdk import message as mock_message

from tere4ai.elicit_features import Elicitation
from tere4ai.elicit_features.elicitor import DEFAULT_PROMPT_VERSION
from tere4ai.elicit_features.provisions import ProvisionUnresolved
from tere4ai.extract_norms.model_clients import (
    TERMINAL_POLICY,
    AnthropicGenerator,
    InferenceBackendRefused,
    InferenceBackendUnavailable,
    ReplyNotUsable,
)
from tere4ai.graph_store.publication import LoadedBuild
from tere4ai.graph_store.served_build import Resolution
from tere4ai.judge.config import (
    ConfigurationError,
    DeclaredParameterRefused,
    ModelConfig,
    elicitor_public_dict,
)

ROOT = Path(__file__).resolve().parents[2]
ITEMS = [{"id": "bench:1", "kind": "classification", "system_text": "a scoring system for loans"},
         {"id": "bench:2", "kind": "classification", "system_text": "a triage system for claims"}]


DUMP = {"build": {"build_id": "build-x"}, "nodes": []}
PROMPT = {"prompt": "elicit_features", "version": "v12", "template_sha256": "a" * 64,
          "rendered_sha256": "b" * 64, "provisions": ["eu-ai-act:definition:profiling"],
          "graph_version": "build-x"}
QUOTES = {"flags.flag": {"text": "a scoring system", "start": 0, "end": 16}}
DROPPED = [{"path": "domain", "reason": "no quote"}]


def _cfg(effort="xhigh"):
    return ModelConfig(generator_model="g", judge_model="claude-j", generator_api_key="k1", judge_api_key="k2",
                       generator_parameters=declared("g", "openai", effort=effort),
                       judge_parameters=declared("claude-j", "anthropic"))


def _script(monkeypatch, fail_on=None, failure=None, cfg=None, prompt=None, loaded=None, unresolved=None):
    spec = importlib.util.spec_from_file_location("elicit_benchmark_features",
                                                  ROOT / "scripts" / "elicit_benchmark_features.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    policies: list = []
    monkeypatch.setattr(mod.harness, "load_benchmark_items", lambda path: [dict(i) for i in ITEMS])
    # B99 (spec F D-F29) final review M1: a real configuration, whose declaration the script records
    loads = []
    monkeypatch.setattr(mod, "load_model_config", lambda: loads.append(1) or (cfg or _cfg()))
    mod._TEST_LOADS = loads
    monkeypatch.setattr(mod, "OpenAIGenerator", lambda cfg, **kw: policies.append(kw.get("retry_policy")) or object())
    # B10: the build and the rendered prompt are mock data unless a test asks for the repository's
    monkeypatch.setattr(mod, "load_model_prices", lambda: {"g": {"input": 10.0, "output": 50.0}})
    monkeypatch.setattr(mod, "resolve_served", lambda: Resolution(ROOT / "data" / "graph_dumps", "default", None, None))
    monkeypatch.setattr(mod, "load_active", lambda d: loaded or LoadedBuild(DUMP, None, None, "build-x", "legacy", None))
    run_prompt = dict(prompt or PROMPT)

    def render(dump, snapshots_dir, prompt_version):
        if unresolved is not None:
            raise unresolved
        return "system", dict(run_prompt, version=prompt_version)
    monkeypatch.setattr(mod, "render_prompt", render)

    def elicit(description, generator, *, dump, snapshots_dir, prompt_version):
        assert dump is (loaded.dump if loaded else DUMP)
        if fail_on is not None and description == fail_on:
            raise failure
        return Elicitation(features={"flag": True}, quotes=QUOTES, dropped=DROPPED,
                           notes=["elicited on attempt 1"], prompt=dict(run_prompt, version=prompt_version))
    monkeypatch.setattr(mod, "elicit", elicit)
    return mod, policies


def test_a_backend_stop_keeps_the_checkpoint_prints_the_resume_and_a_rerun_finishes(tmp_path, monkeypatch, capsys):
    out = tmp_path / "features.json"
    argv = ["--max-usd", "1", "--out", str(out)]
    mod, policies = _script(monkeypatch, fail_on=ITEMS[1]["system_text"],
                            failure=InferenceBackendUnavailable(6, "HTTP 529"))
    assert mod.main(argv) == 3
    assert policies == [TERMINAL_POLICY]
    ckpt = out.with_suffix(".checkpoint.jsonl")
    assert [json.loads(line)["item_id"] for line in ckpt.read_text().splitlines()] == ["bench:1"]
    assert not out.exists()
    err = capsys.readouterr().err
    assert "stopped: inference backend unavailable after 6 attempts: HTTP 529" in err
    assert re.search(rf"the checkpoint {re.escape(ckpt.name)} is kept \(1 of 2 items done\); "
                     r"this run spent \d+\.\d{4} USD at list price; continue with:", err)
    assert "  " + shlex.join([".venv/bin/python", "scripts/elicit_benchmark_features.py", *argv]) in err
    mod, _ = _script(monkeypatch)
    assert mod.main(argv) == 0
    assert set(json.loads(out.read_text())["features_by_item"]) == {"bench:1", "bench:2"}


def test_a_backend_refusal_names_the_item_and_exits_5(tmp_path, monkeypatch, capsys):
    """B101 ruling S5: the item refused is fixed before the rerun, never skipped."""
    mod, _ = _script(monkeypatch, fail_on=ITEMS[0]["system_text"], failure=InferenceBackendRefused("HTTP 413"))
    assert mod.main(["--max-usd", "1", "--out", str(tmp_path / "features.json")]) == 5
    assert "stopped: inference backend refused the request: HTTP 413 (item bench:1)" in capsys.readouterr().err


def test_the_entries_and_the_output_name_the_declaration_and_the_config_is_loaded_once(tmp_path, monkeypatch):
    """B99 (spec F D-F29) final review M1."""
    out = tmp_path / "features.json"
    mod, _ = _script(monkeypatch, fail_on=ITEMS[1]["system_text"], failure=InferenceBackendUnavailable(6, "HTTP 529"))
    assert mod.main(["--max-usd", "1", "--out", str(out)]) == 3
    (entry,) = [json.loads(line) for line in out.with_suffix(".checkpoint.jsonl").read_text().splitlines()]
    assert entry["models"] == _cfg().as_public_dict() and entry["elicitor_model"] == "g"
    mod, _ = _script(monkeypatch)
    assert mod.main(["--max-usd", "1", "--out", str(out)]) == 0
    assert mod._TEST_LOADS == [1]
    payload = json.loads(out.read_text())
    assert payload["models"] == _cfg().as_public_dict() and payload["elicitor_model"] == "g"


def test_a_rerun_under_another_declaration_is_refused_by_name(tmp_path, monkeypatch, capsys):
    """B99 (spec F D-F29) final review M1: the cache never mixes items
    elicited under two declarations."""
    out = tmp_path / "features.json"
    mod, _ = _script(monkeypatch, fail_on=ITEMS[1]["system_text"], failure=InferenceBackendUnavailable(6, "HTTP 529"))
    assert mod.main(["--max-usd", "1", "--out", str(out)]) == 3
    ckpt = out.with_suffix(".checkpoint.jsonl")
    before = ckpt.read_bytes()
    mod, _ = _script(monkeypatch, cfg=_cfg(effort="high"))
    assert mod.main(["--max-usd", "1", "--out", str(out)]) == 2
    assert (f"refusing to resume {ckpt.name}: an elicited item was run under different models: "
            "model_parameters_sha256; restore the row in config/model_parameters.json to resume it, or move "
            "the checkpoint away to start again") in capsys.readouterr().out
    assert ckpt.read_bytes() == before and not out.exists()


def test_a_refused_declared_parameter_exits_4_and_keeps_the_checkpoint(tmp_path, monkeypatch, capsys):
    out = tmp_path / "features.json"
    refused = DeclaredParameterRefused("openai", "g", "effort", "xhigh", "HTTP 400: effort unsupported")
    mod, _ = _script(monkeypatch, fail_on=ITEMS[1]["system_text"], failure=refused)
    assert mod.main(["--max-usd", "1", "--out", str(out)]) == 4
    assert ("stopped: configuration error: openai:g refused the declared effort xhigh (HTTP 400: effort "
            "unsupported); correct its row in config/model_parameters.json") in capsys.readouterr().err
    assert out.with_suffix(".checkpoint.jsonl").exists() and not out.exists()


def test_the_default_prompt_version_is_the_elicitors(tmp_path, monkeypatch):
    """Jose, 2026-10-01: "Re-extract at B74 with v5": without --prompt-version
    the run elicits with the elicitor's own default, one default, not two."""
    out = tmp_path / "features.json"
    mod, _ = _script(monkeypatch)
    seen: list[str] = []

    # B10: the run calls elicit(), keyword arguments over the served build
    def elicit(description, generator, *, dump, snapshots_dir, prompt_version):
        seen.append(prompt_version)
        return Elicitation(features={"flag": True}, notes=["elicited on attempt 1"],
                           prompt=dict(PROMPT, version=prompt_version))

    monkeypatch.setattr(mod, "elicit", elicit)
    assert mod.main(["--max-usd", "1", "--out", str(out)]) == 0
    assert seen == [DEFAULT_PROMPT_VERSION, DEFAULT_PROMPT_VERSION]
    # B10: the elicitor's default moved from v5 to v6 (quotes per fact);
    # B132: to v7 (the Act as amended).
    # B160: to v8 (deployer_kind).
    # B184: to v9 (DEC-32).
    # B185: to v10 (DEC-33).
    # B187: to v11 (DEC-34).
    # B191: to v12 (DEC-35).
    assert DEFAULT_PROMPT_VERSION == "v12"
    assert json.loads(out.read_text())["prompt_version"] == "v12"


def test_the_entries_and_the_output_carry_quotes_dropped_facts_and_the_prompt(tmp_path, monkeypatch):
    """B10: each entry carries the quotes, the dropped facts and the prompt
    record; the output names the prompt once (the run is on one build) beside
    quotes_by_item, dropped_by_item and the unchanged features_by_item."""
    out = tmp_path / "features.json"
    mod, _ = _script(monkeypatch, fail_on=ITEMS[1]["system_text"], failure=InferenceBackendUnavailable(6, "HTTP 529"))
    assert mod.main(["--max-usd", "1", "--out", str(out)]) == 3
    (entry,) = [json.loads(line) for line in out.with_suffix(".checkpoint.jsonl").read_text().splitlines()]
    assert entry["quotes"] == QUOTES and entry["dropped"] == DROPPED and entry["prompt"] == PROMPT
    mod, _ = _script(monkeypatch)
    assert mod.main(["--max-usd", "1", "--out", str(out)]) == 0
    payload = json.loads(out.read_text())
    assert payload["prompt"] == PROMPT
    assert payload["features_by_item"] == {"bench:1": {"flag": True}, "bench:2": {"flag": True}}
    assert payload["quotes_by_item"] == {"bench:1": QUOTES, "bench:2": QUOTES}
    assert payload["dropped_by_item"] == {"bench:1": DROPPED, "bench:2": DROPPED}


def test_an_item_without_text_carries_the_runs_prompt_and_no_quotes(tmp_path, monkeypatch):
    """B10: a skipped item makes no call, but its entry names the run's prompt
    so a resume over it is checked like any other."""
    out = tmp_path / "features.json"
    mod, _ = _script(monkeypatch)
    monkeypatch.setattr(mod.harness, "load_benchmark_items",
                        lambda path: [{"id": "bench:0", "kind": "classification", "system_text": "short"}])
    assert mod.main(["--max-usd", "1", "--out", str(out)]) == 0
    payload = json.loads(out.read_text())
    assert payload["features_by_item"] == {"bench:0": None}
    assert payload["quotes_by_item"] == {"bench:0": {}} and payload["dropped_by_item"] == {"bench:0": []}
    assert payload["prompt"] == PROMPT


@pytest.mark.parametrize("key", ["version", "template_sha256", "rendered_sha256", "graph_version"])
def test_a_rerun_under_another_prompt_is_refused_by_name(tmp_path, monkeypatch, capsys, key):
    """B10: the cache never mixes items elicited under two prompts (another
    version or template), nor over two builds, which would make the output's
    one prompt record untrue; mirrors the models check."""
    out = tmp_path / "features.json"
    mod, _ = _script(monkeypatch, fail_on=ITEMS[1]["system_text"], failure=InferenceBackendUnavailable(6, "HTTP 529"))
    assert mod.main(["--max-usd", "1", "--out", str(out)]) == 3
    ckpt = out.with_suffix(".checkpoint.jsonl")
    before = ckpt.read_bytes()
    other = dict(PROMPT, **{key: "v5" if key == "version" else "c" * 64})
    mod, policies = _script(monkeypatch, prompt=other)
    argv = ["--max-usd", "1", "--out", str(out)] + (["--prompt-version", "v5"] if key == "version" else [])
    assert mod.main(argv) == 2
    assert (f"refusing to resume {ckpt.name}: an elicited item was run under a different prompt: {key}; "
            "rerun with the prompt version and the build the checkpoint names to resume it, or move the "
            "checkpoint away to start again") in capsys.readouterr().out
    assert ckpt.read_bytes() == before and not out.exists() and policies == []


def test_a_checkpoint_entry_without_a_prompt_record_is_refused(tmp_path, monkeypatch, capsys):
    """B10: an entry written before the prompt record existed differs too."""
    out = tmp_path / "features.json"
    ckpt = out.with_suffix(".checkpoint.jsonl")
    ckpt.write_text(json.dumps({"item_id": "bench:1", "features": None, "notes": [],
                                "models": _cfg().as_public_dict()}) + "\n")
    mod, _ = _script(monkeypatch)
    assert mod.main(["--max-usd", "1", "--out", str(out)]) == 2
    assert "an elicited item was run under a different prompt: graph_version, rendered_sha256, " \
           "template_sha256, version;" in capsys.readouterr().out


def test_a_build_that_does_not_load_is_refused_before_any_client(tmp_path, monkeypatch, capsys):
    out = tmp_path / "features.json"
    failed = LoadedBuild(None, None, None, None, "manifest", "the activation pointer is unreadable")
    mod, policies = _script(monkeypatch, loaded=failed)
    assert mod.main(["--max-usd", "1", "--out", str(out)]) == 2
    assert "refusing to elicit: no build is served: the activation pointer is unreadable" in capsys.readouterr().out
    assert policies == [] and not out.exists()


def test_a_provision_that_does_not_resolve_is_refused_before_any_client(tmp_path, monkeypatch, capsys):
    out = tmp_path / "features.json"
    exc = ProvisionUnresolved("eu-ai-act:definition:nowhere", "build-x", "unknown node")
    mod, policies = _script(monkeypatch, unresolved=exc)
    assert mod.main(["--max-usd", "1", "--out", str(out)]) == 2
    assert ("refusing to elicit: definition eu-ai-act:definition:nowhere does not resolve in build-x: "
            "unknown node; no model call made") in capsys.readouterr().out
    assert policies == [] and not out.exists()


def test_the_prompt_record_is_the_rendered_v6_over_the_repositorys_build(tmp_path, monkeypatch):
    """B10: unpatched, the run renders v6 over the build load_active serves
    from data/graph_dumps (no model call: the elicitor is replaced)."""
    if not (ROOT / "data" / "graph_dumps" / "layer1.json").is_file():
        pytest.skip("layer1.json dump not built")
    spec = importlib.util.spec_from_file_location("elicit_benchmark_features",
                                                  ROOT / "scripts" / "elicit_benchmark_features.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    monkeypatch.setattr(mod.harness, "load_benchmark_items", lambda path: [dict(ITEMS[0])])
    monkeypatch.setattr(mod, "load_model_config", lambda: _cfg())
    monkeypatch.setattr(mod, "load_model_prices", lambda: {"g": {"input": 10.0, "output": 50.0}})
    monkeypatch.setattr(mod, "resolve_served", lambda: Resolution(ROOT / "data" / "graph_dumps", "default", None, None))
    monkeypatch.setattr(mod, "OpenAIGenerator", lambda cfg, **kw: object())
    monkeypatch.setattr(mod, "elicit", lambda description, generator, *, dump, snapshots_dir, prompt_version:
                        Elicitation(features=None, notes=["mock"], prompt=mod.render_prompt(
                            dump, snapshots_dir, prompt_version)[1]))
    out = tmp_path / "features.json"
    assert mod.main(["--max-usd", "1", "--out", str(out)]) == 0
    prompt = json.loads(out.read_text())["prompt"]
    # B160: to v8 (deployer_kind).
    # B184: to v9 (DEC-32).
    # B185: to v10 (DEC-33).
    # B187: to v11 (DEC-34).
    # B191: to v12 (DEC-35).
    v12 = (ROOT / "prompts" / "elicit_features" / "v12.md").read_bytes()
    assert prompt["version"] == "v12" and prompt["template_sha256"] == hashlib.sha256(v12).hexdigest()
    assert prompt["graph_version"] == mod.load_active(ROOT / "data" / "graph_dumps").build_id
    assert len(prompt["rendered_sha256"]) == 64 and prompt["provisions"]


class _Metered:
    """A client whose usage the replaced elicitor adds to, as the real client's
    usage record grows with each reply."""

    def __init__(self):
        self.usage = {"input_tokens": 0, "output_tokens": 0}


def _metered(monkeypatch, per_call):
    """The script with a metered client: each elicitation adds per_call tokens."""
    mod, _ = _script(monkeypatch)
    client = _Metered()
    built: list = []
    monkeypatch.setattr(mod, "OpenAIGenerator", lambda cfg, **kw: built.append(1) or client)
    calls: list = []

    def elicit(description, generator, *, dump, snapshots_dir, prompt_version):
        calls.append(description)
        generator.usage["input_tokens"] += per_call["input_tokens"]
        generator.usage["output_tokens"] += per_call["output_tokens"]
        return Elicitation(features={"flag": True}, quotes=QUOTES, dropped=DROPPED, notes=[],
                           prompt=dict(PROMPT, version=prompt_version))
    monkeypatch.setattr(mod, "elicit", elicit)
    return mod, calls, built


def test_max_usd_is_required_and_positive(tmp_path, monkeypatch):
    mod, _ = _script(monkeypatch)
    for argv in (["--out", str(tmp_path / "f.json")], ["--max-usd", "0", "--out", str(tmp_path / "f.json")],
                 ["--max-usd", "much", "--out", str(tmp_path / "f.json")]):
        with pytest.raises(SystemExit) as stop:
            mod.main(argv)
        assert stop.value.code == 2


def test_a_dry_run_prints_the_priced_plan_and_builds_no_client(tmp_path, monkeypatch, capsys):
    mod, calls, built = _metered(monkeypatch, {"input_tokens": 1, "output_tokens": 1})
    out = tmp_path / "features.json"
    assert mod.main(["--max-usd", "1", "--dry-run", "--out", str(out)]) == 0
    assert calls == [] and built == []
    assert not out.exists() and not out.with_suffix(".checkpoint.jsonl").exists()
    # two scenarios; input (len("system") + 26) * 2 / 4.0 = 16 tokens; output 2 * 1100 = 2200 tokens;
    # (16 * 10 + 2200 * 50) / 1,000,000 = 0.11016 USD
    printed = capsys.readouterr().out
    assert "dry run, no model call made: 2 calls to g (prompt v12, build build-x)" in printed
    assert "about 16 input tokens" in printed and "2200 output tokens" in printed
    assert "about 0.1102 USD; ceiling 1.0000 USD" in printed


def test_the_run_stops_before_the_ceiling_keeps_the_checkpoint_and_exits_6(tmp_path, monkeypatch, capsys):
    # each call costs (10,000 * 10 + 1,000 * 50) / 1,000,000 = 0.15 USD; at one call in flight the
    # second call would bring the spend to 0.30 USD, past a ceiling of 0.25 USD, so it never starts
    mod, calls, _ = _metered(monkeypatch, {"input_tokens": 10_000, "output_tokens": 1_000})
    out = tmp_path / "features.json"
    assert mod.main(["--max-usd", "0.25", "--max-in-flight", "1", "--out", str(out)]) == 6
    assert calls == [ITEMS[0]["system_text"]]
    ckpt = out.with_suffix(".checkpoint.jsonl")
    assert [json.loads(line)["item_id"] for line in ckpt.read_text().splitlines()] == ["bench:1"]
    assert not out.exists()
    err = capsys.readouterr().err
    assert "stopped: cost stop: spent 0.1500 USD of 0.2500 USD" in err
    assert f"the checkpoint {ckpt.name} is kept (1 of 2 items done); this run spent 0.1500 USD at list price" in err


def test_a_run_under_the_ceiling_finishes_and_prints_its_spend(tmp_path, monkeypatch, capsys):
    mod, calls, _ = _metered(monkeypatch, {"input_tokens": 10_000, "output_tokens": 1_000})
    out = tmp_path / "features.json"
    assert mod.main(["--max-usd", "1", "--max-in-flight", "1", "--out", str(out)]) == 0
    assert len(calls) == 2
    assert "spent 0.3000 USD at list price of 1.0000 USD" in capsys.readouterr().out


def test_a_generator_model_without_a_price_row_is_refused_before_any_call(tmp_path, monkeypatch, capsys):
    mod, calls, built = _metered(monkeypatch, {"input_tokens": 1, "output_tokens": 1})
    monkeypatch.setattr(mod, "load_model_prices", lambda: {})
    assert mod.main(["--max-usd", "1", "--out", str(tmp_path / "features.json")]) == 2
    assert calls == [] and built == []
    assert "has no price row for the generator model 'g'" in capsys.readouterr().out


def test_the_build_is_the_one_the_resolver_names_and_its_error_refuses_the_run(tmp_path, monkeypatch, capsys):
    """DEC-29: the run serves the directory resolve_served names, as the facade does."""
    mod, calls, built = _metered(monkeypatch, {"input_tokens": 1, "output_tokens": 1})
    served = tmp_path / "newest-build"
    monkeypatch.setattr(mod, "resolve_served", lambda: Resolution(served, "newest", None, None))
    asked: list = []
    monkeypatch.setattr(mod, "load_active",
                        lambda d: asked.append(d) or LoadedBuild(DUMP, None, None, "build-x", "legacy", None))
    assert mod.main(["--max-usd", "1", "--dry-run", "--out", str(tmp_path / "features.json")]) == 0
    assert asked == [served]
    monkeypatch.setattr(mod, "resolve_served",
                        lambda: Resolution(served, "newest", None, "no published build in the builds directory b"))
    assert mod.main(["--max-usd", "1", "--out", str(tmp_path / "features.json")]) == 2
    assert calls == [] and built == [] and asked == [served]
    assert "refusing to elicit: no build is served: no published build in the builds directory b" in capsys.readouterr().out


# B193 (thesis plan sdd/2026-12-02-B193-fable-elicitation, R3 to R8): --elicitor-model
# elicits with a Claude model through AnthropicGenerator; the SDK client is a mock.

FABLE = declared("claude-x", "anthropic", temperature="N/A", effort="high")
FABLE_PRICE = {"input": 8.0, "output": 40.0, "cache_write_5m": 10.0, "cache_read": 0.2}


def _fable_script(monkeypatch, replies, price=FABLE_PRICE):
    """The script with --elicitor-model claude-x: the real AnthropicGenerator over a
    mock SDK, and an elicitor that sends one request per scenario and parses it."""
    mod, policies = _script(monkeypatch)
    sdk = install(monkeypatch, replies)
    monkeypatch.setattr(mod, "load_elicitor_parameters", lambda model: FABLE if model == "claude-x" else (
        _ for _ in ()).throw(ConfigurationError(f"configuration error: no row for model {model!r}")))
    monkeypatch.setattr(mod, "load_model_prices", lambda: {"g": {"input": 10.0, "output": 50.0}, "claude-x": price})
    keys: list = []
    monkeypatch.setattr(mod, "anthropic_api_key", lambda: keys.append(1) or "test-key")
    built: list = []

    def build(parameters, api_key, row, **kw):
        client = AnthropicGenerator(parameters, api_key, row, **kw)
        built.append((client, kw.get("retry_policy")))
        return client
    monkeypatch.setattr(mod, "AnthropicGenerator", build)

    def elicit(description, generator, *, dump, snapshots_dir, prompt_version):
        raw = generator.complete("system", description)
        return Elicitation(features=json.loads(raw), notes=["elicited on attempt 1"],
                           prompt=dict(PROMPT, version=prompt_version))
    monkeypatch.setattr(mod, "elicit", elicit)
    return mod, sdk, built, keys


def test_the_option_names_the_output_after_the_model_and_records_its_declaration(tmp_path, monkeypatch, capsys):
    mod, sdk, built, keys = _fable_script(monkeypatch, [mock_message('{"flag": true}'), mock_message('{"flag": false}')])
    monkeypatch.setattr(mod, "DEFAULT_OUT", tmp_path / "benchmark_features.json")
    assert mod.main(["--max-usd", "5", "--elicitor-model", "claude-x"]) == 0
    # F5 of fix round 1: the middle of the name comes from --benchmark (the frozen sample here)
    out = tmp_path / "benchmark_features_benchmark_sample_v12_claude-x.json"
    assert out.is_file() and not (tmp_path / "benchmark_features.json").exists()
    full = Path("data/snapshots/benchmark/full_payload.json")
    assert mod._elicitor_out(full, "v12", "claude-fable-5-2").name == "benchmark_features_full_v12_claude-fable-5-2.json"
    development = Path("data/snapshots/benchmark/development_payload.json")
    assert mod._elicitor_out(development, "v12", "m").name == "benchmark_features_development_v12_m.json"
    payload = json.loads(out.read_text())
    assert payload["elicitor_model"] == "claude-x" and payload["models"] == elicitor_public_dict(FABLE)
    assert payload["features_by_item"] == {"bench:1": {"flag": True}, "bench:2": {"flag": False}}
    assert payload["stops_by_item"] == {} and "not the facts of record" in payload["comparison_set"]
    # the generator of record's configuration is not read, and the client is the terminal one
    assert mod._TEST_LOADS == [] and keys == [1] and [policy for _, policy in built] == [TERMINAL_POLICY]
    assert [r["system"][0]["cache_control"] for r in sdk.requests] == [{"type": "ephemeral"}] * 2


def test_a_refusal_is_recorded_on_its_item_and_the_run_goes_on(tmp_path, monkeypatch, capsys):
    out = tmp_path / "fable_claude-x.json"
    mod, sdk, _, _ = _fable_script(monkeypatch, [mock_message("", "refusal", category="cyber"),
                                                 mock_message('{"flag": true}')])
    assert mod.main(["--max-usd", "5", "--elicitor-model", "claude-x", "--out", str(out)]) == 0
    # one request per item: the refused item is never sent again, nor to another model
    assert len(sdk.requests) == 2 and all(r["model"] == "claude-x" for r in sdk.requests)
    payload = json.loads(out.read_text())
    assert payload["features_by_item"] == {"bench:1": None, "bench:2": {"flag": True}}
    assert payload["stops_by_item"] == {"bench:1": {"stop_reason": "refusal", "category": "cyber",
                                                    "explanation": "declined"}}
    printed = capsys.readouterr().out
    assert "bench:1: STOPPED (refusal)" in printed and "of them stopped by the model (a refusal or a cut reply): 1" in printed


def test_a_cut_reply_is_recorded_in_the_checkpoint_entry(tmp_path, monkeypatch):
    out = tmp_path / "fable_claude-x.json"
    class Overloaded(Exception):
        status_code = 529

    # the second item is overloaded on all six attempts of the terminal policy (its pauses not
    # waited), so the run stops and keeps the checkpoint, where the first item's entry is read
    mod, sdk, _, _ = _fable_script(monkeypatch, [mock_message('{"fl', "max_tokens")] + [Overloaded("busy")] * 6)
    monkeypatch.setattr(AnthropicGenerator, "_wait", staticmethod(lambda seconds: None))
    assert mod.main(["--max-usd", "5", "--max-in-flight", "1", "--elicitor-model", "claude-x",
                     "--out", str(out)]) == 3
    assert len(sdk.requests) == 7
    (entry,) = [json.loads(line) for line in out.with_suffix(".checkpoint.jsonl").read_text().splitlines()]
    assert entry["item_id"] == "bench:1" and entry["features"] is None
    assert entry["stop"] == {"stop_reason": "max_tokens", "category": None, "explanation": None}
    assert entry["notes"] == ["the reply of claude-x was cut at max_tokens 32000 (stop_reason max_tokens); not parsed"]
    assert entry["models"] == elicitor_public_dict(FABLE) and entry["elicitor_model"] == "claude-x"


def test_the_ceiling_stops_before_a_first_call_whose_worst_case_would_pass_it(tmp_path, monkeypatch, capsys):
    # fix round 1 (F1): the client's worst case of one request is about 1.28 USD (max_tokens
    # 32,000 at 40 USD per million), so with a ceiling of 1 USD no request is ever sent
    out = tmp_path / "fable_claude-x.json"
    mod, sdk, _, _ = _fable_script(monkeypatch, [mock_message('{"flag": true}')] * 2)
    assert mod.main(["--max-usd", "1", "--max-in-flight", "1", "--elicitor-model", "claude-x",
                     "--out", str(out)]) == 6
    assert sdk.requests == [] and not out.exists()
    assert "stopped: cost stop: spent 0.0000 USD of 1.0000 USD" in capsys.readouterr().err


def test_a_run_under_the_ceiling_prices_the_cache_read(tmp_path, monkeypatch, capsys):
    # call 2 reads the cache: 8,000 + 80,000 + 10,000 * 0.2 = 90,000 per million; 0.188 + 0.090 = 0.278 USD
    out = tmp_path / "fable_claude-x.json"
    reply = dict(input_tokens=1000, output_tokens=2000)
    mod, _, _, _ = _fable_script(monkeypatch, [mock_message('{"flag": true}', cache_write=10_000, **reply),
                                               mock_message('{"flag": true}', cache_read=10_000, **reply)])
    assert mod.main(["--max-usd", "5", "--max-in-flight", "1", "--elicitor-model", "claude-x", "--out", str(out)]) == 0
    assert "spent 0.2780 USD at list price of 5.0000 USD" in capsys.readouterr().out


def test_the_dry_run_for_the_anthropic_model_prints_the_plan_and_builds_no_client(tmp_path, monkeypatch, capsys):
    mod, sdk, built, keys = _fable_script(monkeypatch, [])
    out = tmp_path / "fable_claude-x.json"
    assert mod.main(["--max-usd", "1", "--dry-run", "--elicitor-model", "claude-x", "--out", str(out)]) == 0
    assert built == [] and keys == [] and sdk.requests == [] and sdk.built_with == {}
    assert not out.exists() and not out.with_suffix(".checkpoint.jsonl").exists()
    printed = capsys.readouterr().out
    # system "system": round(6 / 2.92) = 2 tokens; scenarios round(52 / 2.92) = 18 tokens
    assert "dry run, no model call made: 2 calls to claude-x (prompt v12, build build-x)" in printed
    assert "the system prompt about 2 tokens per call, the scenarios about 18 tokens in all" in printed
    assert "1 write of 2 tokens at 10.0 USD per million and 1 reads at 0.2 USD per million" in printed
    # low share: round(1100 / 0.554) = 1986 per call, 3972 in all; 18 * 8 + 2 * 10 + 2 * 0.2 + 3972 * 40 =
    # 159,044.4 per million with the cache read; 18 * 8 + 4 * 10 + 3972 * 40 = 159,064 with none
    assert ("reasoning share low 0.446 (not measured on claude-x): 3972 output tokens (1100 visible per call / "
            "(1 - 0.446)) at 40.0 USD per million: about 0.1590 USD with the cache read, 0.1591 USD with no call "
            "reading it") in printed
    assert "reasoning share central 0.82" in printed and "reasoning share high 0.9" in printed
    assert "ceiling 1.0000 USD" in printed
    # fix round 2 (G1): the reserve the ceiling holds per request, (32 + 2,000) * 10 + 32,000 * 40
    assert ("the ceiling holds per request at most 1.3003 USD before it is sent (its input as UTF-8 bytes "
            "plus 2000 tokens at 10.0 USD per million, 32000 output tokens at 40.0 USD per million)") in printed


def test_a_model_without_a_row_is_refused_before_any_client(tmp_path, monkeypatch, capsys):
    mod, sdk, built, keys = _fable_script(monkeypatch, [mock_message()])
    assert mod.main(["--max-usd", "5", "--elicitor-model", "claude-y", "--out", str(tmp_path / "f_claude-y.json")]) == 2
    assert built == [] and keys == [] and sdk.requests == []
    assert "refusing to elicit: configuration error: no row for model 'claude-y'; no model call made" in \
        capsys.readouterr().out


@pytest.mark.parametrize("price", [None, {"input": 8.0, "output": 40.0, "cache_write_5m": 10.0}])
def test_a_model_without_a_price_row_or_its_cache_prices_is_refused(tmp_path, monkeypatch, capsys, price):
    mod, sdk, built, keys = _fable_script(monkeypatch, [mock_message()])
    if price is None:
        monkeypatch.setattr(mod, "load_model_prices", lambda: {"g": {"input": 10.0, "output": 50.0}})
    else:
        monkeypatch.setattr(mod, "load_model_prices", lambda: {"claude-x": price})
    for argv in (["--dry-run"], []):
        assert mod.main(["--max-usd", "5", "--elicitor-model", "claude-x", "--out", str(tmp_path / "f_claude-x.json"),
                         *argv]) == 2
    assert built == [] and keys == [] and sdk.requests == []
    printed = capsys.readouterr().out
    if price is None:
        assert "has no price row for the elicitor model 'claude-x'" in printed
    else:
        assert "gives the elicitor model 'claude-x' no cache_read price" in printed


def test_a_checkpoint_of_the_generator_of_record_is_not_resumed_by_the_option(tmp_path, monkeypatch, capsys):
    out = tmp_path / "features_claude-x.json"
    mod, _ = _script(monkeypatch, fail_on=ITEMS[1]["system_text"], failure=InferenceBackendUnavailable(6, "HTTP 529"))
    assert mod.main(["--max-usd", "1", "--out", str(out)]) == 3
    mod, sdk, built, _ = _fable_script(monkeypatch, [mock_message()])
    assert mod.main(["--max-usd", "5", "--elicitor-model", "claude-x", "--out", str(out)]) == 2
    assert "an elicited item was run under different models: model_parameters_sha256" in capsys.readouterr().out
    assert built == [] and sdk.requests == []



# Fix round 1 of B193 task 1 (F1, F2, F4, F6)

def test_the_option_refuses_more_than_one_call_in_flight_before_any_call(tmp_path, monkeypatch, capsys):
    mod, sdk, built, keys = _fable_script(monkeypatch, [mock_message()])
    argv = ["--max-usd", "5", "--elicitor-model", "claude-x", "--out", str(tmp_path / "fable_claude-x.json")]
    assert mod.main([*argv, "--max-in-flight", "2"]) == 2
    assert built == [] and keys == [] and sdk.requests == []
    assert "refusing to elicit: --elicitor-model runs one call at a time; pass --max-in-flight 1" in \
        capsys.readouterr().out
    with pytest.raises(SystemExit):
        mod.main(["--help"])
    assert "--max-in-flight 1" in " ".join(capsys.readouterr().out.split())


def test_the_client_is_given_the_ceiling_and_its_stop_keeps_the_checkpoint(tmp_path, monkeypatch, capsys):
    # one request is "system" plus 26 characters, 32 UTF-8 bytes: worst case (32 + 2,000) * 10 +
    # 32,000 * 40 = 1,300,320 per million, 1.30032 USD (fix round 2, G1). Call 1 spends 0.188 USD;
    # before call 2 the script's own reserve gives 0.376 USD, under 1.4, but the client's check
    # gives 0.188 + 1.30032 = 1.48832 USD, past it, so the request is never sent
    out = tmp_path / "fable_claude-x.json"
    reply = dict(input_tokens=1000, output_tokens=2000)
    mod, sdk, built, _ = _fable_script(monkeypatch, [mock_message('{"flag": true}', cache_write=10_000, **reply),
                                                     mock_message('{"flag": true}', cache_read=10_000, **reply)])
    assert mod.main(["--max-usd", "1.4", "--max-in-flight", "1", "--elicitor-model", "claude-x",
                     "--out", str(out)]) == 6
    assert built[0][0]._max_usd == 1.4 and len(sdk.requests) == 1
    assert [json.loads(line)["item_id"] for line in out.with_suffix(".checkpoint.jsonl").read_text().splitlines()] \
        == ["bench:1"]
    assert "stopped: cost stop: spent 0.1880 USD of 1.4000 USD" in capsys.readouterr().err


def test_an_out_without_the_model_id_is_refused_before_any_call(tmp_path, monkeypatch, capsys):
    mod, sdk, built, keys = _fable_script(monkeypatch, [mock_message()])
    for argv in (["--dry-run"], []):
        assert mod.main(["--max-usd", "5", "--elicitor-model", "claude-x",
                         "--out", str(tmp_path / "benchmark_features_full_v10.json"), *argv]) == 2
    assert built == [] and keys == [] and sdk.requests == []
    assert ("refusing to elicit: the output benchmark_features_full_v10.json does not name the elicitor model "
            "'claude-x'; no model call made") in capsys.readouterr().out


def test_a_finished_output_is_never_written_over(tmp_path, monkeypatch, capsys):
    out = tmp_path / "fable_claude-x.json"
    out.write_text('{"features_by_item": {}}', encoding="utf-8")
    mod, sdk, built, _ = _fable_script(monkeypatch, [mock_message('{"flag": true}')] * 2)
    assert mod.main(["--max-usd", "5", "--elicitor-model", "claude-x", "--out", str(out)]) == 2
    assert built == [] and sdk.requests == [] and out.read_text() == '{"features_by_item": {}}'
    assert (f"refusing to elicit: {out.name} exists and has no checkpoint beside it (a finished run); move it "
            "away to elicit again; no model call made") in capsys.readouterr().out


def test_an_output_with_its_checkpoint_beside_it_is_resumed(tmp_path, monkeypatch):
    out = tmp_path / "fable_claude-x.json"
    out.write_text("{}", encoding="utf-8")
    out.with_suffix(".checkpoint.jsonl").write_text("", encoding="utf-8")
    mod, sdk, _, _ = _fable_script(monkeypatch, [mock_message('{"flag": true}')] * 2)
    assert mod.main(["--max-usd", "5", "--elicitor-model", "claude-x", "--out", str(out)]) == 0
    assert len(sdk.requests) == 2 and set(json.loads(out.read_text())["features_by_item"]) == {"bench:1", "bench:2"}


def test_a_fenced_reply_yields_facts(tmp_path, monkeypatch):
    out = tmp_path / "fable_claude-x.json"
    mod, _, _, _ = _fable_script(monkeypatch, [mock_message('```json\n{"flag": true}\n```')] * 2)
    assert mod.main(["--max-usd", "5", "--elicitor-model", "claude-x", "--out", str(out)]) == 0
    assert json.loads(out.read_text())["features_by_item"] == {"bench:1": {"flag": True}, "bench:2": {"flag": True}}


def test_attempt_1s_note_is_kept_beside_a_stop_on_attempt_2(tmp_path, monkeypatch):
    out = tmp_path / "fable_claude-x.json"
    mod, _, _, _ = _fable_script(monkeypatch, [])

    def elicit(description, generator, *, dump, snapshots_dir, prompt_version):
        exc = ReplyNotUsable("claude-x", "refusal", "cyber")
        exc.add_note("attempt 1: generator output was not valid JSON")
        raise exc
    monkeypatch.setattr(mod, "elicit", elicit)
    assert mod.main(["--max-usd", "5", "--elicitor-model", "claude-x", "--out", str(out),
                     "--max-in-flight", "1"]) == 0
    payload = json.loads(out.read_text())
    assert payload["stops_by_item"]["bench:1"]["category"] == "cyber"
    # the checkpoint is gone once the run finished, so the entry is read through the output's notes
    assert payload["notes_by_item"]["bench:1"] == ["attempt 1: generator output was not valid JSON",
                                                   "claude-x refused the request (stop_reason refusal, category cyber)"]
