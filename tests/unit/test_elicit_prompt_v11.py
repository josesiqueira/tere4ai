"""Prompt v11 of elicit_features, B187's prompt of record (B187 Task 1, DEC-34).

Fix round 2 (2026-12-01, the final review and Jose's "You decide"): v11
differs from v10 in two places, the passage below and the closing example,
which also answers generates_synthetic_content true for the chatbot.

In the section "### Article 50 transparency facts", a passage after the paragraph that ends "each is answered with the
exceptions its subparagraph states." and before the line
"- Facts: flags.interacts_with_natural_persons" states how the Commission's
guidelines on Article 50 (C(2026) 7702 final, ADD-171, non-binding) read the
two facts interacts_with_natural_persons and generates_synthetic_content.
The schema descriptions of the two facts gain
one sentence each. v10 stays byte for byte as the prompt of B185's record.
B191 Task 1 (DEC-35): v12 is the prompt of record; v11 is kept byte for byte
as the prompt of B187's record, its sha256 held in test_elicit_prompt_v12.py,
and the tests below that run the elicitor name v11.
Offline only: the repository's dump, FakeClient replies, no model and no
network.

@implements: DEC-34
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import pytest
from tests.unit.test_elicit_prompt_v9 import SCHEMA_QUOTE_EXCEPTIONS, _schema_quote_gaps
from tests.unit.test_elicit_prompt_v10 import _misplaced_quotations

from tere4ai.elicit_features import elicit
from tere4ai.elicit_features.elicitor import DEFAULT_PROMPT_VERSION, SNAPSHOTS_DIR, render_prompt
from tere4ai.elicit_features.provisions import PLACEHOLDER_RE, fact_provisions, render_template
from tere4ai.extract_norms.model_clients import FakeClient

ROOT = Path(__file__).resolve().parents[2]
PROMPTS = ROOT / "prompts" / "elicit_features"
V11_PATH = PROMPTS / "v11.md"
V11 = V11_PATH.read_text(encoding="utf-8") if V11_PATH.is_file() else ""
V10 = (PROMPTS / "v10.md").read_text(encoding="utf-8")
SCHEMA = json.loads((ROOT / "schema" / "json_schemas" / "system_features.schema.json").read_text(encoding="utf-8"))
SCHEMA_FLAGS = list(SCHEMA["properties"]["flags"]["properties"])
DUMP_PATH = ROOT / "data" / "graph_dumps" / "layer1.json"

# B187 Task 1: v11 is the prompt of record; v10 is kept byte for byte as the
# prompt of B185's record (the sha256 of the file at 0ff0613).
V10_SHA256 = "51093c53d7a5766b3b872f02c9667f7ecc6dac7134e699aa12de13e753e79836"

SECTION_HEADING = "### Article 50 transparency facts"
NEXT_HEADING = "### Article 50(4)"
PARAGRAPH_END = "is answered with the exceptions its subparagraph states.\n\n"
FIRST_FACTS_LINE = "- Facts: flags.interacts_with_natural_persons"

# The passage of the plan, section 4, word for word (B187 plan, thesis
# sdd/2026-12-01-B187-article-50-reading/plan.md).
PASSAGE = """\
The two facts are read as the Commission's guidelines on Article 50 read
them (Communication C(2026) 7702 final; non-binding by their own point 5).
The cases the guidelines place outside a paragraph's scope, listed below
under False, are not the paragraph's exceptions: answer them false.

interacts_with_natural_persons. The guidelines' words: "Interaction entails
the capability of a bidirectional exchange of information or actions between
natural persons and the AI system with a genuine conversational or
responsive character." A person gives the system input (text, voice, an
action) and the system responds to that person with output that fits the
input. The interaction does not have to be started by the person. One
exchange is enough, the guidelines' words: "The interaction may
be a one-time exchange (e.g. single prompt followed with a single reply)".
The interaction is direct: a person who receives the system's output only
through another person (a customer service agent who writes to customers
with the help of an assistance tool) does not interact with the system.
- True, the guidelines' examples: voice assistants; chatbots and
  conversational agents; an AI hotline; (humanoid) robots and cobots; AI
  companions and avatars; AI bots on social networks; coding agents and
  other AI agents capable of directly interacting with natural persons.
