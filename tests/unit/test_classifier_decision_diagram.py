"""The decision diagram of classify_ai_system agrees with the code (B195 task 1).

docs/diagrams/classifier_decision.json is the diagram's source and
scripts/make_classifier_decision_diagram.py its loader and walker. These
tests hold the source to the code: its tables equal the code's tables row for
row, every fact the classifier reads has a diamond, every rule name of the
rationale is drawn, every provision is a node of the Layer 1 dump, and on a
fixed agreement set the walk gives the level, the review, unacceptable_risk
and article_6_3_exception_candidate that classify_ai_system gives, and
reaches every node. Offline: the real Layer 1 dump on disk, mock data
inputs, no model, no network.
"""

from __future__ import annotations

import copy
import importlib.util
import json
import random
import re
from pathlib import Path
from typing import Any

import pytest

from tere4ai.mcp_server import classify as code
from tere4ai.mcp_server.classify import classify_ai_system
from tere4ai.mcp_server.removed_facts import REMOVED_FACT_REPLACEMENTS
from tere4ai.mcp_server.review_causes import ARTICLE_6_1_FACTS, REVIEW_CAUSES

ROOT = Path(__file__).resolve().parents[2]
DUMP_PATH = ROOT / "data" / "graph_dumps" / "layer1.json"
SCRIPT_PATH = ROOT / "scripts" / "make_classifier_decision_diagram.py"
SCHEMA = json.loads((ROOT / "schema" / "json_schemas" / "system_features.schema.json").read_text(encoding="utf-8"))
FACTS = list(SCHEMA["properties"]["flags"]["properties"])
DOMAINS = list(SCHEMA["properties"]["domain"]["enum"])
DESCRIPTION = "mock data input for the agreement test of the decision diagram"
RANDOM_INPUTS = 5000
PICKED_BASES = 20

needs_dump = pytest.mark.skipif(not DUMP_PATH.is_file(), reason="layer1.json dump not built")


