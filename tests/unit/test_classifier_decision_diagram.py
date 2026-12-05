"""The decision diagram of classify_ai_system agrees with the code (B195 tasks 1 and 2).

docs/diagrams/classifier_decision.json is the diagram's source and
scripts/make_classifier_decision_diagram.py its loader and walker. These
tests hold the source to the code: its tables equal the code's tables row for
row, every fact the classifier reads has a diamond, every rule name of the
rationale is drawn, every provision is a node of the Layer 1 dump, and on a
fixed agreement set the walk gives the level, the review, unacceptable_risk
and article_6_3_exception_candidate that classify_ai_system gives, and
reaches every node. The elicitation page (not walked) is held to the elicitor
exit by exit: each exit names a case, run through elicitor.elicit with a mock
model client. The rendered files (the Markdown page with its Mermaid blocks,
the DOT files, the SVG files) are current and well formed. Offline: the real
Layer 1 dump on disk, mock data inputs, no model, no network.
"""

from __future__ import annotations

import collections
import copy
import importlib.util
import json
import random
import re
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import pytest

from tere4ai.elicit_features import elicitor
from tere4ai.mcp_server import classify as code
from tere4ai.mcp_server import elicit as elicit_rules
from tere4ai.mcp_server.classify import classify_ai_system
from tere4ai.mcp_server.removed_facts import REMOVED_FACT_REPLACEMENTS, domain_refusal
from tere4ai.mcp_server.review_causes import ARTICLE_6_1_FACTS, REVIEW_CAUSES, review_causes
from tere4ai.mcp_server.tools import NON_LEGAL_ADVICE_NOTICE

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