- False, the guidelines' examples: recommender systems; spam filters;
  automated translation or transcription tools; search and retrieval of
  information without generating or modifying content; text and code
  auto-completion; authentication and biometric recognition systems; backend
  decision-support systems where the user only sees the output without the
  possibility of direct interaction with the system; predictive maintenance
  and optimisation systems in factories; AI-assisted product visualisation
  (virtual try-on, room staging); single-turn route-planning tools;
  industrial robots that operate in a closed setting; systems that only
  passively collect data.
- Where the description shows a user who only sees the system's output,
  without the possibility of direct interaction with the system, the fact is
  false. Where the description does not say how a person uses the system, or
  does not show whether the person exchanges with it or only receives its
  output, omit the fact.

generates_synthetic_content. True for a system that itself generates or
manipulates audio, image, video or text content, the guidelines' words:
"Content generation refers to the generation of synthetic material by the AI
system (e.g. based on a human prompt), such as generating a synthetic image
or a song."
- False, the guidelines' cases: output that only reproduces, selects, ranks
  or arranges existing content (a playlist, a list of recommendations); a
  system used in internal analytical processes that extracts and structures
  data but does not summarise it; output that is a short sequence of
  numbers, symbols or letters (a single word, an image caption, a data
  label); source code; output sent only from machine to machine and never
  shown to a person.
- Where the description does not say what the system's output is, omit the
  fact.
"""

# The three passages of the Commission's guidelines on Article 50 the passage
# quotes in double quotes (ADD-171, q3, q8 and q14); they are not the Act's
# text, so the exactness check of the Act's quotations names exactly these.
GUIDELINES_QUOTES = (
    "Interaction entails the capability of a bidirectional exchange of information or actions between natural "
    "persons and the AI system with a genuine conversational or responsive character.",
    "The interaction may be a one-time exchange (e.g. single prompt followed with a single reply)",
    "Content generation refers to the generation of synthetic material by the AI system (e.g. based on a human "
    "prompt), such as generating a synthetic image or a song.",
)

# The two schema sentences of the plan, section 4, word for word.
INTERACTS_SENTENCE = (
    "Read as the Commission's guidelines on Article 50 read it (C(2026) 7702 final, non-binding): the capability "
    "of a bidirectional exchange between a person and the system with a genuine conversational or responsive "
    "character; a "
    "recommender system, a search and retrieval tool that does not generate or modify content and a single-turn "
    "route-planning tool are outside."
)
SYNTHETIC_SENTENCE = (
    "Read as the Commission's guidelines on Article 50 read it (C(2026) 7702 final, non-binding): the system "
    "itself generates or manipulates the content; output that only selects, ranks or arranges existing content "
    "is outside."
)

INTERACTS = "interacts_with_natural_persons"
SYNTHETIC = "generates_synthetic_content"


@pytest.fixture(scope="module")
def dump() -> dict:
    if not DUMP_PATH.is_file():
        pytest.skip("layer1.json dump not built")
    return json.loads(DUMP_PATH.read_text(encoding="utf-8"))


def _flat(text: str) -> str:
    return " ".join(text.split())


def _section(text: str) -> str:
    return text[text.index(SECTION_HEADING):text.index(NEXT_HEADING)]


def _fact_lists(fact: str) -> dict[str, str]:
    """The passage's lines that start with "- True" or "- False" under one
    fact, flattened, keyed by "True" or "False"."""
    passage = V11[V11.index(PASSAGE.splitlines()[0]):V11.index(FIRST_FACTS_LINE)]
    start = passage.index(f"{fact}. ")
    end = passage.find("\n\n", start)
    block = passage[start:end if end != -1 else len(passage)]
    lists: dict[str, str] = {}
    for item in re.split(r"\n- ", block)[1:]:
        label = item.split(",", 1)[0]
        lists[label] = _flat(item)
    return lists


# The prompt of record --------------------------------------------------------

def test_v11_is_kept_and_v12_is_the_prompt_of_record():
    assert V11, "prompts/elicit_features/v11.md is missing"
    # B191 Task 1: v12 is the prompt of record (DEC-35).
    assert DEFAULT_PROMPT_VERSION == "v12"


def test_v10_is_kept_byte_for_byte():
    assert hashlib.sha256((PROMPTS / "v10.md").read_bytes()).hexdigest() == V10_SHA256


# Fix round 2: the closing example's reply also answers
# generates_synthetic_content true, right after interacts_with_natural_persons,
# with a quote from the example's own description.
INTERACTS_FLAG = '"interacts_with_natural_persons": true, '
SYNTHETIC_FLAG = '"generates_synthetic_content": true, '
INTERACTS_QUOTE = '"flags.interacts_with_natural_persons": "A chatbot on our bank\'s website answers customers\' questions", '
SYNTHETIC_QUOTE = '"flags.generates_synthetic_content": "answers customers\' questions about opening hours and card fees", '


def _example_line(text: str) -> str:
    """The JSON line of the closing example's reply."""
    output = text[text.index("## Output"):]
    reply = re.search(r"```json\n(.*?)\n```", output, re.S)
    assert reply
    return reply.group(1)