def _script() -> Any:
    spec = importlib.util.spec_from_file_location("_classifier_decision_diagram", SCRIPT_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


diagram = _script()


@pytest.fixture(scope="module")
def graph() -> dict[str, Any]:
    return diagram.load()


@pytest.fixture(scope="module")
def dump() -> dict[str, Any]:
    return json.loads(DUMP_PATH.read_text(encoding="utf-8"))


def _decisions(graph: dict[str, Any]) -> list[dict[str, Any]]:
    return [n for n in graph["nodes"].values() if n["kind"] == "decision"]


# ------------------------------------------------------------------ the source


def test_source_loads_and_validates(graph):
    assert graph["version"] == 1
    assert graph["date"] == "2026-12-05"
    assert graph["pages"][0]["id"] == "overview"
    kinds = {n["kind"] for n in graph["nodes"].values()}
    assert kinds == {"decision", "step", "call", "outcome"}
    levels = {n["level"] for n in graph["nodes"].values() if n["kind"] == "outcome"}
    assert levels == {"refused", "unacceptable_risk", "high_risk", "limited_risk", "minimal_risk", "undetermined"}


def _write(tmp_path: Path, source: dict[str, Any]) -> Path:
    path = tmp_path / "source.json"
    path.write_text(json.dumps(source), encoding="utf-8")
    return path


def _raw() -> dict[str, Any]:
    return json.loads(diagram.SOURCE_PATH.read_text(encoding="utf-8"))


def _raw_node(source: dict[str, Any], node_id: str) -> dict[str, Any]:
    for page in source["pages"]:
        for node in page["nodes"]:
            if node.get("id") == node_id:
                return node
    raise KeyError(node_id)


@pytest.mark.parametrize(
    ("change", "named"),
    [
        (lambda s: _raw_node(s, "le_limited")["exits"].pop("unknown"), "le_limited"),
        (lambda s: _raw_node(s, "le_limited")["exits"]["yes"].update(to="no_such_node"), "le_limited"),
        (lambda s: _raw_node(s, "le_limited").update(test={"python": "flags['x']"}), "le_limited"),
        (lambda s: _raw_node(s, "le_minimal_risk").update(level="minimal_or_none"), "le_minimal_risk"),
        (lambda s: _raw_node(s, "u61_safety")["exits"].update(unknown=None), "u61_safety"),
        (lambda s: _raw_node(s, "le_limited")["exits"].update(unknown={"to": "le_review", "marks": []}), "le_limited"),
        (lambda s: _raw_node(s, "rf_refused").update(id="rf_schema"), "rf_schema"),
        (lambda s: _raw_node(s, "ov_article_50").update(page="no_such_page"), "ov_article_50"),
        (lambda s: _raw_node(s, "u61_safety").update(test={"fact": "no_such_fact"}), "u61_safety"),
        (lambda s: _raw_node(s, "u61_safety").update(question="Is it a component."), "u61_safety"),
    ],
)
def test_the_validator_names_the_node(tmp_path, change, named):
    source = _raw()
    change(source)
    with pytest.raises(diagram.DiagramError, match=named):
        diagram.load(_write(tmp_path, source))


def test_the_validator_refuses_a_page_the_overview_never_calls(tmp_path):
    source = _raw()
    source["pages"].append({"id": "orphan", "title": "a page nobody calls", "start": "orphan_end", "nodes": [
        {"kind": "outcome", "id": "orphan_end", "level": "minimal_risk", "text": "x", "provisions": []}]})
    with pytest.raises(diagram.DiagramError, match="orphan"):
        diagram.load(_write(tmp_path, source))


def test_answers_name_the_causes_of_review(graph):
    assert graph["answers"]["review_marks"] == list(REVIEW_CAUSES)
    set_marks = {m for n in graph["nodes"].values() for m in diagram._marks_set(n)}
    assert set(REVIEW_CAUSES) <= set_marks


# ------------------------------------------------------------------ the tables


def _code_tables() -> dict[str, list[dict[str, Any]]]:
    """The code's tables, in the columns and order the source copies them."""
    article_5 = []
    for flag, (node, fragment) in code.ARTICLE_5_POINT_BY_FLAG.items():
        exc = code.ARTICLE_5_EXCULPATING_FACT.get(flag)
        template = "plain" if exc is None else "clears" if flag in code.ARTICLE_5_CLEARS_ABSENT_FLAG else "exception"
        article_5.append({"flag": flag, "provision": node, "fragment": fragment,
                          "exculpating_fact": exc[0] if exc else None, "exculpating_value": exc[1] if exc else None,
                          "template": template})
    numbers = SCHEMA["properties"]["domain"]["x-annex-iii-area-values"]
    uses, points = [], []
    for rule in code.ANNEX_III_RULES:
        points.append({"node": rule["node"], "label": rule["label"], "domain": rule["domain"],
                       "number": numbers[rule["domain"]]})
        for kind, pairs in (("use", rule["uses"]), ("also_matching", rule["also_matching"])):
            uses.extend({"point": rule["node"], "label": rule["label"], "domain": rule["domain"], "fact": fact,
                         "unit": unit, "kind": kind} for fact, unit in pairs)
    return {
        "article_5_points": article_5,
        "article_5_point_h": [{
            "biometric_fact": "real_time_remote_biometric_public",
            "purpose_fact": code.LAW_ENFORCEMENT_PURPOSE_FACT,
            "carve_out_fact": code.ARTICLE_5_POINT_H_EXCULPATING[0],
            "carve_out_value": code.ARTICLE_5_POINT_H_EXCULPATING[1],
            "provision": code.ARTICLE_5_POINT_H,
            "fragment": code.ARTICLE_5_POINT_H_FRAGMENT,
        }],
        "fact_entailments": [{"narrower": n, "wider": w, "provision": p} for n, w, p in code.FACT_ENTAILMENTS],
        "annex_iii_uses": uses,
        "annex_iii_points": points,
        "article_6_3_conditions": [{"fact": f, "provisions": list(p), "label": label}
                                   for f, p, label in code.ARTICLE_6_3_CONDITIONS],
        "article_50_triggers": [{"fact": f, "provision": p, "note": note} for f, p, note in code.ARTICLE_50_RULES],
    }


def test_tables_equal_the_code(graph):
    expected = _code_tables()
    assert sorted(graph["tables"]) == sorted(expected)
    for name, rows in expected.items():
        drawn = graph["tables"][name]
        missing = [row for row in rows if row not in drawn]
        extra = [row for row in drawn if row not in rows]
        assert not missing, f"table {name}: rows of the code not in the diagram: {missing}"
        assert not extra, f"table {name}: rows of the diagram not in the code: {extra}"
        assert drawn == rows, f"table {name}: the rows are not in the code's order"
    # The point (h) row reads the same facts as the classifier's point (h) rule.
    assert code.ARTICLE_5_POINT_H_EXCULPATING[0] in {
        n["test"]["fact"] for n in _decisions(graph) if n["id"].startswith("a5_h_") and "fact" in n["test"]
    }


def _facts_read() -> set[str]:
    tables = _code_tables()
    facts = {row["flag"] for row in tables["article_5_points"]}
    facts |= {row["exculpating_fact"] for row in tables["article_5_points"] if row["exculpating_fact"]}
    row = tables["article_5_point_h"][0]
    facts |= {row["biometric_fact"], row["purpose_fact"], row["carve_out_fact"]}
    facts |= {row[k] for row in tables["fact_entailments"] for k in ("narrower", "wider")}
    facts |= {row["fact"] for name in ("annex_iii_uses", "article_6_3_conditions", "article_50_triggers")
              for row in tables[name]}
    facts |= {*ARTICLE_6_1_FACTS, code.ANNEX_I_SECTION_FACT, "medical_or_safety_component",
              code.LAW_ENFORCEMENT_PURPOSE_FACT, "profiling_of_natural_persons"}
    return facts


def test_every_fact_the_classifier_reads_has_a_diamond(graph):
    with_diamond = {
        n["test"]["fact"]
        for n in _decisions(graph)
        if "fact" in n["test"] and all(n["exits"][k] is not None for k in ("yes", "no", "unknown"))
    }
    missing = sorted(_facts_read() - with_diamond)
    assert not missing, f"facts the classifier reads with no diamond: {missing}"


def test_every_rule_name_is_drawn(graph):
    source = Path(code.__file__).read_text(encoding="utf-8")
    rules = set(re.findall(r"rule ([a-z0-9_]+):", source))
    assert len(rules) >= 9
    drawn = {n.get("rule") for n in _decisions(graph)}
    missing = sorted(rules - drawn)
    assert not missing, f"rule names of classify.py with no node: {missing}"


@needs_dump
def test_provisions_resolve(graph, dump):
    ids = {n["id"] for n in dump["nodes"]}
    cited = {(node["id"], p) for node in graph["nodes"].values() for p in node.get("provisions", [])}
    unresolved = sorted((nid, p) for nid, p in cited if p not in ids)
    assert not unresolved, f"provisions that are not Layer 1 nodes: {unresolved}"


# ------------------------------------------------------------------ the agreement set


def _collect(value: Any, out: list[dict[str, Any]]) -> None:
    if isinstance(value, dict):
        if isinstance(value.get("flags"), dict):
            out.append(value)
            return
        for item in value.values():
            _collect(item, out)
    elif isinstance(value, list):
        for item in value:
            _collect(item, out)


def _held_features() -> list[tuple[str, dict[str, Any]]]:
    """(a): every features object of eval/gold/*.json and of the demo systems' scripts."""
    from tests.unit.test_demo_systems_facts import _every_features, _load

    held: list[tuple[str, dict[str, Any]]] = []
    for path in sorted((ROOT / "eval" / "gold").glob("*.json")):
        found: list[dict[str, Any]] = []
        _collect(json.loads(path.read_text(encoding="utf-8")), found)
        held.extend((f"{path.name} #{i}", f) for i, f in enumerate(found))
    demo = _every_features(_load("record_mcp_demo"), _load("make_compliance"), _load("make_prohibition"))
    held.extend((f"demo: {where}", f) for where, f in demo)
    seen: set[str] = set()
    unique = []
    for where, features in held:
        key = json.dumps(features, sort_keys=True)
        if key not in seen:
            seen.add(key)
            unique.append((where, features))
    return unique


def _flips(name: str, base: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    """(b): every single fact set true, false and removed; domain set to each value and removed."""
    out = []
    for fact in FACTS:
        for value in (True, False, None):
            features = copy.deepcopy(base)
            flags = features.setdefault("flags", {})
            if value is None:
                flags.pop(fact, None)
            else:
                flags[fact] = value
            out.append((f"{name}, {fact}={'removed' if value is None else value}", features))
    for domain in [*DOMAINS, "removed"]:
        features = copy.deepcopy(base)
        if domain == "removed":
            features.pop("domain", None)
        else:
            features["domain"] = domain
        out.append((f"{name}, domain={domain}", features))
    return out


def _random_inputs() -> list[tuple[str, dict[str, Any]]]:
    """(c): each fact independently true, false or absent; domain one of its values or absent."""
    rng = random.Random(195)
    out = []
    for i in range(RANDOM_INPUTS):
        flags = {}
        for fact in FACTS:
            choice = rng.choice((True, False, "absent"))
            if choice != "absent":
                flags[fact] = choice
        features: dict[str, Any] = {"description": DESCRIPTION, "flags": flags}
        domain = rng.choice([*DOMAINS, "absent"])
        if domain != "absent":
            features["domain"] = domain
        out.append((f"random #{i}", features))
    return out


def agreement_set() -> list[tuple[str, dict[str, Any]]]:
    held = _held_features()
    validator = diagram._features_validator()
    valid = [(w, f) for w, f in held if validator.is_valid(f)]
    picked = random.Random(195).sample(valid, PICKED_BASES)
    bases = [
        ("all facts unknown", {"description": DESCRIPTION, "flags": {}}),
        ("all facts false", {"description": DESCRIPTION, "flags": dict.fromkeys(FACTS, False)}),
        *((f"picked {where}", f) for where, f in picked),
    ]
    flipped = [item for name, base in bases for item in _flips(name, base)]
    return [*held, *bases, *flipped, *_random_inputs(), *_branch_bases(), *_area_inputs()]


def _branch_bases() -> list[tuple[str, dict[str, Any]]]:
    """(d): five mock bases for branches sets (a) to (c) do not reach, and their flips.

    Sets (a) to (c) reach no input with the Article 6(1) route proven and no
    listed use true (with each listed use true in a third of the random
    inputs, almost no random input has all 25 false), none with the section unknown, a
    listed use true and an Article 6(3) condition true as the only cause of
    review, and no limited_risk answer whose only cause is an unknown
    Article 6(1) fact or an unknown listed use. Each base is flipped like the
    bases of (b), so one flip reaches each of these.
    """
    def base(section: bool | None, domain: str, use: str, value: bool | None) -> dict[str, Any]:
        flags = dict.fromkeys(FACTS, False)
        flags.update(annex_i_covered_product=True, third_party_conformity_assessment_required=True)
        if section is None:
            flags.pop("annex_i_section_b_legislation")
        else:
            flags["annex_i_section_b_legislation"] = section
        if value is None:
            flags.pop(use)
        else:
            flags[use] = value
        return {"description": DESCRIPTION, "domain": domain, "flags": flags}

    bases = [
        ("route base, Section B, education area", base(True, "education", "annex_iii_3a_admission", None)),
        ("route base, section unknown, employment area", base(None, "employment", "annex_iii_4a_recruitment", None)),
        # A listed use true while the section is unknown: its flips set one
        # Article 6(3) condition true, the only cause of review (ruling R5).
        ("route base, section unknown, a listed use true", base(None, "employment", "annex_iii_4a_recruitment", True)),
        ("limited base, every other fact false", {"description": DESCRIPTION, "flags": {
            **dict.fromkeys(FACTS, False), "interacts_with_natural_persons": True}}),
        ("limited base, the assessment required", {"description": DESCRIPTION, "flags": {
            **dict.fromkeys(FACTS, False), "interacts_with_natural_persons": True,
            "third_party_conformity_assessment_required": True}}),
    ]
    return [*bases, *(item for name, b in bases for item in _flips(name, b))]


def _area_inputs() -> list[tuple[str, dict[str, Any]]]:
    """(e): for each listed use of each point of ANNEX_III_RULES, domain set to
    that point's area, every fact false, that use removed (25 inputs).

    The area chain of annex_iii_reading asks the listed uses of the domain's
    point in order; a later use is unknown on the walk only when the earlier
    ones of its point are false, which no input of (a) to (d) has for 13 of
    them.
    """
    out = []
    for rule in code.ANNEX_III_RULES:
        for fact, _unit in rule["uses"]:
            flags = dict.fromkeys(FACTS, False)
            flags.pop(fact)
            out.append((f"area input, domain {rule['domain']}, {fact} removed",
                        {"description": DESCRIPTION, "domain": rule["domain"], "flags": flags}))
    return out


def impossible_exits(graph: dict[str, Any]) -> dict[tuple[str, str], str]:
    """The exits no input can take, each with the reason it is impossible by construction.

    They are drawn because the validator asks for all three exits of a test
    on a fact or on domain.
    """
    impossible: dict[tuple[str, str], str] = {}
    for row in graph["tables"]["annex_iii_uses"]:
        if row["kind"] == "use":
            # The area chain is walked only when ar_confirmed answered no, so
            # no listed use is true there.
            impossible[(f"ar_area_use_{row['fact']}", "yes")] = "the area chain is walked only with no listed use true"
    for row in graph["tables"]["annex_iii_points"][1:]:
        # An absent or null domain leaves at the first area question, so the
        # later ones never see it unknown.
        impossible[(f"ar_area_{row['number']}", "unknown")] = "an unknown domain leaves at the first area question"
    # emotion_recognition is also Annex III point 1(c): true, it confirms a
    # point, and the walk leaves by the Annex III exit before Article 50.
    impossible[("t50_emotion_recognition", "yes")] = "emotion_recognition true confirms Annex III point 1(c) first"
    return impossible


def _code_answer(features: dict[str, Any], dump: dict[str, Any]) -> dict[str, Any]:
    envelope = classify_ai_system(copy.deepcopy(features), dump)
    answer = envelope["answer"]
    return {
        "level": answer["risk_category"],
        "review": envelope["status"] == "requires_human_review",
        "unacceptable_risk": answer["unacceptable_risk"],
        "article_6_3_exception_candidate": answer["article_6_3_exception_candidate"],
    }


@pytest.fixture(scope="module")
def walked(graph, dump) -> list[tuple[str, dict[str, Any], dict[str, Any], dict[str, Any]]]:
    out = []
    for where, features in agreement_set():
        walk = diagram.walk(graph, copy.deepcopy(features), dump)
        out.append((where, features, walk, _code_answer(features, dump)))
    return out


ANSWER_KEYS = ("level", "review", "unacceptable_risk", "article_6_3_exception_candidate")


@needs_dump
def test_agrees_with_the_classifier(walked):
    failures = []
    for where, features, walk, answer in walked:
        drawn = {k: walk[k] for k in ANSWER_KEYS}
        if drawn != answer:
            failures.append(
                f"{where}\n  input: {json.dumps(features, sort_keys=True)}\n  diagram: {drawn}\n"
                f"  classifier: {answer}\n  path: {' > '.join(walk['path'])}"
            )
    assert not failures, f"{len(failures)} of {len(walked)} inputs disagree; the first five:\n" + "\n".join(failures[:5])


@needs_dump
def test_refused_input_agrees(graph, dump):
    refused = [
        {"description": DESCRIPTION, "flags": {"social_scoring": "yes"}},
        # A fact that left the schema, taken from removed_facts.py so this file
        # names none of them (tests/unit/test_removed_facts_guard.py).
        {"description": DESCRIPTION, "flags": {next(iter(REMOVED_FACT_REPLACEMENTS)): True}},
        {"description": DESCRIPTION, "domain": "healthcare", "flags": {}},
    ]
    for features in refused:
        walk = diagram.walk(graph, copy.deepcopy(features), dump)
        answer = _code_answer(features, dump)
        assert walk["path"][-1] == "rf_refused", walk["path"]
        assert {k: walk[k] for k in ANSWER_KEYS} == answer == {
            "level": None, "review": False, "unacceptable_risk": None, "article_6_3_exception_candidate": False,
        }


@needs_dump
def test_every_exit_is_taken(graph, walked):
    taken = {tuple(pair) for _w, _f, walk, _a in walked for pair in walk["exits"]}
    impossible = impossible_exits(graph)
    every_exit = {
        (node["id"], key)
        for node in _decisions(graph)
        for key, ex in node["exits"].items()
        if ex is not None
    }
    assert set(impossible) <= every_exit, sorted(set(impossible) - every_exit)
    taken_but_listed = sorted(taken & set(impossible))
    assert not taken_but_listed, f"exits listed as impossible that an input takes: {taken_but_listed}"
    missing = sorted(every_exit - taken - set(impossible))
    assert not missing, f"exits no input of the agreement set takes: {missing}"


@needs_dump
def test_every_node_is_reached(graph, walked):
    reached = {nid for _w, _f, walk, _a in walked for nid in walk["path"]}
    missing = sorted(set(graph["nodes"]) - reached)
    assert not missing, f"nodes no input of the agreement set reaches: {missing}"