def _walked_nodes(graph: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """The nodes of the pages walk() follows (every page but the elicitation page)."""
    walked = {p["id"] for p in graph["pages"] if p["walked"]}
    return {nid: n for nid, n in graph["nodes"].items() if graph["page_of"][nid] in walked}


# ------------------------------------------------------------------ the source


def test_source_loads_and_validates(graph):
    assert graph["version"] == 1
    assert graph["date"] == "2026-12-05"
    assert graph["pages"][0]["id"] == "overview"
    kinds = {n["kind"] for n in graph["nodes"].values()}
    assert kinds == {"decision", "step", "call", "outcome"}
    levels = {n["level"] for n in _walked_nodes(graph).values() if n["kind"] == "outcome"}
    assert levels == {"refused", "unacceptable_risk", "high_risk", "limited_risk", "minimal_risk", "undetermined"}
    assert [p["id"] for p in graph["pages"] if not p["walked"]] == ["elicitation"]
    assert graph["pages"][1]["id"] == "elicitation" and graph["pages"][0]["start"] == "ov_elicitation"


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
        (lambda s: _raw_node(s, "el_words")["exits"]["yes"].pop("case"), "el_words"),
        (lambda s: _raw_node(s, "el_words").update(test={"fact": "social_scoring"}), "el_words"),
        (lambda s: _raw_node(s, "u61_safety").update(test={"code": "_locate"}), "u61_safety"),
        (lambda s: _raw_node(s, "le_minimal_risk").update(to="le_limited"), "le_minimal_risk"),
        (lambda s: _raw_node(s, "le_minimal_risk").pop("no_provision"), "le_minimal_risk"),
        (lambda s: _raw_node(s, "le_limited")["exits"]["yes"].update(impossible=""), "le_limited"),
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
    """The exits no input can take, each with its reason, read from the
    source (the field impossible of an exit, final review M3). They are drawn,
    dashed, because the validator asks for all three exits of a test on a
    fact or on domain."""
    return {
        (node["id"], key): ex["impossible"]
        for node in _decisions(graph)
        for key, ex in node["exits"].items()
        if isinstance(ex, dict) and "impossible" in ex
    }


def _code_answer(features: dict[str, Any], dump: dict[str, Any]) -> dict[str, Any]:
    """The four compared answers, and beside them the causes of review the
    code finds (review_causes on the answer and its missing facts), the
    nodes it cites and its transparency duties."""
    envelope = classify_ai_system(copy.deepcopy(features), dump)
    answer = envelope["answer"]
    return {
        "level": answer["risk_category"],
        "review": envelope["status"] == "requires_human_review",
        "unacceptable_risk": answer["unacceptable_risk"],
        "article_6_3_exception_candidate": answer["article_6_3_exception_candidate"],
        "causes": review_causes(answer, envelope["missing_facts"]),
        "cited": list(envelope.get("source_nodes") or []),
        "transparency_duties": answer.get("transparency_duties"),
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
        if drawn != {k: answer[k] for k in ANSWER_KEYS}:
            failures.append(
                f"{where}\n  input: {json.dumps(features, sort_keys=True)}\n  diagram: {drawn}\n"
                f"  classifier: {answer}\n  path: {' > '.join(walk['path'])}"
            )
    assert not failures, f"{len(failures)} of {len(walked)} inputs disagree; the first five:\n" + "\n".join(failures[:5])


@needs_dump
def test_causes_of_review_agree(walked):
    """The causes of review the walk marks equal review_causes, in its order
    (REVIEW_CAUSES, which answers.review_marks equals), on every answer that
    is neither undetermined nor refused (final review I1)."""
    failures = []
    compared = 0
    for where, features, walk, answer in walked:
        if answer["level"] in (None, "undetermined"):
            continue
        compared += 1
        if walk["causes"] != answer["causes"]:
            failures.append(
                f"{where}\n  input: {json.dumps(features, sort_keys=True)}\n  diagram: {walk['causes']}\n"
                f"  review_causes: {answer['causes']}\n  path: {' > '.join(walk['path'])}"
            )
    assert compared > 9000
    assert not failures, f"{len(failures)} of {compared} answers disagree on the causes; the first five:\n" + "\n".join(failures[:5])


def _cited(provision: str, cited: list[str]) -> bool:
    """The provision is cited, or is an ancestor of a cited node (its id a prefix up to a colon)."""
    return any(node == provision or node.startswith(provision + ":") for node in cited)


@needs_dump
def test_outcome_provisions_are_cited(graph, walked):
    """Every provision of the outcome reached is cited by classify_ai_system,
    or is an ancestor of a node it cites; an outcome with no provision is
    reached only where the code cites nothing (final review M4)."""
    failures = []
    for where, _features, walk, answer in walked:
        outcome = graph["nodes"][walk["path"][-1]]
        missing = [p for p in outcome["provisions"] if not _cited(p, answer["cited"])]
        if missing or ("no_provision" in outcome and answer["cited"]):
            failures.append(f"{where}: {outcome['id']} provisions {missing} not cited; cited {answer['cited']}")
    assert not failures, f"{len(failures)} inputs; the first five:\n" + "\n".join(failures[:5])


@needs_dump
def test_section_b_without_a_listed_use_lists_no_article_50_duty(walked):
    """The step r61_b_article_2_2 says transparency_duties is empty (final review M6)."""
    reaching = [answer for _w, _f, walk, answer in walked if "r61_b_article_2_2" in walk["path"]]
    assert reaching
    assert all(answer["transparency_duties"] == [] for answer in reaching)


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
        assert {k: walk[k] for k in ANSWER_KEYS} == {k: answer[k] for k in ANSWER_KEYS} == {
            "level": None, "review": False, "unacceptable_risk": None, "article_6_3_exception_candidate": False,
        }


@needs_dump
def test_every_exit_is_taken(graph, walked):
    taken = {tuple(pair) for _w, _f, walk, _a in walked for pair in walk["exits"]}
    impossible = impossible_exits(graph)
    every_exit = {
        (node["id"], key)
        for node in _walked_nodes(graph).values()
        if node["kind"] == "decision"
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
    missing = sorted(set(_walked_nodes(graph)) - reached)
    assert not missing, f"nodes no input of the agreement set reaches: {missing}"


# ------------------------------------------------------------------ the elicitation page
#
# Each exit of the elicitation page names a case; the case is a description,
# the replies a mock model client gives, the fact it is about, and the exits
# it takes in order. The test follows those exits on the page to the outcome
# they reach, runs elicitor.elicit on the case, and asserts what the outcome
# names: kept, dropped and named, not kept, unknown, or failed.

ELICITATION_DESCRIPTION = (
    "A chatbot on the website of a bank answers questions from customers about opening "
    "hours and card fees. It does not make or support any decision about credit."
)
FLAG = "interacts_with_natural_persons"
FLAG_PATH = f"flags.{FLAG}"
KEPT_QUOTE = "A chatbot on the website of a bank answers questions"
KEPT_REPLY = {"features": {"flags": {FLAG: True}}, "quotes": {FLAG_PATH: KEPT_QUOTE}}
SNAPSHOTS_DIR = ROOT / "data" / "snapshots"
# A domain that is not a value of the schema (the domain_refusal branch of _drop_domain).
OUTSIDE_DOMAIN = "banking"
# A definition the default prompt quotes, removed from a copy of the dump.
UNRESOLVED_DEFINITION = "eu-ai-act:definition:profiling"

_START = [("el_prompt", "yes"), ("el_reply", "yes"), ("el_unknown", "no")]
_FLAG_CHECKS = [("el_is_domain", "no"), ("el_in_schema", "yes"), ("el_boolean", "yes"), ("el_schema", "yes")]
_QUOTE_OK = [("el_quote", "yes"), ("el_words", "yes"), ("el_found", "yes")]
_OUTSIDE_SCHEMA = [("el_is_domain", "no"), ("el_in_schema", "yes"), ("el_boolean", "yes"), ("el_schema", "no")]

ELICITATION_CASES: dict[str, dict[str, Any]] = {
    "a_quoted_flag_is_kept": {
        "replies": [KEPT_REPLY], "path": FLAG_PATH, "exits": [*_START, *_FLAG_CHECKS, *_QUOTE_OK],
    },
    "an_unresolved_provision_stops_the_call": {
        "replies": [KEPT_REPLY], "path": None, "exits": [("el_prompt", "no")], "dump": "unresolved", "calls": 0,
    },
    "a_reply_that_is_not_json_is_asked_again": {
        "replies": ["not json", KEPT_REPLY], "path": FLAG_PATH, "calls": 2,
        "exits": [("el_prompt", "yes"), ("el_reply", "no"), ("el_retry", "yes"), ("el_reply", "yes"),
                  ("el_unknown", "no"), *_FLAG_CHECKS, *_QUOTE_OK],
    },
    "two_replies_that_are_not_json_fail": {
        "replies": ["not json", "not json"], "path": None, "calls": 2,
        "exits": [("el_prompt", "yes"), ("el_reply", "no"), ("el_retry", "yes"), ("el_reply", "no"), ("el_retry", "no")],
    },
    "a_null_field_is_unknown": {
        "replies": [{"features": {"autonomy": None}, "quotes": {}}], "path": "autonomy",
        "exits": [("el_prompt", "yes"), ("el_reply", "yes"), ("el_unknown", "yes")],
    },
    "a_quoted_domain_is_kept": {
        "replies": [{"features": {"domain": "essential_services"}, "quotes": {"domain": "on the website of a bank"}}],
        "path": "domain",
        "exits": [*_START, ("el_is_domain", "yes"), ("el_domain_value", "yes"), ("el_schema", "yes"), *_QUOTE_OK],
    },
    "none_of_these_areas_is_never_taken": {
        "replies": [{"features": {"domain": "none_of_these_areas"}, "quotes": {"domain": "It does not make or support"}}],
        "path": "domain", "reason": elicitor.DOMAIN_DROP_NONE_REASON,
        "exits": [*_START, ("el_is_domain", "yes"), ("el_domain_value", "no")],
    },
    "a_domain_outside_the_schema_is_dropped": {
        "replies": [{"features": {"domain": OUTSIDE_DOMAIN}, "quotes": {"domain": "on the website of a bank"}}],
        "path": "domain",
        "reason": elicitor.DOMAIN_DROP_OUTSIDE_REASON.format(refusal=domain_refusal(OUTSIDE_DOMAIN)),
        "exits": [*_START, ("el_is_domain", "yes"), ("el_domain_value", "no")],
    },
    "a_fact_outside_the_schema_is_not_kept": {
        "replies": [{"features": {"flags": {"invented_flag": True}}, "quotes": {"flags.invented_flag": KEPT_QUOTE}}],
        "path": "flags.invented_flag",
        "exits": [*_START, ("el_is_domain", "no"), ("el_in_schema", "no")],
    },
    "a_flag_that_is_not_true_or_false_is_unknown": {
        "replies": [{"features": {"flags": {FLAG: "yes"}}, "quotes": {FLAG_PATH: KEPT_QUOTE}}],
        "path": FLAG_PATH,
        "exits": [*_START, ("el_is_domain", "no"), ("el_in_schema", "yes"), ("el_boolean", "no")],
    },
    "a_reply_outside_the_schema_twice_fails": {
        "replies": [{"features": {"autonomy": "sometimes"}, "quotes": {"autonomy": KEPT_QUOTE}}], "path": None,
        "calls": 2,
        "exits": [*_START, *_OUTSIDE_SCHEMA, ("el_retry", "yes"), ("el_reply", "yes"), ("el_unknown", "no"),
                  *_OUTSIDE_SCHEMA, ("el_retry", "no")],
    },
    "a_fact_without_a_quote_is_dropped": {
        "replies": [{"features": {"flags": {"social_scoring": False}}, "quotes": {}}],
        "path": "flags.social_scoring", "reason": "no quote",
        "exits": [*_START, *_FLAG_CHECKS, ("el_quote", "no")],
    },
    "a_two_word_quote_is_dropped": {
        "replies": [{"features": {"flags": {FLAG: True}}, "quotes": {FLAG_PATH: "card fees."}}],
        "path": FLAG_PATH, "reason": "quote shorter than three words",
        "exits": [*_START, *_FLAG_CHECKS, ("el_quote", "yes"), ("el_words", "no")],
    },
    "a_quote_not_in_the_description_is_dropped": {
        "replies": [{"features": {"flags": {FLAG: True}}, "quotes": {FLAG_PATH: "a bot that talks to people"}}],
        "path": FLAG_PATH, "reason": "quote not in the description",
        "exits": [*_START, *_FLAG_CHECKS, ("el_quote", "yes"), ("el_words", "yes"), ("el_found", "no")],
    },
}


class _MockModel:
    """A mock model client: gives its replies in order, the last one again
    when none is left, and counts the calls."""

    model = "mock"

    def __init__(self, replies: list[Any]) -> None:
        self.replies = list(replies)
        self.calls = 0

    def complete(self, system: str, user: str) -> str:
        reply = self.replies[min(self.calls, len(self.replies) - 1)]
        self.calls += 1
        return reply if isinstance(reply, str) else json.dumps(reply)


def _elicitation_page(graph: dict[str, Any]) -> dict[str, Any]:
    return next(p for p in graph["pages"] if p["id"] == "elicitation")


def _elicitation_exits() -> list[tuple[str, str, str]]:
    graph = diagram.load()
    return [
        (node["id"], key, case)
        for node in _elicitation_page(graph)["nodes"]
        if node["kind"] == "decision"
        for key, ex in node["exits"].items()
        if ex is not None
        for case in diagram.exit_cases(ex)
    ]


ELICITATION_EXITS = _elicitation_exits()


def _follow(graph: dict[str, Any], exits: list[tuple[str, str]]) -> str:
    """Follow the case's exits on the elicitation page; the last outcome passed."""
    nodes = graph["nodes"]
    todo = list(exits)
    current: Any = _elicitation_page(graph)["start"]
    outcome = None
    while current != "return":
        node = nodes[current]
        if node["kind"] == "decision":
            assert todo, f"the case's exits end before {current}"
            expected, key = todo.pop(0)
            assert expected == current, f"the case takes {expected}, the page reaches {current}"
            current = node["exits"][key]["to"]
        elif node["kind"] == "outcome":
            outcome = current
            if not todo or "to" not in node:
                break
            current = node["to"]
        else:
            current = node["to"]
    assert not todo, f"exits the page never reaches: {todo}"
    assert outcome is not None
    return outcome


def _value(features: dict[str, Any] | None, path: str) -> Any:
    head, _, name = path.partition(".")
    value = (features or {}).get(head, KeyError)
    if name:
        value = value.get(name, KeyError) if isinstance(value, dict) else KeyError
    return value


def test_every_elicitation_exit_names_a_case(graph):
    named = {case for _d, _k, case in ELICITATION_EXITS}
    assert named == set(ELICITATION_CASES), (sorted(named - set(ELICITATION_CASES)), sorted(set(ELICITATION_CASES) - named))
    every_exit = {
        (node["id"], key)
        for node in _elicitation_page(graph)["nodes"]
        if node["kind"] == "decision"
        for key, ex in node["exits"].items()
        if ex is not None
    }
    assert every_exit == {(d, k) for d, k, _c in ELICITATION_EXITS}
    for node in _elicitation_page(graph)["nodes"]:
        if node["kind"] == "decision":
            assert callable(getattr(elicitor, node["test"]["code"], None)), node["id"]


@needs_dump
@pytest.mark.parametrize(("decision", "key", "case"), ELICITATION_EXITS, ids=[f"{d}-{k}-{c}" for d, k, c in ELICITATION_EXITS])
def test_elicitation_exit(graph, dump, decision, key, case):
    spec = ELICITATION_CASES[case]
    assert (decision, key) in spec["exits"], f"case {case} does not take {decision} {key}"
    outcome = graph["nodes"][_follow(graph, spec["exits"])]
    used = dump
    if spec.get("dump") == "unresolved":
        used = {**dump, "nodes": [n for n in dump["nodes"] if n["id"] != UNRESOLVED_DEFINITION]}
    model = _MockModel(spec["replies"])
    result = elicitor.elicit(ELICITATION_DESCRIPTION, model, dump=used, snapshots_dir=SNAPSHOTS_DIR)
    if "calls" in spec:
        assert model.calls == spec["calls"]
    path = spec["path"]
    dropped_paths = [d["path"] for d in result.dropped]
    level = outcome["level"]
    if level == "failed":
        assert result.features is None, result.notes
        return
    assert result.features is not None, result.notes
    if level == "kept":
        assert _value(result.features, path) is not KeyError
        quote = result.quotes[path]
        assert quote["text"] == ELICITATION_DESCRIPTION[quote["start"]:quote["end"]]
        assert path not in dropped_paths
    else:
        assert _value(result.features, path) is KeyError
        assert path not in result.quotes
    if level == "dropped":
        assert {"path": path, "reason": spec["reason"]} in result.dropped
    elif level == "not_kept":
        assert elicitor.OUTSIDE_SCHEMA_NOTE.format(path=path) in result.notes
        assert path not in dropped_paths
    elif level == "unknown":
        assert path not in dropped_paths
    else:
        assert level == "kept", level


def test_elicitation_page_prints_the_codes_numbers_and_version(graph):
    page = _elicitation_page(graph)
    texts = [page["title"]]
    for node in page["nodes"]:
        texts.extend([diagram.full_text(graph, node), diagram.drawn_text(graph, node)])
    joined = " ".join(texts)
    versions = set(re.findall(r"\bv\d+\b", joined))
    assert versions == {elicitor.DEFAULT_PROMPT_VERSION}
    numbers = set(re.findall(r"\b\d+\b", joined))
    assert numbers == {str(elicitor.MIN_QUOTE_WORDS), str(elicit_rules.MIN_DESCRIPTION_CHARS)}
    assert f"at least {elicitor.MIN_QUOTE_WORDS} words" in joined
    assert f"at least {elicit_rules.MIN_DESCRIPTION_CHARS} characters" in joined


# ------------------------------------------------------------------ the rendered files


def test_generated_files_are_current(graph):
    differ = diagram.check(graph)
    assert not differ, f"run scripts/make_classifier_decision_diagram.py; these differ: {differ}"


def test_check_names_each_file_that_differs(graph):
    changed = copy.deepcopy(graph)
    changed["nodes"]["el_kept"]["label"] = "Kept"
    assert diagram.check(changed) == [
        "docs/diagrams/classifier_decision.md",
        "docs/diagrams/classifier_decision/elicitation.dot",
    ]


def test_main_check_on_a_changed_source_returns_1_and_writes_nothing(tmp_path, capsys):
    source = _raw()
    _raw_node(source, "el_kept")["label"] = "Kept"
    changed = _write(tmp_path, source)
    written = [diagram.MARKDOWN_PATH, *sorted(diagram.PAGES_DIR.iterdir())]
    before = {path: (path.stat().st_mtime_ns, path.read_bytes()) for path in written}
    assert diagram.main(["--check", "--source", str(changed)]) == 1
    out = capsys.readouterr().out
    assert "differs from the generator: docs/diagrams/classifier_decision.md" in out
    assert "differs from the generator: docs/diagrams/classifier_decision/elicitation.dot" in out
    assert sorted(diagram.PAGES_DIR.iterdir()) == written[1:]
    assert {path: (path.stat().st_mtime_ns, path.read_bytes()) for path in written} == before
    assert diagram.main(["--check"]) == 0


def test_drawn_texts_are_short_and_name_no_file(graph):
    for node in graph["nodes"].values():
        text = diagram.drawn_text(graph, node)
        assert len(text) <= diagram.MAX_LABEL_CHARS, f"{node['id']}: {len(text)} characters drawn; give it a label"
        assert not diagram.FILE_NAME_RE.search(text), f"{node['id']}: the drawn text names a file: {text}"
    for page in graph["pages"]:
        assert not diagram.FILE_NAME_RE.search(page["title"]), page["id"]


def test_every_provision_has_its_cited_form(graph):
    cited = {p for node in graph["nodes"].values() for p in node.get("provisions", [])}
    assert not sorted(p for p in cited if diagram.provision_label(p) == p)
    assert diagram.provision_label("eu-ai-act:article-5:paragraph-1:point-a") == "Article 5(1)(a)"
    assert diagram.provision_label("eu-ai-act:article-5:paragraph-1:point-ba") == "Article 5(1)(ba)"
    assert diagram.provision_label("eu-ai-act:annex-iii:point-1:a") == "Annex III point 1(a)"
    assert diagram.provision_label("eu-ai-act:annex-iii") == "Annex III"
    assert diagram.provision_label("eu-ai-act:article-3:paragraph-1:point-46") == "Article 3(46)"
    assert diagram.provision_label("eu-ai-act:article-50:paragraph-4:subparagraph-2") == "Article 50(4), second subparagraph"
    assert diagram.provision_label("eu-ai-act:article-6:paragraph-3:subparagraph-3") == "Article 6(3), third subparagraph"


def test_markdown_names_the_date_the_notice_and_every_page(graph):
    text = diagram.MARKDOWN_PATH.read_text(encoding="utf-8")
    assert graph["date"] in text
    assert NON_LEGAL_ADVICE_NOTICE in text
    for number, page in enumerate(graph["pages"], start=1):
        assert f"\n## {number}. {page['title']}\n" in text
    assert "\u2014" not in text and "\u2013" not in text  # no em dash, no en dash


# The characters that must not appear unescaped inside a quoted Mermaid label.
MERMAID_UNESCAPED = set('"<>`|#')
_MERMAID_NODE = re.compile(r'^    ([a-z0-9_]+)(\{"|\[\["|\(\["|\("|\["|>")(.*?)("\}|"\]\]|"\]\)|"\)|"\])$')
_MERMAID_EDGE = re.compile(r'^    ([a-z0-9_]+) (-->|-\.->)(?:\|"(.*)"\|)? ([a-z0-9_]+)$')
_EDGE_LABEL = re.compile(r"^(yes|no|unknown)(, marks [a-z0-9_]+(, [a-z0-9_]+)*)?( \(cannot be taken\))?$")


def _mermaid_blocks_by_page(graph: dict[str, Any]) -> dict[str, list[str]]:
    text = diagram.MARKDOWN_PATH.read_text(encoding="utf-8")
    by_page: dict[str, list[str]] = {}
    for number, page in enumerate(graph["pages"], start=1):
        start = text.index(f"\n## {number}. {page['title']}\n")
        end = text.find("\n## ", start + 1)
        section = text[start:end if end >= 0 else len(text)]
        by_page[page["id"]] = re.findall(r"```mermaid\n(.*?)```", section, flags=re.S)
    return by_page


def _bare(label: str) -> str:
    """A label without its line breaks and Mermaid entities."""
    return re.sub(r"#\w+;", "", label.replace(diagram.MERMAID_BREAK, " "))


def test_mermaid_blocks_are_well_formed(graph):
    nodes = graph["nodes"]
    for page_id, blocks in _mermaid_blocks_by_page(graph).items():
        page = next(p for p in graph["pages"] if p["id"] == page_id)
        assert blocks, page_id
        defined: list[str] = []
        for block in blocks:
            lines = block.rstrip("\n").split("\n")
            assert lines[0] == "flowchart TD", page_id
            in_block = set()
            for line in lines[1:]:
                node = _MERMAID_NODE.match(line)
                edge = _MERMAID_EDGE.match(line)
                assert node or edge, f"{page_id}: a line that is neither a node nor an edge: {line}"
                if node:
                    nid, label = node.group(1), node.group(3)
                    assert not MERMAID_UNESCAPED & set(_bare(label)), f"{page_id}: unescaped in {line}"
                    in_block.add(nid)
                    if nid in nodes:
                        defined.append(nid)
                    continue
                source, arrow, label, target = edge.groups()
                assert source in in_block and target in in_block, f"{page_id}: an edge before its nodes: {line}"
                if source in nodes and nodes[source]["kind"] == "decision":
                    assert label is not None and _EDGE_LABEL.match(_bare(label)), f"{page_id}: {line}"
                    dashed = arrow == "-.->"
                    assert dashed == _bare(label).endswith(diagram.IMPOSSIBLE_TEXT), f"{page_id}: {line}"
                else:
                    assert label is None, f"{page_id}: only a decision's exit is labelled: {line}"
            real = [nid for nid in in_block if nid in nodes]
            assert len(real) <= diagram.MAX_BLOCK_NODES, f"{page_id}: {len(real)} nodes in one block"
        page_ids = [n["id"] for n in page["nodes"]]
        assert sorted(defined) == sorted(page_ids), f"{page_id}: each node is drawn once in the page's blocks"


@pytest.mark.skipif(shutil.which("dot") is None, reason="Graphviz dot is not on PATH, so no SVG is made here")
def test_svg_is_well_formed_xml(graph):
    for page in graph["pages"]:
        path = diagram.PAGES_DIR / f"{page['id']}.svg"
        root = ET.parse(path).getroot()
        assert root.tag.endswith("svg"), path
        ids = {element.get("id") for element in root.iter()}
        missing = sorted(n["id"] for n in page["nodes"] if n["id"] not in ids)
        assert not missing, f"{path.name}: nodes not in the SVG: {missing}"
        # Every edge of the .dot, and no other, is in the SVG (final review M5).
        dot_text = (diagram.PAGES_DIR / f"{page['id']}.dot").read_text(encoding="utf-8")
        # An invisible edge (it only orders the rows) is not drawn in the SVG.
        dot_edges = collections.Counter(
            edge.groups()
            for line in dot_text.splitlines()
            if "style=invis" not in line and (edge := re.match(r'^  "([a-z0-9_]+)" -> "([a-z0-9_]+)"', line))
        )
        svg_edges = collections.Counter(
            tuple(title.text.split("->"))
            for g in root.iter()
            if g.get("class") == "edge"
            for title in g
            if title.tag.endswith("title")
        )
        assert svg_edges == dot_edges, f"{path.name}: the edges differ from its .dot; regenerate"