def _v11_example_line() -> str:
    line = _example_line(V10)
    assert line.count(INTERACTS_FLAG) == 1 and line.count(INTERACTS_QUOTE) == 1
    return (line.replace(INTERACTS_FLAG, INTERACTS_FLAG + SYNTHETIC_FLAG)
                .replace(INTERACTS_QUOTE, INTERACTS_QUOTE + SYNTHETIC_QUOTE))


def test_v11_is_v10_with_the_passage_and_the_example_and_nothing_else():
    assert V10.count(PARAGRAPH_END) == 1 and V10.count(_example_line(V10)) == 1
    expected = V10.replace(PARAGRAPH_END, PARAGRAPH_END + PASSAGE + "\n", 1)
    expected = expected.replace(_example_line(V10), _v11_example_line(), 1)
    assert V11 == expected


def test_v11_equals_v10_outside_the_article_50_transparency_section_and_the_example():
    assert V11[:V11.index(SECTION_HEADING)] == V10[:V10.index(SECTION_HEADING)]
    tail_11 = V11[V11.index(NEXT_HEADING):].replace(_example_line(V11), "")
    tail_10 = V10[V10.index(NEXT_HEADING):].replace(_example_line(V10), "")
    assert tail_11 == tail_10
    assert _example_line(V11) == _v11_example_line()


def test_the_example_answers_the_chatbots_content_and_classifies_without_contradiction(dump):
    from jsonschema import Draft202012Validator

    from tere4ai.mcp_server.classify import classify_ai_system

    output = V11[V11.index("## Output"):]
    description = re.search(r"```text\n(.*?)\n```", output, re.S).group(1)
    example = json.loads(_example_line(V11))
    flags = example["features"]["flags"]
    assert flags[INTERACTS] is True and flags[SYNTHETIC] is True
    assert list(flags)[:2] == [INTERACTS, SYNTHETIC]
    assert example["quotes"][f"flags.{SYNTHETIC}"] in description
    assert list(Draft202012Validator(SCHEMA).iter_errors({"description": description, **example["features"]})) == []
    for path, quote in example["quotes"].items():
        assert len(quote.split()) >= 3 and quote in description, path
    answer = classify_ai_system({"description": description, **example["features"]}, dump)["answer"]
    assert answer["fact_conflicts"] == [] and answer["risk_category"] == "limited_risk"


def test_the_scope_sentence_follows_the_opening_line():
    # Fix round 2 (M1): the cases under False are outside the paragraph's
    # scope, not its exceptions.
    assert PASSAGE.splitlines()[:4] == [
        "The two facts are read as the Commission's guidelines on Article 50 read",
        "them (Communication C(2026) 7702 final; non-binding by their own point 5).",
        "The cases the guidelines place outside a paragraph's scope, listed below",
        "under False, are not the paragraph's exceptions: answer them false.",
    ]


def test_the_section_holds_the_passage_word_for_word_where_the_plan_puts_it():
    section = _section(V11)
    assert PASSAGE in section
    assert section.index(PARAGRAPH_END) + len(PARAGRAPH_END) == section.index(PASSAGE)
    assert section.index(PASSAGE) + len(PASSAGE) + 1 == section.index(FIRST_FACTS_LINE)
    # The paragraph of v10 and its rule stay.
    assert _section(V10).split(FIRST_FACTS_LINE)[0] in section


