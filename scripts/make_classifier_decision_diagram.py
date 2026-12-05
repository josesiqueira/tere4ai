"""The decision diagram of elicit_features and classify_ai_system: its loader, validator, walker and renderers (B195).

The source of the diagram is docs/diagrams/classifier_decision.json, written
by hand: pages of nodes (decision, step, call, outcome) and the tables the
for_each nodes read, each table a copy of a table of
src/tere4ai/mcp_server/classify.py. load() reads the file, expands every
for_each node into one copy per row of its table, chained in the table's
order, and validates the result. walk() follows the graph for one features
object and returns the four answers the agreement test compares with
classify_ai_system: the level, whether the answer requires human review,
unacceptable_risk and article_6_3_exception_candidate. The walker reads only
the graph and the features (and the features schema, for the one test kind
schema_valid); it never calls the classifier, so a test that compares the
two answers checks that the diagram says what the code does
(tests/unit/test_classifier_decision_diagram.py).

  .venv/bin/python scripts/make_classifier_decision_diagram.py --walk FEATURES.json

prints the walked path, one node id per line, then the four answers.

  .venv/bin/python scripts/make_classifier_decision_diagram.py [--check]

writes docs/diagrams/classifier_decision.md (Mermaid), one .dot per page in
docs/diagrams/classifier_decision/ and, when Graphviz dot is on PATH, one
.svg per page; --check writes nothing and exits 1 naming each .md or .dot
file that differs. The elicitation page ("walked": false) is drawn but not
walked: its exits name the cases of the tests that run the elicitor.

The format, beyond the node kinds of the brief: a step may set a fact
(set_fact, for the facts corrected by the Act's definitions); a target
"return" ends the page and goes back to the call; a call whose page never
returns has no target (null); a for_each node may hold a dict of templates
keyed by the row's "template" column, a "where" filter on its rows, and
for_each nodes nested in a template (the outer row's values fill the nested
node's fields, never its template). A placeholder {column} that is the whole
string takes the row's value as it is (a list, a boolean); inside a longer
string a boolean is written true or false. "{next}" is the entry of the
next copy, or the for_each node's own target after the last row.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import textwrap
from functools import lru_cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from tere4ai.mcp_server.levels import RISK_CATEGORIES

ROOT = Path(__file__).resolve().parents[1]
SOURCE_PATH = ROOT / "docs" / "diagrams" / "classifier_decision.json"
FEATURES_SCHEMA_PATH = ROOT / "schema" / "json_schemas" / "system_features.schema.json"

OVERVIEW = "overview"
RETURN = "return"
NEXT = "{next}"
EXIT_KEYS = ("yes", "no", "unknown")
OUTCOME_LEVELS = (*RISK_CATEGORIES, "refused")
# The results of a page that walk() does not follow (the elicitation page):
# what happens to one proposed fact, or to the whole elicitation.
ELICITATION_RESULTS = ("kept", "dropped", "not_kept", "unknown", "failed")
TEST_KINDS = ("fact", "fact_is", "mark", "domain", "schema_valid", "code")
# The test kinds whose answer cannot be unknown: their unknown exit is null.
TWO_VALUED_TESTS = ("mark", "schema_valid", "code")
NODE_FIELDS: dict[str, tuple[set[str], set[str]]] = {
    # kind: (required fields, optional fields)
    "decision": ({"kind", "id", "question", "test", "provisions", "exits"}, {"rule", "label"}),
    "step": ({"kind", "id", "text", "to"}, {"marks", "set_fact", "label"}),
    "call": ({"kind", "id", "page", "to"}, set()),
    "outcome": ({"kind", "id", "level", "text", "provisions"}, {"label", "to", "no_provision"}),
}
PAGE_FIELDS = ({"id", "title", "start", "nodes"}, {"walked"})
FOR_EACH_FIELDS = ({"kind", "id", "table", "nodes", "to"}, {"where", "template_by"})
ID_RE = re.compile(r"^[a-z0-9_]+$")
PLACEHOLDER_RE = re.compile(r"\{([a-z_]+)\}")
MAX_STEPS = 100_000


class DiagramError(ValueError):
    """The source breaks a rule of the format; the message names the node."""


@lru_cache(maxsize=1)
def _features_schema() -> dict[str, Any]:
    return json.loads(FEATURES_SCHEMA_PATH.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _features_validator() -> Draft202012Validator:
    return Draft202012Validator(_features_schema())


def _schema_facts() -> set[str]:
    return set(_features_schema()["properties"]["flags"]["properties"])


def _schema_domains() -> list[Any]:
    return list(_features_schema()["properties"]["domain"]["enum"])


# ---------------------------------------------------------------- expansion


def _text_of(value: Any) -> str:
    return json.dumps(value) if isinstance(value, bool) or value is None else str(value)


def _fill(value: Any, row: dict[str, Any]) -> Any:
    """value with every {column} of row filled in; a nested for_each keeps its template."""
    if isinstance(value, str):
        whole = PLACEHOLDER_RE.fullmatch(value)
        if whole and whole.group(1) in row:
            return row[whole.group(1)]
        return PLACEHOLDER_RE.sub(
            lambda m: _text_of(row[m.group(1)]) if m.group(1) in row else m.group(0), value
        )
    if isinstance(value, list):
        return [_fill(item, row) for item in value]
    if isinstance(value, dict):
        nested = value.get("kind") == "for_each"
        return {key: (item if nested and key == "nodes" else _fill(item, row)) for key, item in value.items()}
    return value


def _impossible_for_row(node: dict[str, Any], row: dict[str, Any]) -> dict[str, Any]:
    """node with each exit's conditional "impossible" settled for this row.

    In a template, an exit's impossible may be {"when": {column: value or
    list of values}, "reason": text}: the exit cannot be taken in the copies
    of the rows that match (it keeps the reason), and can in the others (the
    field is dropped). A plain text holds for every row."""
    if node.get("kind") != "decision" or not isinstance(node.get("exits"), dict):
        return node
    exits = {}
    for key, ex in node["exits"].items():
        cond = ex.get("impossible") if isinstance(ex, dict) else None
        if isinstance(cond, dict):
            when = cond.get("when", {})
            matches = all(row.get(k) in (v if isinstance(v, list) else [v]) for k, v in when.items())
            ex = {k: v for k, v in ex.items() if k != "impossible"}
            if matches:
                ex["impossible"] = cond.get("reason")
        exits[key] = ex
    return {**node, "exits": exits}


def _with_next(node: dict[str, Any], target: str) -> dict[str, Any]:
    """node with "{next}" replaced by target in its own targets (not in a nested template)."""
    node = dict(node)
    if node.get("to") == NEXT:
        node["to"] = target
    if isinstance(node.get("exits"), dict):
        node["exits"] = {
            key: ({**ex, "to": target} if isinstance(ex, dict) and ex.get("to") == NEXT else ex)
            for key, ex in node["exits"].items()
        }
    return node


def _expand(
    nodes: list[Any], tables: dict[str, Any], page: str, rows_used: dict[str, set[int]] | None = None
) -> tuple[list[dict[str, Any]], dict[str, str], list[tuple[str, int] | None]]:
    """The nodes with every for_each expanded, the for_each aliases, and for
    each node its origin: (the outermost for_each id, the row's index) or
    None for a node written as it is. rows_used collects, per table, the
    indexes of the rows some for_each read (the renderer prints them)."""
    out: list[dict[str, Any]] = []
    aliases: dict[str, str] = {}
    origins: list[tuple[str, int] | None] = []
    if rows_used is None:
        rows_used = {}
    for node in nodes:
        if not isinstance(node, dict):
            raise DiagramError(f"page {page}: a node is not an object: {node!r}")
        if node.get("kind") != "for_each":
            out.append(node)
            origins.append(None)
            continue
        fid = node.get("id")
        required, optional = FOR_EACH_FIELDS
        keys = set(node)
        if not required <= keys or not keys <= required | optional:
            raise DiagramError(f"for_each {fid}: fields {sorted(keys)}, expected {sorted(required)} (+ {sorted(optional)})")
        table = tables.get(node["table"])
        if not isinstance(table, list):
            raise DiagramError(f"for_each {fid}: table {node['table']!r} is not in tables")
        where = node.get("where") or {}
        picked = [i for i, row in enumerate(table) if all(row.get(k) == v for k, v in where.items())]
        rows = [table[i] for i in picked]
        if not rows:
            raise DiagramError(f"for_each {fid}: no row of {node['table']} matches {where}")
        rows_used.setdefault(node["table"], set()).update(picked)
        copies: list[list[dict[str, Any]]] = []
        for row in rows:
            template = node["nodes"]
            if isinstance(template, dict):
                column = node.get("template_by", "template")
                if row.get(column) not in template:
                    raise DiagramError(f"for_each {fid}: no template for row {row}")
                template = template[row[column]]
            if not isinstance(template, list) or not template:
                raise DiagramError(f"for_each {fid}: the template is not a list of nodes")
            copies.append([_impossible_for_row(_fill(n, row), row) for n in template])
        entries = [copy[0].get("id") for copy in copies]
        for i, copy in enumerate(copies):
            target = entries[i + 1] if i + 1 < len(copies) else node["to"]
            sub_nodes, sub_aliases, _ = _expand([_with_next(n, target) for n in copy], tables, page, rows_used)
            out.extend(sub_nodes)
            origins.extend([(fid, i)] * len(sub_nodes))
            aliases.update(sub_aliases)
        aliases[fid] = entries[0]
    return out, aliases, origins


def _resolve(target: Any, aliases: dict[str, str]) -> Any:
    seen = set()
    while isinstance(target, str) and target in aliases:
        if target in seen:
            raise DiagramError(f"for_each alias loop at {target}")
        seen.add(target)
        target = aliases[target]
    return target


def _targets(node: dict[str, Any]) -> list[Any]:
    if node["kind"] == "decision":
        return [ex["to"] for ex in node["exits"].values() if isinstance(ex, dict)]
    if node["kind"] in ("step", "call") or (node["kind"] == "outcome" and "to" in node):
        return [node["to"]]
    return []


# ---------------------------------------------------------------- validation


def test_kind(test: Any) -> str | None:
    """The kind of a test object, or None when it is not one of TEST_KINDS."""
    if not isinstance(test, dict):
        return None
    keys = set(test)
    if keys == {"fact"} and isinstance(test["fact"], str):
        return "fact"
    if keys == {"fact", "is"} and isinstance(test["fact"], str) and isinstance(test["is"], bool):
        return "fact_is"
    if keys == {"mark"} and isinstance(test["mark"], str):
        return "mark"
    if keys == {"domain"} and test["domain"] in _schema_domains() and test["domain"] is not None:
        return "domain"
    if keys == {"schema_valid"} and test["schema_valid"] is True:
        return "schema_valid"
    if keys == {"code"} and isinstance(test["code"], str) and ID_RE.match(test["code"].lstrip("_")):
        return "code"
    return None


def exit_cases(ex: dict[str, Any]) -> list[Any]:
    """The cases an exit of an unwalked page names: one name, or a list of names."""
    case = ex.get("case")
    return list(case) if isinstance(case, list) else [case]


def _check_exit(nid: str, key: str, ex: Any, kind: str, walked: bool) -> None:
    if ex is None:
        if key == "unknown" and kind in TWO_VALUED_TESTS:
            return
        raise DiagramError(f"decision {nid}: exit {key} is null, but its test can answer {key}")
    if key == "unknown" and kind in TWO_VALUED_TESTS:
        raise DiagramError(f"decision {nid}: a {kind} test cannot be unknown, so its unknown exit is null")
    if not walked:
        # An exit of a page walk() does not follow names the case of the test
        # that takes it (tests/unit/test_classifier_decision_diagram.py).
        if not isinstance(ex, dict) or set(ex) != {"to", "case"}:
            raise DiagramError(f"decision {nid}: exit {key} is not {{\"to\", \"case\"}}")
        cases = exit_cases(ex)
        if not cases or not all(isinstance(c, str) and ID_RE.match(c) for c in cases):
            raise DiagramError(f"decision {nid}: exit {key} names no case")
        return
    if not isinstance(ex, dict) or not {"to", "marks"} <= set(ex) <= {"to", "marks", "impossible"}:
        raise DiagramError(f"decision {nid}: exit {key} is not {{\"to\", \"marks\"}} (+ impossible)")
    if not isinstance(ex["marks"], list) or not all(isinstance(m, str) for m in ex["marks"]):
        raise DiagramError(f"decision {nid}: exit {key} marks are not a list of names")
    if "impossible" in ex and not (isinstance(ex["impossible"], str) and ex["impossible"]):
        raise DiagramError(f"decision {nid}: exit {key} impossible is the reason no input can take it")


def _check_node(node: dict[str, Any], page_ids: set[str], walked: bool = True) -> None:
    nid = node.get("id")
    kind = node.get("kind")
    if kind not in NODE_FIELDS:
        raise DiagramError(f"node {nid}: unknown kind {kind!r}")
    if not isinstance(nid, str) or not ID_RE.match(nid):
        raise DiagramError(f"node {nid!r}: an id is lower case letters, digits and underscores")
    required, optional = NODE_FIELDS[kind]
    keys = set(node)
    if not required <= keys or not keys <= required | optional:
        raise DiagramError(f"{kind} {nid}: fields {sorted(keys)}, expected {sorted(required)} (+ {sorted(optional)})")
    if "label" in node and not (isinstance(node["label"], str) and node["label"]):
        raise DiagramError(f"{kind} {nid}: label is the short text drawn in place of the full one")
    if kind == "decision":
        if not isinstance(node["question"], str) or not node["question"].endswith("?"):
            raise DiagramError(f"decision {nid}: the question is a sentence ending with '?'")
        tkind = test_kind(node["test"])
        if tkind is None:
            raise DiagramError(f"decision {nid}: unknown test {node['test']!r}")
        if (tkind == "code") == walked:
            raise DiagramError(f"decision {nid}: a code test is the test of a page walk() does not follow, and only that")
        if tkind in ("fact", "fact_is") and node["test"]["fact"] not in _schema_facts():
            raise DiagramError(f"decision {nid}: {node['test']['fact']} is not a fact of the schema")
        provisions = node["provisions"]
        if not isinstance(provisions, list) or not all(isinstance(p, str) for p in provisions):
            raise DiagramError(f"decision {nid}: provisions are a list of Layer 1 node ids")
        if not provisions and tkind not in TWO_VALUED_TESTS:
            raise DiagramError(f"decision {nid}: provisions may be empty only for a test on a mark or the schema")
        if "rule" in node and not (isinstance(node["rule"], str) and ID_RE.match(node["rule"])):
            raise DiagramError(f"decision {nid}: rule is a rule name of the code")
        exits = node["exits"]
        if not isinstance(exits, dict) or set(exits) != set(EXIT_KEYS):
            raise DiagramError(f"decision {nid}: exits are exactly yes, no and unknown")
        for key in EXIT_KEYS:
            _check_exit(nid, key, exits[key], tkind, walked)
    elif kind == "step":
        if not isinstance(node["text"], str) or not node["text"]:
            raise DiagramError(f"step {nid}: text is a sentence")
        if "marks" in node and not (isinstance(node["marks"], list) and all(isinstance(m, str) for m in node["marks"])):
            raise DiagramError(f"step {nid}: marks are a list of names")
        if "set_fact" in node:
            sf = node["set_fact"]
            if not (isinstance(sf, dict) and set(sf) == {"fact", "value"} and sf["fact"] in _schema_facts()
                    and isinstance(sf["value"], bool)):
                raise DiagramError(f"step {nid}: set_fact is {{\"fact\": <schema fact>, \"value\": <boolean>}}")
    elif kind == "call":
        if node["page"] not in page_ids or node["page"] == OVERVIEW:
            raise DiagramError(f"call {nid}: page {node['page']!r} is not a page other than the overview")
    elif kind == "outcome":
        levels = OUTCOME_LEVELS if walked else ELICITATION_RESULTS
        if node["level"] not in levels:
            raise DiagramError(f"outcome {nid}: level {node['level']!r} is not one of {levels}")
        if "to" in node and walked:
            raise DiagramError(f"outcome {nid}: an outcome of a walked page ends the walk and has no target")
        if walked and not node["provisions"] and not (isinstance(node.get("no_provision"), str) and node["no_provision"]):
            raise DiagramError(f"outcome {nid}: an outcome with no provision says why (no_provision)")
        if "no_provision" in node and node["provisions"]:
            raise DiagramError(f"outcome {nid}: no_provision is only for an outcome with no provision")
        if not isinstance(node["provisions"], list) or not all(isinstance(p, str) for p in node["provisions"]):
            raise DiagramError(f"outcome {nid}: provisions are a list of Layer 1 node ids")


def _marks_set(node: dict[str, Any]) -> list[str]:
    if node["kind"] == "step":
        return list(node.get("marks", []))
    if node["kind"] == "decision":
        return [m for ex in node["exits"].values() if isinstance(ex, dict) for m in ex.get("marks", [])]
    return []


def _sections(nodes: list[dict[str, Any]], origins: list[tuple[str, int] | None]) -> list[list[list[str]]]:
    """The page's nodes as written: a section per node written as it is and
    per top-level for_each, each section a list of units (one per row of
    the for_each; a node written as it is is one unit). The renderer splits a
    long page between sections, or between units of a long section."""
    sections: list[list[list[str]]] = []
    last: tuple[str, int] | None = None
    for node, origin in zip(nodes, origins, strict=True):
        if origin is None:
            sections.append([[node["id"]]])
        elif last is not None and origin[0] == last[0]:
            if origin[1] == last[1]:
                sections[-1][-1].append(node["id"])
            else:
                sections[-1].append([node["id"]])
        else:
            sections.append([[node["id"]]])
        last = origin
    return sections


def load(path: Path = SOURCE_PATH) -> dict[str, Any]:
    """Read the source, expand every for_each node, validate, and return the graph.

    The graph is the source with each page's nodes expanded, plus "nodes"
    (node id to node) and "page_of" (node id to page id). Each page also
    carries "walked" (false for a page walk() does not follow), "sections"
    (see _sections) and "rows_used" (per table, the indexes of the rows its
    for_each nodes read). Raises DiagramError naming the node that breaks a
    rule.
    """
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    for key in ("version", "date", "legend", "answers", "tables", "pages"):
        if key not in raw:
            raise DiagramError(f"the source has no {key!r}")
    tables = raw["tables"]
    if not isinstance(tables, dict):
        raise DiagramError("tables is an object of lists of rows")
    raw_pages = raw["pages"]
    page_ids = [p.get("id") for p in raw_pages]
    if len(set(page_ids)) != len(page_ids) or OVERVIEW not in page_ids:
        raise DiagramError(f"page ids are unique and one is {OVERVIEW!r}: {page_ids}")
    pages: list[dict[str, Any]] = []
    nodes: dict[str, dict[str, Any]] = {}
    page_of: dict[str, str] = {}
    for raw_page in raw_pages:
        required, optional = PAGE_FIELDS
        if not required <= set(raw_page) <= required | optional:
            raise DiagramError(f"page {raw_page.get('id')}: fields are id, title, start, nodes (+ walked)")
        walked = raw_page.get("walked", True)
        if walked is not True and not (walked is False and raw_page["id"] != OVERVIEW):
            raise DiagramError(f"page {raw_page['id']}: walked is false or absent, and the overview is walked")
        rows_used: dict[str, set[int]] = {}
        expanded, aliases, origins = _expand(raw_page["nodes"], tables, raw_page["id"], rows_used)
        resolved = []
        for node in expanded:
            node = dict(node)
            if node.get("kind") == "decision" and isinstance(node.get("exits"), dict):
                node["exits"] = {
                    k: ({**ex, "to": _resolve(ex.get("to"), aliases)} if isinstance(ex, dict) else ex)
                    for k, ex in node["exits"].items()
                }
            elif "to" in node:
                node["to"] = _resolve(node["to"], aliases)
            _check_node(node, set(page_ids), walked)
            if node["id"] in nodes:
                raise DiagramError(f"node {node['id']}: the id is used twice")
            nodes[node["id"]] = node
            page_of[node["id"]] = raw_page["id"]
            resolved.append(node)
        page = {
            **raw_page,
            "walked": walked,
            "start": _resolve(raw_page["start"], aliases),
            "nodes": resolved,
            "sections": _sections(resolved, origins),
            "rows_used": {name: sorted(rows) for name, rows in rows_used.items()},
        }
        pages.append(page)
    returns: dict[str, bool] = {p["id"]: False for p in pages}
    for page in pages:
        ids = {n["id"] for n in page["nodes"]}
        if page["start"] not in ids:
            raise DiagramError(f"page {page['id']}: start {page['start']!r} is not a node of the page")
        for node in page["nodes"]:
            for target in _targets(node):
                if target == RETURN:
                    if page["id"] == OVERVIEW:
                        raise DiagramError(f"node {node['id']}: the overview has no caller to return to")
                    returns[page["id"]] = True
                elif target is None and node["kind"] == "call":
                    continue
                elif target not in ids:
                    raise DiagramError(f"node {node['id']}: target {target!r} is not a node of page {page['id']}")
        # Every node of the page is reached from its start.
        seen, todo = set(), [page["start"]]
        while todo:
            nid = todo.pop()
            if nid in seen or nid not in ids:
                continue
            seen.add(nid)
            todo.extend(t for t in _targets(nodes[nid]) if isinstance(t, str))
        unreached = sorted(ids - seen)
        if unreached:
            raise DiagramError(f"page {page['id']}: nodes not reached from the start: {unreached}")
    for node in nodes.values():
        if node["kind"] == "call":
            if node["to"] is None and returns[node["page"]]:
                raise DiagramError(f"call {node['id']}: page {node['page']} returns, so the call needs a target")
            if node["to"] is not None and not returns[node["page"]]:
                raise DiagramError(f"call {node['id']}: page {node['page']} never returns, so the call has no target")
    # Every page is reached from the overview.
    called = {OVERVIEW}
    todo = [OVERVIEW]
    while todo:
        pid = todo.pop()
        for node in next(p for p in pages if p["id"] == pid)["nodes"]:
            if node["kind"] == "call" and node["page"] not in called:
                called.add(node["page"])
                todo.append(node["page"])
    unreached_pages = sorted(set(page_ids) - called)
    if unreached_pages:
        raise DiagramError(f"pages not reached from the overview: {unreached_pages}")
    # Every mark a decision reads is set somewhere; every test kind is in the legend.
    set_marks = {m for node in nodes.values() for m in _marks_set(node)}
    legend_kinds = {entry.get("kind") for entry in raw["legend"] if isinstance(entry, dict)}
    for node in nodes.values():
        if node["kind"] != "decision":
            continue
        tkind = test_kind(node["test"])
        if tkind == "mark" and node["test"]["mark"] not in set_marks:
            raise DiagramError(f"decision {node['id']}: mark {node['test']['mark']} is set by no node")
        if tkind not in legend_kinds:
            raise DiagramError(f"decision {node['id']}: test kind {tkind} is not explained in the legend")
    answers = raw["answers"]
    for key in ("review_marks", "unacceptable_risk_open_mark", "candidate_true_mark", "candidate_unknown_mark"):
        if key not in answers:
            raise DiagramError(f"answers has no {key!r}")
    return {**raw, "pages": pages, "nodes": nodes, "page_of": page_of}


# ---------------------------------------------------------------- walker


def _answer(test: dict[str, Any], features: Any, facts: dict[str, Any], marks: set[str]) -> str:
    kind = test_kind(test)
    if kind == "schema_valid":
        return "yes" if _features_validator().is_valid(features) else "no"
    if kind == "mark":
        return "yes" if test["mark"] in marks else "no"
    if kind == "domain":
        domain = features.get("domain") if isinstance(features, dict) else None
        if domain is None:
            return "unknown"
        return "yes" if domain == test["domain"] else "no"
    if kind in ("fact", "fact_is"):
        name = test["fact"]
        if name not in facts:
            return "unknown"
        value = facts[name]
        if not isinstance(value, bool):
            raise DiagramError(f"fact {name} is {value!r}, read only after the schema check")
        wanted = test.get("is", True)
        return "yes" if value is wanted else "no"
    raise DiagramError(f"unknown test {test!r}")


def walk(graph: dict[str, Any], features: dict[str, Any], dump: dict[str, Any] | None = None) -> dict[str, Any]:
    """Follow the graph from the overview for one features object.

    Returns {"level", "review", "unacceptable_risk",
    "article_6_3_exception_candidate", "causes", "path", "exits"}: level is
    the outcome's level (None for a refused input); the other three are read
    from the outcome and the marks set on the way, by the rules of the
    source's "answers"; causes is the review marks set on the way, in the
    order of answers.review_marks (empty for a refused input); path is the
    node ids in order and exits the [decision id, exit taken] pairs in order. dump is not read: the
    signature matches classify_ai_system's.

    A step with set_fact changes the facts the later diamonds read, one row
    of the corrected facts after the other, while apply_entailments reads
    the input flags for every row. The two are the same while no wider fact
    of FACT_ENTAILMENTS is the narrower fact of another row, as in the
    table's four rows today; a chained row would make them differ, and the
    agreement test would show it.
    """
    del dump
    nodes = graph["nodes"]
    starts = {p["id"]: p["start"] for p in graph["pages"]}
    not_walked = {p["id"] for p in graph["pages"] if not p["walked"]}
    given = features.get("flags") if isinstance(features, dict) else None
    facts: dict[str, Any] = dict(given) if isinstance(given, dict) else {}
    marks: set[str] = set()
    path: list[str] = []
    exits: list[list[str]] = []
    stack: list[Any] = []
    current: Any = starts[OVERVIEW]
    for _ in range(MAX_STEPS):
        if current == RETURN:
            if not stack:
                raise DiagramError(f"return with no caller after {path[-1] if path else 'the start'}")
            current = stack.pop()
            continue
        node = nodes[current]
        path.append(current)
        kind = node["kind"]
        if kind == "decision":
            key = _answer(node["test"], features, facts, marks)
            exits.append([current, key])
            ex = node["exits"][key]
            if ex is None:
                raise DiagramError(f"decision {current}: the walk took a null exit")
            marks.update(ex["marks"])
            current = ex["to"]
        elif kind == "step":
            marks.update(node.get("marks", []))
            if "set_fact" in node:
                facts[node["set_fact"]["fact"]] = node["set_fact"]["value"]
            current = node["to"]
        elif kind == "call" and node["page"] in not_walked:
            # The elicitation page comes before the classifier and is not
            # walked: its decisions are held to the elicitor by their cases.
            current = node["to"]
        elif kind == "call":
            stack.append(node["to"])
            current = starts[node["page"]]
        else:
            return {**_result(graph["answers"], node, marks, path), "exits": exits}
    raise DiagramError(f"the walk did not reach an outcome in {MAX_STEPS} steps")


def _result(answers: dict[str, Any], outcome: dict[str, Any], marks: set[str], path: list[str]) -> dict[str, Any]:
    level = outcome["level"]
    causes = [m for m in answers["review_marks"] if m in marks]
    if level == "refused":
        return {"level": None, "review": False, "unacceptable_risk": None,
                "article_6_3_exception_candidate": False, "causes": [], "path": path}
    review = level == "undetermined" or any(m in marks for m in answers["review_marks"])
    if level == "unacceptable_risk":
        unacceptable: bool | None = True
    else:
        unacceptable = None if answers["unacceptable_risk_open_mark"] in marks else False
    if answers["candidate_true_mark"] in marks:
        candidate: bool | None = True
    elif answers["candidate_unknown_mark"] in marks:
        candidate = None
    else:
        candidate = False
    return {"level": level, "review": review, "unacceptable_risk": unacceptable,
            "article_6_3_exception_candidate": candidate, "causes": causes, "path": path}


# ---------------------------------------------------------------- rendering
#
# The source is drawn twice: one Markdown page with a Mermaid block per page
# of the source (GitHub draws Mermaid), and one DOT file per page, from which
# Graphviz makes an SVG. Both are deterministic: no timestamp, no randomness;
# the date printed is the source's date. The .md and .dot files are compared
# byte for byte by --check and by the tests; the SVG bytes depend on the
# Graphviz version, so the SVG is only parsed.

MARKDOWN_PATH = ROOT / "docs" / "diagrams" / "classifier_decision.md"
PAGES_DIR = ROOT / "docs" / "diagrams" / "classifier_decision"
# A Mermaid block with more nodes than this is split (a phone shows about 40).
MAX_BLOCK_NODES = 40
# The longest text drawn in a node, before the level, provisions and marks
# the renderer adds; a longer full text needs a label.
MAX_LABEL_CHARS = 100
# A file name in a drawn text: a reader who is not a programmer reads what a
# node does; the file it is written in is shown in the table of full texts.
FILE_NAME_RE = re.compile(r"\b[\w.-]+\.(?:py|md|json)\b")
WRAP = {"decision": 26, "edge": 28, "other": 34}
# Mermaid wraps a label wider than about 200 pixels on its own as well, so its
# lines are kept under that width and its breaks are the only ones.
MERMAID_WRAP = 24
RETURN_TEXT = "back to the caller"
# The characters Mermaid would read as syntax inside a quoted label, and the
# entity each one is written as.
MERMAID_ESCAPES = {"#": "#35;", '"': "#quot;", "<": "#lt;", ">": "#gt;", "`": "#96;", "|": "#124;"}
MERMAID_BREAK = "<br/>"
LEVEL_NAMES = {"refused": "refused (rejected_as_unsupported)"}
NUMBER_WORDS = {"1": "first", "2": "second", "3": "third", "4": "fourth"}


def provision_label(node_id: str) -> str:
    """A Layer 1 node id as the Act cites it: eu-ai-act:article-5:paragraph-1:point-a
    is Article 5(1)(a), eu-ai-act:annex-iii:point-1:a is Annex III point 1(a),
    eu-ai-act:article-3:paragraph-1:point-46 is Article 3(46). An id of another
    form is returned as it is (the tests require every provision drawn to have
    a form)."""
    parts = node_id.split(":")
    if len(parts) < 2 or parts[0] != "eu-ai-act":
        return node_id
    head, *rest = parts[1:]
    kind, _, number = head.partition("-")
    if kind == "annex" and number:
        text = f"Annex {number.upper()}"
        if rest:
            point = rest[0].removeprefix("point-")
            if rest[0] == point:
                return node_id
            text += f" point {point}" + "".join(f"({r})" for r in rest[1:])
        return text
    if kind != "article" or not number:
        return node_id
    text = f"Article {number}"
    for part in rest:
        name, _, value = part.partition("-")
        if name == "paragraph" and number == "3" and value == "1":
            continue  # Article 3 has one paragraph; the Act cites its points as Article 3(46)
        if name in ("paragraph", "point"):
            text += f"({value})"
        elif name == "subparagraph":
            text += f", {NUMBER_WORDS.get(value, value)} subparagraph"
        else:
            return node_id
    return text


def full_text(graph: dict[str, Any], node: dict[str, Any]) -> str:
    """The node's full text: the question, the text, or the called page's title."""
    if node["kind"] == "decision":
        return node["question"]
    if node["kind"] == "call":
        return next(p["title"] for p in graph["pages"] if p["id"] == node["page"])
    return node["text"]


def drawn_text(graph: dict[str, Any], node: dict[str, Any]) -> str:
    """The text drawn in the node: its label, or else its full text."""
    return node.get("label") or full_text(graph, node)


def _node_lines(graph: dict[str, Any], node: dict[str, Any]) -> list[str]:
    """The lines drawn in a node, before wrapping."""
    kind = node["kind"]
    lines = [drawn_text(graph, node)]
    if kind == "outcome" and node["level"] in OUTCOME_LEVELS:
        lines.insert(0, LEVEL_NAMES.get(node["level"], node["level"]))
    if kind in ("decision", "outcome") and node["provisions"]:
        lines.append(", ".join(provision_label(p) for p in node["provisions"]))
    if kind == "outcome" and "no_provision" in node:
        lines.append(f"no provision: {node['no_provision']}")
    if kind == "step" and node.get("marks"):
        lines.append("marks " + ", ".join(node["marks"]))
    if kind == "call" and node["to"] is None:
        lines.append("(does not return)")
    return lines


def _wrap(lines: list[str], width: int) -> list[str]:
    out: list[str] = []
    for line in lines:
        out.extend(textwrap.wrap(line, width, break_long_words=False, break_on_hyphens=False) or [""])
    return out


IMPOSSIBLE_TEXT = "(cannot be taken)"


def _edge_label(key: str, ex: dict[str, Any]) -> str:
    marks = ex.get("marks", [])
    label = f"{key}, marks {', '.join(marks)}" if marks else key
    return f"{label} {IMPOSSIBLE_TEXT}" if "impossible" in ex else label


def _edges(node: dict[str, Any]) -> list[tuple[str | None, Any, dict[str, Any] | None]]:
    """(exit key or None, target, exit) for each edge leaving the node."""
    if node["kind"] == "decision":
        return [(key, ex["to"], ex) for key, ex in node["exits"].items() if ex is not None]
    if node["kind"] == "call" and node["to"] is None:
        return []
    if node["kind"] in ("step", "call") or "to" in node:
        return [(None, node["to"], None)]
    return []


def page_blocks(page: dict[str, Any]) -> list[list[str]]:
    """The page's node ids in Mermaid blocks of at most MAX_BLOCK_NODES drawn nodes.

    A node counts once, and once more when it goes back to the caller (its
    oval is drawn beside it). Sections are packed in order while they fit; a
    section longer than the limit starts its own blocks and is cut between
    its rows, in as few blocks of about equal size as the limit allows.
    Every node keeps its own shape in exactly one block."""
    weight = {
        node["id"]: 1 + any(target == RETURN for _key, target, _ex in _edges(node)) for node in page["nodes"]
    }

    def size(ids: list[str]) -> int:
        return sum(weight[nid] for nid in ids)

    sections = [[list(unit) for unit in sec] for sec in page["sections"]]
    every = [nid for sec in sections for unit in sec for nid in unit]
    if size(every) <= MAX_BLOCK_NODES:
        return [every]
    blocks: list[list[str]] = [[]]
    for sec in sections:
        ids = [nid for unit in sec for nid in unit]
        if size(blocks[-1]) + size(ids) <= MAX_BLOCK_NODES:
            blocks[-1].extend(ids)
            continue
        if size(ids) <= MAX_BLOCK_NODES:
            blocks.append(ids)
            continue
        parts = -(-size(ids) // MAX_BLOCK_NODES)
        target = -(-size(ids) // parts)
        if blocks[-1]:
            blocks.append([])
        for unit in sec:
            if blocks[-1] and (size(blocks[-1]) >= target or size(blocks[-1]) + size(unit) > MAX_BLOCK_NODES):
                blocks.append([])
            blocks[-1].extend(unit)
    return [b for b in blocks if b]


def _mermaid_text(lines: list[str]) -> str:
    escaped = ["".join(MERMAID_ESCAPES.get(c, c) for c in line) for line in lines]
    return MERMAID_BREAK.join(escaped)


def _mermaid_shape(kind: str, text: str) -> str:
    return {
        "decision": '{"%s"}',
        "step": '["%s"]',
        "call": '[["%s"]]',
        "outcome": '("%s")',
        "return": '(["%s"])',
        "connector": '>"%s"]',
    }[kind] % text


def render_mermaid(graph: dict[str, Any], page: dict[str, Any]) -> list[str]:
    """One Mermaid flowchart per block of the page (see page_blocks)."""
    nodes = graph["nodes"]
    blocks = page_blocks(page)
    block_of = {nid: i for i, block in enumerate(blocks) for nid in block}
    entered_from: dict[str, list[str]] = {}
    for node in page["nodes"]:
        for _key, target, _ex in _edges(node):
            entered_from.setdefault(target, []).append(node["id"])
    out = []
    for i, block in enumerate(blocks):
        lines = ["flowchart TD"]
        edges: list[str] = []
        extra: list[str] = []
        seen_extra: set[str] = set()
        # A node entered from another block gets a connector naming that block.
        for nid in block:
            for j in sorted({block_of[src] for src in entered_from.get(nid, ()) if block_of[src] != i}):
                cid = f"from_{j + 1}_{nid}"
                extra.append(f"    {cid}{_mermaid_shape('connector', f'from part {j + 1}')}")
                edges.append(f"    {cid} --> {nid}")
        for nid in block:
            node = nodes[nid]
            text = _mermaid_text(_wrap(_node_lines(graph, node), MERMAID_WRAP))
            lines.append(f"    {nid}{_mermaid_shape(node['kind'], text)}")
            for key, target, ex in _edges(node):
                if target == RETURN:
                    target_id = f"back_{nid}"
                    if target_id not in seen_extra:
                        seen_extra.add(target_id)
                        extra.append(f"    {target_id}{_mermaid_shape('return', RETURN_TEXT)}")
                elif block_of[target] != i:
                    target_id = f"to_{block_of[target] + 1}_{target}"
                    if target_id not in seen_extra:
                        seen_extra.add(target_id)
                        extra.append(f"    {target_id}{_mermaid_shape('connector', f'continues in part {block_of[target] + 1}')}")
                else:
                    target_id = target
                if key is None:
                    edges.append(f"    {nid} --> {target_id}")
                else:
                    label = _mermaid_text(_wrap([_edge_label(key, ex)], MERMAID_WRAP))
                    arrow = "-.->" if "impossible" in ex else "-->"
                    edges.append(f'    {nid} {arrow}|"{label}"| {target_id}')
        out.append("\n".join([*lines, *extra, *edges]) + "\n")
    return out


def _dot_text(lines: list[str]) -> str:
    return "\\n".join(line.replace("\\", "\\\\").replace('"', '\\"') for line in lines)


DOT_SHAPES = {
    "decision": 'shape=diamond, style=filled, fillcolor="#fff4d6"',
    "step": 'shape=box, style=filled, fillcolor="#eef2f7"',
    "call": 'shape=box, peripheries=2, style=filled, fillcolor="#e3ecfa"',
    "outcome": 'shape=box, style="rounded,filled", fillcolor="#e2f2e4"',
    "return": 'shape=oval, style=filled, fillcolor="#f2f2f2", fontsize=9',
}


def render_dot(graph: dict[str, Any], page_id: str) -> str:
    """The page as one DOT graph: diamonds, boxes, rounded boxes for the
    outcomes, double boxes for the calls, an oval where the page returns;
    every exit an edge labelled yes, no or unknown with its marks."""
    page = next(p for p in graph["pages"] if p["id"] == page_id)
    nodes = graph["nodes"]
    out = [
        f'digraph "{page_id}" {{',
        f'  graph [rankdir=TB, nodesep=0.25, ranksep=0.3, fontname="Helvetica", fontsize=14, labelloc=t, '
        f'label="{_dot_text([page["title"]])}"];',
        '  node [fontname="Helvetica", fontsize=10, margin="0.08,0.04"];',
        '  edge [fontname="Helvetica", fontsize=9];',
    ]
    # The first node of each row of a repeated section is kept in one column
    # (a group, and a heavy edge from one row to the next), so a long chain
    # runs down the page instead of across it.
    group: dict[str, str] = {}
    edges = []
    for number, section in enumerate(page["sections"]):
        if len(section) > 1:
            group.update({unit[0]: f"s{number}" for unit in section})
            # An invisible edge puts each row under the one before it, so
            # the rows of a long section stack rather than run side by side.
            edges.extend(
                f'  "{unit[-1]}" -> "{after[0]}" [style=invis];'
                for unit, after in zip(section, section[1:])
                if len(unit) > 1
            )
    for node in page["nodes"]:
        nid = node["id"]
        width = WRAP["decision"] if node["kind"] == "decision" else WRAP["other"]
        text = _dot_text(_wrap(_node_lines(graph, node), width))
        in_group = f', group="{group[nid]}"' if nid in group else ""
        out.append(f'  "{nid}" [id="{nid}", {DOT_SHAPES[node["kind"]]}{in_group}, label="{text}"];')
        returns = False
        for key, target, ex in _edges(node):
            target_id = f"back_{nid}" if target == RETURN else target
            returns = returns or target == RETURN
            attrs = []
            if key is not None:
                attrs.append(f'label="{_dot_text(_wrap([_edge_label(key, ex)], WRAP["edge"]))}"')
                if "impossible" in ex:
                    attrs.append("style=dashed")
            if nid in group and group.get(target) == group[nid]:
                attrs.append("weight=8")
            edges.append(f'  "{nid}" -> "{target_id}"' + (f" [{', '.join(attrs)}]" if attrs else "") + ";")
        if returns:
            out.append(f'  "back_{nid}" [id="back_{nid}", {DOT_SHAPES["return"]}, label="{RETURN_TEXT}"];')
    return "\n".join([*out, *edges, "}"]) + "\n"


def _md_cell(value: Any) -> str:
    if isinstance(value, list):
        value = ", ".join(_text_of(v) for v in value)
    else:
        value = _text_of(value)
    return value.replace("\\", "\\\\").replace("|", "\\|").replace("<", "&lt;").replace(">", "&gt;")


def _test_text(test: dict[str, Any]) -> str:
    kind = test_kind(test)
    if kind == "fact":
        return f"flags.{test['fact']}"
    if kind == "fact_is":
        return f"flags.{test['fact']} is {_text_of(test['is'])}"
    if kind == "mark":
        return f"mark {test['mark']}"
    if kind == "domain":
        return f"domain is {test['domain']}"
    if kind == "code":
        return f"elicitor.py, {test['code']}"
    return "system_features.schema.json"


def _rows_table(graph: dict[str, Any], name: str, indexes: list[int]) -> list[str]:
    rows = [graph["tables"][name][i] for i in indexes]
    columns: list[str] = []
    for row in rows:
        columns.extend(c for c in row if c not in columns)
    lines = [
        f"Table `{name}`, {len(rows)} rows, read in this order by the repeated nodes of this page:",
        "",
        "| " + " | ".join(columns) + " |",
        "|" + "---|" * len(columns),
    ]
    lines.extend("| " + " | ".join(_md_cell(row.get(c)) for c in columns) + " |" for row in rows)
    return [*lines, ""]


def _nodes_table(graph: dict[str, Any], page: dict[str, Any]) -> list[str]:
    lines = [
        "Full texts. The drawing shows the short label, and the provisions are Layer 1 node ids.",
        "",
        "| Node | Full text | Test | Provisions | Rule |",
        "|---|---|---|---|---|",
    ]
    for node in page["nodes"]:
        if node["kind"] == "call":
            continue
        test = _test_text(node["test"]) if node["kind"] == "decision" else ""
        lines.append(
            f"| `{node['id']}` | {_md_cell(full_text(graph, node))} | {_md_cell(test)} | "
            f"{_md_cell(node.get('provisions', []))} | {_md_cell(node.get('rule', ''))} |"
        )
    return [*lines, ""]


def _impossible_list(page: dict[str, Any]) -> list[str]:
    items = [
        f"- `{node['id']}`, {key}: {_md_cell(ex['impossible'])}"
        for node in page["nodes"]
        if node["kind"] == "decision"
        for key, ex in node["exits"].items()
        if isinstance(ex, dict) and "impossible" in ex
    ]
    if not items:
        return []
    return ["Exits that cannot be taken, with the reason:", "", *items, ""]


def _legend(graph: dict[str, Any]) -> list[str]:
    lines = [
        "## How to read it",
        "",
        "- A diamond is a decision. Each exit is an arrow labelled yes, no or unknown. An unknown exit is drawn",
        "  only where the answer can be unknown, since an absent fact is unknown and never false.",
        "- A rectangle is a step. A rounded rectangle is an outcome, which names the level as the code writes it",
        "  and the provisions. A double rectangle calls another page, which runs and returns.",
        "- An oval marks where a page returns to its caller. A flag-shaped node joins two parts of a page that",
        "  was split for size.",
        "- A dashed arrow marked \"(cannot be taken)\" is an exit that no input can take. The code has the",
        "  branch, so it is drawn, and the reason is listed under the page.",
        "- \"marks\" on an arrow or in a step names a mark set there, which a later diamond or the answer reads.",
        "  The marks named in `review_marks` are the causes of review. When one is set, the status is",
        "  requires_human_review.",
        "- Under each page, a table gives the full text, the test and the provisions of every node. A second",
        "  table gives the rows that the repeated nodes read, one copy of the node per row.",
        "",
        "What each kind of test reads:",
        "",
        "| Test | Reads | yes | no | unknown |",
        "|---|---|---|---|---|",
    ]
    for entry in graph["legend"]:
        lines.append(
            f"| {entry['kind']} | {_md_cell(entry['reads'])} | {_md_cell(entry['yes'])} | "
            f"{_md_cell(entry['no'])} | {_md_cell(entry['unknown'])} |"
        )
    lines.extend(["", "How the answer is read from the outcome and the marks:", ""])
    names = {key: graph["answers"][key] for key in ("unacceptable_risk_open_mark", "candidate_true_mark", "candidate_unknown_mark")}
    for rule in graph["answers"]["rules"]:
        for key, mark in names.items():
            rule = rule.replace(key, mark)
        lines.append(f"- {_md_cell(rule)}")
    lines.append(f"- review_marks: {', '.join(graph['answers']['review_marks'])}.")
    return [*lines, ""]


def render_markdown(graph: dict[str, Any]) -> str:
    """The whole diagram as one Markdown page with a Mermaid block per page."""
    from tere4ai.mcp_server.tools import NON_LEGAL_ADVICE_NOTICE

    lines = [
        "<!-- generated by scripts/make_classifier_decision_diagram.py from classifier_decision.json; do not edit -->",
        "# How a description becomes a risk level: the decision diagram",
        "",
        "This diagram shows how a description of an AI system becomes facts through elicit_features. It also "
        "shows how the deterministic classifier classify_ai_system reads those facts into a risk level of the "
        "EU AI Act. The diagram is generated from `docs/diagrams/classifier_decision.json` by "
        "`scripts/make_classifier_decision_diagram.py`, and the tests in "
        "`tests/unit/test_classifier_decision_diagram.py` check it against the code. On a fixed set of inputs, "
        "a walk through the classifier pages gives the level, the review, unacceptable_risk and "
        "article_6_3_exception_candidate that classify_ai_system gives. Each exit of the elicitation page is "
        "taken by a test that runs the elicitor with a mock model client. "
        f"Diagram of {graph['date']}.",
        "",
        f"> {NON_LEGAL_ADVICE_NOTICE}",
        "",
        "Each page is also drawn as SVG in `docs/diagrams/classifier_decision/` (made with Graphviz from the "
        ".dot file beside it).",
        "",
        *_legend(graph),
        "## Pages",
        "",
    ]
    for i, page in enumerate(graph["pages"], start=1):
        lines.append(f"{i}. [{page['title']}](#{_anchor(i, page)})")
    lines.append("")
    for i, page in enumerate(graph["pages"], start=1):
        lines.append(f"## {i}. {page['title']}")
        lines.append("")
        note = "" if page["walked"] else (
            " The agreement test does not walk this page. Each exit names the test case that takes it."
        )
        lines.append(
            f"Page `{page['id']}`, {len(page['nodes'])} nodes. "
            f"[SVG](classifier_decision/{page['id']}.svg).{note}"
        )
        lines.append("")
        blocks = render_mermaid(graph, page)
        for j, block in enumerate(blocks, start=1):
            if len(blocks) > 1:
                lines.extend([f"Part {j} of {len(blocks)}:", ""])
            lines.extend(["```mermaid", block.rstrip("\n"), "```", ""])
        lines.extend(_nodes_table(graph, page))
        lines.extend(_impossible_list(page))
        for name, indexes in page["rows_used"].items():
            lines.extend(_rows_table(graph, name, indexes))
    return "\n".join(lines).rstrip("\n") + "\n"


def _anchor(number: int, page: dict[str, Any]) -> str:
    """GitHub's anchor of the page's heading."""
    text = f"{number}. {page['title']}".lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def outputs(graph: dict[str, Any]) -> dict[Path, str]:
    """Every file the generator compares byte for byte: the .md and one .dot per page."""
    files = {MARKDOWN_PATH: render_markdown(graph)}
    for page in graph["pages"]:
        files[PAGES_DIR / f"{page['id']}.dot"] = render_dot(graph, page["id"])
    return files


def _relative(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def check(graph: dict[str, Any]) -> list[str]:
    """The files that differ from what the generator would write (missing
    ones included), and .dot files no page writes."""
    expected = outputs(graph)
    stale = [
        _relative(path) for path, text in expected.items()
        if not path.is_file() or path.read_text(encoding="utf-8") != text
    ]
    extra = sorted(_relative(p) for p in PAGES_DIR.glob("*.dot") if p not in expected) if PAGES_DIR.is_dir() else []
    return [*stale, *extra]


def write(graph: dict[str, Any]) -> list[Path]:
    """Write the .md and the .dot files, and the SVG files when dot is on PATH."""
    PAGES_DIR.mkdir(parents=True, exist_ok=True)
    written = []
    for path, text in outputs(graph).items():
        path.write_text(text, encoding="utf-8")
        written.append(path)
    dot = shutil.which("dot")
    if dot is not None:
        for page in graph["pages"]:
            source = PAGES_DIR / f"{page['id']}.dot"
            target = PAGES_DIR / f"{page['id']}.svg"
            subprocess.run([dot, "-Tsvg", str(source), "-o", str(target)], check=True)
            written.append(target)
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="The decision diagram of elicit_features and classify_ai_system (B195)")
    parser.add_argument("--walk", type=Path, metavar="FEATURES.json", help="walk the graph for one features object")
    parser.add_argument("--check", action="store_true", help="write nothing; exit 1 naming each .md or .dot file that differs")
    parser.add_argument("--source", type=Path, default=SOURCE_PATH, help="the diagram's source file")
    args = parser.parse_args(argv)
    graph = load(args.source)
    if args.walk is not None:
        features = json.loads(args.walk.read_text(encoding="utf-8"))
        result = walk(graph, features, None)
        for node_id in result["path"]:
            print(node_id)
        print(json.dumps({k: v for k, v in result.items() if k not in ("path", "exits")}, sort_keys=True))
        return 0
    print(f"{args.source.name}: valid, {len(graph['pages'])} pages, {len(graph['nodes'])} nodes")
    if args.check:
        differ = check(graph)
        for name in differ:
            print(f"differs from the generator: {name}")
        return 1 if differ else 0
    for path in write(graph):
        print(f"wrote {_relative(path)}")
    if shutil.which("dot") is None:
        print("dot is not on PATH: no SVG written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
