"""The decision diagram of classify_ai_system: its loader, its validator and its walker (B195).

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
import sys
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
TEST_KINDS = ("fact", "fact_is", "mark", "domain", "schema_valid")
# The test kinds whose answer cannot be unknown: their unknown exit is null.
TWO_VALUED_TESTS = ("mark", "schema_valid")
NODE_FIELDS: dict[str, tuple[set[str], set[str]]] = {
    # kind: (required fields, optional fields)
    "decision": ({"kind", "id", "question", "test", "provisions", "exits"}, {"rule"}),
    "step": ({"kind", "id", "text", "to"}, {"marks", "set_fact"}),
    "call": ({"kind", "id", "page", "to"}, set()),
    "outcome": ({"kind", "id", "level", "text", "provisions"}, set()),
}
FOR_EACH_FIELDS = ({"kind", "id", "table", "nodes", "to"}, {"where"})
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


def _expand(nodes: list[Any], tables: dict[str, Any], page: str) -> tuple[list[dict[str, Any]], dict[str, str]]:
    out: list[dict[str, Any]] = []
    aliases: dict[str, str] = {}
    for node in nodes:
        if not isinstance(node, dict):
            raise DiagramError(f"page {page}: a node is not an object: {node!r}")
        if node.get("kind") != "for_each":
            out.append(node)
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
        rows = [row for row in table if all(row.get(k) == v for k, v in where.items())]
        if not rows:
            raise DiagramError(f"for_each {fid}: no row of {node['table']} matches {where}")
        copies: list[list[dict[str, Any]]] = []
        for row in rows:
            template = node["nodes"]
            if isinstance(template, dict):
                if row.get("template") not in template:
                    raise DiagramError(f"for_each {fid}: no template for row {row}")
                template = template[row["template"]]
            if not isinstance(template, list) or not template:
                raise DiagramError(f"for_each {fid}: the template is not a list of nodes")
            copies.append([_fill(n, row) for n in template])
        entries = [copy[0].get("id") for copy in copies]
        for i, copy in enumerate(copies):
            target = entries[i + 1] if i + 1 < len(copies) else node["to"]
            sub_nodes, sub_aliases = _expand([_with_next(n, target) for n in copy], tables, page)
            out.extend(sub_nodes)
            aliases.update(sub_aliases)
        aliases[fid] = entries[0]
    return out, aliases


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
    if node["kind"] in ("step", "call"):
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
    return None


def _check_exit(nid: str, key: str, ex: Any, kind: str) -> None:
    if ex is None:
        if key == "unknown" and kind in TWO_VALUED_TESTS:
            return
        raise DiagramError(f"decision {nid}: exit {key} is null, but its test can answer {key}")
    if key == "unknown" and kind in TWO_VALUED_TESTS:
        raise DiagramError(f"decision {nid}: a {kind} test cannot be unknown, so its unknown exit is null")
    if not isinstance(ex, dict) or set(ex) != {"to", "marks"}:
        raise DiagramError(f"decision {nid}: exit {key} is not {{\"to\", \"marks\"}}")
    if not isinstance(ex["marks"], list) or not all(isinstance(m, str) for m in ex["marks"]):
        raise DiagramError(f"decision {nid}: exit {key} marks are not a list of names")


def _check_node(node: dict[str, Any], page_ids: set[str]) -> None:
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
    if kind == "decision":
        if not isinstance(node["question"], str) or not node["question"].endswith("?"):
            raise DiagramError(f"decision {nid}: the question is a sentence ending with '?'")
        tkind = test_kind(node["test"])
        if tkind is None:
            raise DiagramError(f"decision {nid}: unknown test {node['test']!r}")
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
            _check_exit(nid, key, exits[key], tkind)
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
        if node["level"] not in OUTCOME_LEVELS:
            raise DiagramError(f"outcome {nid}: level {node['level']!r} is not one of {OUTCOME_LEVELS}")
        if not isinstance(node["provisions"], list) or not all(isinstance(p, str) for p in node["provisions"]):
            raise DiagramError(f"outcome {nid}: provisions are a list of Layer 1 node ids")


def _marks_set(node: dict[str, Any]) -> list[str]:
    if node["kind"] == "step":
        return list(node.get("marks", []))
    if node["kind"] == "decision":
        return [m for ex in node["exits"].values() if isinstance(ex, dict) for m in ex["marks"]]
    return []


def load(path: Path = SOURCE_PATH) -> dict[str, Any]:
    """Read the source, expand every for_each node, validate, and return the graph.

    The graph is the source with each page's nodes expanded, plus "nodes"
    (node id to node) and "page_of" (node id to page id). Raises DiagramError
    naming the node that breaks a rule.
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
        if set(raw_page) != {"id", "title", "start", "nodes"}:
            raise DiagramError(f"page {raw_page.get('id')}: fields are id, title, start, nodes")
        expanded, aliases = _expand(raw_page["nodes"], tables, raw_page["id"])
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
            _check_node(node, set(page_ids))
            if node["id"] in nodes:
                raise DiagramError(f"node {node['id']}: the id is used twice")
            nodes[node["id"]] = node
            page_of[node["id"]] = raw_page["id"]
            resolved.append(node)
        page = {**raw_page, "start": _resolve(raw_page["start"], aliases), "nodes": resolved}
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
    "article_6_3_exception_candidate", "path", "exits"}: level is the
    outcome's level (None for a refused input); the other three are read
    from the outcome and the marks set on the way, by the rules of the
    source's "answers"; path is the node ids in order and exits the
    [decision id, exit taken] pairs in order. dump is not read: the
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
        elif kind == "call":
            stack.append(node["to"])
            current = starts[node["page"]]
        else:
            return {**_result(graph["answers"], node, marks, path), "exits": exits}
    raise DiagramError(f"the walk did not reach an outcome in {MAX_STEPS} steps")


def _result(answers: dict[str, Any], outcome: dict[str, Any], marks: set[str], path: list[str]) -> dict[str, Any]:
    level = outcome["level"]
    if level == "refused":
        return {"level": None, "review": False, "unacceptable_risk": None,
                "article_6_3_exception_candidate": False, "path": path}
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
            "article_6_3_exception_candidate": candidate, "path": path}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="The decision diagram of classify_ai_system (B195)")
    parser.add_argument("--walk", type=Path, metavar="FEATURES.json", help="walk the graph for one features object")
    parser.add_argument("--source", type=Path, default=SOURCE_PATH, help="the diagram's source file")
    args = parser.parse_args(argv)
    graph = load(args.source)
    if args.walk is None:
        print(f"{args.source.name}: valid, {len(graph['pages'])} pages, {len(graph['nodes'])} nodes")
        return 0
    features = json.loads(args.walk.read_text(encoding="utf-8"))
    result = walk(graph, features, None)
    for node_id in result["path"]:
        print(node_id)
    print(json.dumps({k: v for k, v in result.items() if k not in ("path", "exits")}, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