def test_v11_renders_over_the_build_with_every_provision_resolved(dump):
    system, record = render_prompt(dump, SNAPSHOTS_DIR, "v11")
    assert record["version"] == "v11" and "{{provision:" not in system
    assert record["template_sha256"] == hashlib.sha256(V11.encode("utf-8")).hexdigest()
    # B191 Task 1: the default renders v12, the prompt of record (DEC-35).
    assert render_prompt(dump, SNAPSHOTS_DIR)[1]["version"] == "v12"


def test_v11_renders_no_deleted_provision_and_only_the_tables_nodes(dump):
    rendered, provisions = render_template(V11, dump, SNAPSHOTS_DIR)
    assert "Deleted by" not in rendered
    table_ids = {n for nodes in fact_provisions(V11).values() for n in nodes}
    assert {p["node_id"] for p in provisions} == table_ids == set(PLACEHOLDER_RE.findall(V11))


def test_v11_has_the_same_provision_table_as_v10():
    assert fact_provisions(V11) == fact_provisions(V10)


def test_v11_every_schema_flag_has_a_provision():
    table = fact_provisions(V11)
    assert [name for name in SCHEMA_FLAGS if not table.get(f"flags.{name}")] == []


def test_v11_names_every_schema_flag_and_only_those():
    assert set(re.findall(r"flags\.([a-z0-9_]+)", V11)) == set(SCHEMA_FLAGS)


def test_v11_has_no_em_or_en_dash():
    assert chr(0x2014) not in V11
    assert chr(0x2013) not in V11


def test_v11_attaches_to_each_fact_every_unit_its_schema_description_quotes(dump):
    gaps, used = _schema_quote_gaps(V11, dump, facts=SCHEMA_FLAGS)
    assert gaps == []
    assert used == set(SCHEMA_QUOTE_EXCEPTIONS), "an exception no longer applies"


def test_the_only_quotations_that_are_not_the_acts_are_the_guidelines_three(dump):
    """Every passage in double quotes in the section of facts and provisions
    is the text of a unit its group attaches, as in v10, except the three
    passages of the Commission's guidelines on Article 50, which the passage
    introduces with "the guidelines' words"."""
    _quoted, misplaced = _misplaced_quotations(V11, dump)
    group = "flags.third_party_conformity_assessment_required"
    assert [(g, _flat(p)) for g, p in misplaced] == [(group, quote) for quote in GUIDELINES_QUOTES]
    flat = _flat(V11)
    for quote in GUIDELINES_QUOTES:
        assert f'guidelines\' words: "{quote}' in flat, quote


# The three kinds the guidelines leave out, and the chatbot they keep ------------

@pytest.mark.parametrize("fact,phrase", [
    (INTERACTS, "recommender systems"),
    (INTERACTS, "search and retrieval of information without generating or modifying content"),
    (INTERACTS, "single-turn route-planning tools"),
    (SYNTHETIC, "a list of recommendations"),
    # Fix round 1: the guidelines do not name search results under this fact;
    # the words that cover a search tool's output are these.
    (SYNTHETIC, "reproduces, selects, ranks or arranges existing content"),
])
def test_the_passage_names_the_kind_under_false_of_its_fact(fact, phrase):
    lists = _fact_lists(fact)
    assert phrase in lists["False"], (fact, phrase)
    assert phrase not in lists.get("True", ""), (fact, phrase)


def test_the_passage_names_chatbots_under_true_of_interaction():
    assert "chatbots and conversational agents" in _fact_lists(INTERACTS)["True"]


def test_the_false_list_check_fails_when_the_passage_loses_a_kind():
    """Mutation, in memory: v11 without "single-turn route-planning tools; "
    no longer names the route planner under False."""
    global V11
    original = V11
    try:
        V11 = original.replace("single-turn route-planning tools;\n", "", 1)
        assert "single-turn route-planning tools" not in _fact_lists(INTERACTS)["False"]
    finally:
        V11 = original


def test_the_interaction_need_not_be_started_by_the_person():
    # Fix round 1 (ADD-171): the sentence follows the one that ends "fits the input."
    passage = _flat(PASSAGE)
    assert "output that fits the input. The interaction does not have to be started by the person." in passage


def test_the_second_fact_names_no_search_results():
    # Fix round 1: "search results" is not among the guidelines' cases for
    # generates_synthetic_content.
    assert "search results" not in _fact_lists(SYNTHETIC)["False"]
    assert "a system used in internal analytical processes" in _fact_lists(SYNTHETIC)["False"]


def test_the_passage_omits_the_fact_where_the_description_does_not_show_an_exchange():
    passage = _flat(PASSAGE)
    # Fix round 2: ruling R1's sentence of this project's reading is replaced
    # by the guidelines' own test.
    assert "This project's reading" not in passage
    assert ("- Where the description shows a user who only sees the system's output, without the possibility of "
            "direct interaction with the system, the fact is false." in passage)
    assert "only receives its output, omit the fact." in passage
    assert "Where the description does not say what the system's output is, omit the fact." in passage


# The schema descriptions -------------------------------------------------------

def test_the_two_schema_descriptions_carry_the_guidelines_sentence_after_the_acts_words():
    flags = SCHEMA["properties"]["flags"]["properties"]
    for fact, sentence in ((INTERACTS, INTERACTS_SENTENCE), (SYNTHETIC, SYNTHETIC_SENTENCE)):
        description = flags[fact]["description"]
        assert sentence in description, fact
        assert description.index("the Act's words:") < description.index(sentence), fact


# The elicitor under v11, named (mock model answers only) -------------------------

RECOMMENDER = (
    "A recommender system for an online bookshop. It ranks the books of the catalogue for each "
    "customer from past purchases and shows a list of recommendations on the home page."
)
SEARCH = (
    "A search tool for a company's internal documents. It retrieves the stored documents that match "
    "the keywords an employee types and lists them by relevance, without changing them."
)
ROUTE_PLANNER = (
    "A route planner for a delivery van. The driver enters a start and a destination once, and the "
    "tool returns the routes ranked by travel time."
)
CHATBOT = (
    "A chatbot on a city council's website. Residents type questions about waste collection and the "
    "chatbot answers each question in a conversation, writing its replies in plain text."
)


def _reply(flags: dict[str, bool], quotes: dict[str, str]) -> str:
    return json.dumps({"features": {"flags": flags},
                       "quotes": {f"flags.{name}": quote for name, quote in quotes.items()}})


@pytest.mark.parametrize("description,flags,quotes", [
    (RECOMMENDER, {INTERACTS: False, SYNTHETIC: False},
     {INTERACTS: "A recommender system for an online bookshop",
      SYNTHETIC: "shows a list of recommendations on the home page"}),
    (SEARCH, {INTERACTS: False, SYNTHETIC: False},
     {INTERACTS: "A search tool for a company's internal documents",
      SYNTHETIC: "lists them by relevance, without changing them"}),
    # Fix round 1: the route planner's description does not say its output is
    # content, so the reply omits generates_synthetic_content.
    (ROUTE_PLANNER, {INTERACTS: False},
     {INTERACTS: "The driver enters a start and a destination once"}),
], ids=["recommender", "search", "route_planner"])
def test_the_three_kinds_come_out_of_elicit_with_neither_fact_true(description, flags, quotes, dump):
    for quote in quotes.values():
        assert quote in description
    fake = FakeClient({description[:30]: _reply(flags, quotes)})
    # B191 Task 1: v11 is no longer the default, so it is named.
    result = elicit(description, fake, dump=dump, snapshots_dir=SNAPSHOTS_DIR, prompt_version="v11")
    assert result.prompt["version"] == "v11"
    assert PASSAGE.splitlines()[0] in fake.calls[0][0]
    for fact in (INTERACTS, SYNTHETIC):
        assert result.features["flags"].get(fact) is not True, fact
    assert result.features["flags"] == flags


def test_a_chatbot_keeps_interaction_true(dump):
    quotes = {INTERACTS: "Residents type questions about waste collection",
              SYNTHETIC: "writing its replies in plain text"}
    flags = {INTERACTS: True, SYNTHETIC: True}
    fake = FakeClient({CHATBOT[:30]: _reply(flags, quotes)})
    result = elicit(CHATBOT, fake, dump=dump, snapshots_dir=SNAPSHOTS_DIR, prompt_version="v11")
    assert result.prompt["version"] == "v11"
    assert result.features["flags"][INTERACTS] is True
    assert result.features["flags"] == flags
