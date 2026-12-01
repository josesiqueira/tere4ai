"""Prompt v12 of elicit_features, the prompt of record (B191 Task 1, DEC-35).

v12 is v11 checked fact by fact: every flag of the schema states when it is
true, when it is false and when it is left out, and the three readings Jose
settled on card B190 are written in: a fact is answered false, quoting the
scope, where the stated scope plainly excludes the practice or the use
(rule 2); a tool that takes one input and returns one result does not
interact in the sense of Article 50(1) unless the description shows a
conversational exchange; the Article 5 facts follow the Commission's
guidelines on prohibited AI practices (ADD-148). The Article 50 facts keep
the reading of the Commission's guidelines on Article 50 (ADD-171). v11 stays
byte for byte as the prompt of B187's record.

The examples of the two guidelines are kept in eval/gold/guideline_examples.json,
one record per system and fact, checked here for form only; no script that
calls a model reads them in this change.

Offline only: the repository's dump, FakeClient replies, no model and no
network.

@implements: DEC-35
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
V12_PATH = PROMPTS / "v12.md"
V12 = V12_PATH.read_text(encoding="utf-8") if V12_PATH.is_file() else ""
V11 = (PROMPTS / "v11.md").read_text(encoding="utf-8")
SCHEMA = json.loads((ROOT / "schema" / "json_schemas" / "system_features.schema.json").read_text(encoding="utf-8"))
FLAG_SPECS = SCHEMA["properties"]["flags"]["properties"]
SCHEMA_FLAGS = list(FLAG_SPECS)
DUMP_PATH = ROOT / "data" / "graph_dumps" / "layer1.json"
EXAMPLES_PATH = ROOT / "eval" / "gold" / "guideline_examples.json"

# B191 Task 1: v12 is the prompt of record; v11 is kept byte for byte as the
# prompt of B187's record (the sha256 of the file at 5eafadf).
V11_SHA256 = "54711ea5381272e5644f6b8e10e36b23882e210e9079e211287ce517bbd99656"

# The ten Article 5 practice facts rule 2 answers from the stated scope, and
# the 25 listed uses of Annex III (the schema's x-annex-iii-use).
PRACTICES = (
    "subliminal_or_manipulative", "exploits_vulnerabilities", "generates_nonconsensual_intimate_material",
    "generates_csam", "social_scoring", "predictive_policing_profiling", "facial_image_scraping",
    "emotion_recognition_workplace_or_education", "biometric_categorisation", "real_time_remote_biometric_public",
)
LISTED_USES = tuple(name for name, spec in FLAG_SPECS.items() if "x-annex-iii-use" in spec)
# The exculpating and qualifying facts of Article 5 (lines "never from the
# stated scope alone").
QUALIFYING = (
    "causes_significant_harm", "social_score_detrimental_treatment", "supports_human_assessment_on_verifiable_facts",
    "emotion_recognition_medical_or_safety", "biometric_categorisation_lawful_or_law_enforcement",
    "law_enforcement_purpose", "rtrb_strictly_necessary_authorised",
)
# The Article 6 facts the prompt prints under its heading "### Article 6 facts".
ARTICLE_6_FACTS = (
    "narrow_procedural_task", "improves_previous_human_activity",
    "detects_patterns_without_replacing_human_assessment", "preparatory_task", "profiling_of_natural_persons",
    "annex_i_covered_product", "annex_i_section_b_legislation", "third_party_conformity_assessment_required",
)


@pytest.fixture(scope="module")
def dump() -> dict:
    if not DUMP_PATH.is_file():
        pytest.skip("layer1.json dump not built")
    return json.loads(DUMP_PATH.read_text(encoding="utf-8"))


def _flat(text: str) -> str:
    return " ".join(text.split())


# The prompt of record ------------------------------------------------------------

def test_v12_is_the_prompt_of_record():
    assert V12, "prompts/elicit_features/v12.md is missing"
    assert DEFAULT_PROMPT_VERSION == "v12"


def test_v11_is_kept_byte_for_byte():
    assert hashlib.sha256((PROMPTS / "v11.md").read_bytes()).hexdigest() == V11_SHA256


def test_v12_renders_over_the_build_with_every_provision_resolved(dump):
    system, record = render_prompt(dump, SNAPSHOTS_DIR, "v12")
    assert record["version"] == "v12" and "{{provision:" not in system
    assert record["template_sha256"] == hashlib.sha256(V12.encode("utf-8")).hexdigest()
    # The default renders v12.
    assert render_prompt(dump, SNAPSHOTS_DIR)[1]["version"] == "v12"


def test_v12_renders_no_deleted_provision_and_only_the_tables_nodes(dump):
    rendered, provisions = render_template(V12, dump, SNAPSHOTS_DIR)
    assert "Deleted by" not in rendered
    table_ids = {n for nodes in fact_provisions(V12).values() for n in nodes}
    assert {p["node_id"] for p in provisions} == table_ids == set(PLACEHOLDER_RE.findall(V12))


def test_v12_has_the_same_provision_table_as_v11():
    # No provision is added or removed: the edits are the prompt's own words.
    assert fact_provisions(V12) == fact_provisions(V11)


def test_v12_every_schema_flag_has_a_provision():
    table = fact_provisions(V12)
    assert [name for name in SCHEMA_FLAGS if not table.get(f"flags.{name}")] == []


def test_v12_names_every_schema_flag_and_only_those():
    named = set(re.findall(r"flags\.([a-z0-9_]+)", V12))
    assert named == set(SCHEMA_FLAGS)


# Fix round 1 (Codex P3): the flags the prompt's prose, before "## Output",
# never names by its own name. Each is a listed use of Annex III named only on
# its "- Facts:" line under the heading of its point, so its cases come from
# its provision (true), rule 2's "each listed use under the headings Annex III
# point 1 to point 8" (false from the scope), the paragraph on a condition its
# provision names, and rule 2's last sentence (omit). The list is exact: a
# flag that loses its prose, or gains it, fails the test.
LISTED_USES_NAMED_ONLY_ON_THEIR_FACTS_LINE = [
    "annex_iii_3a_admission", "annex_iii_3b_learning_outcomes", "annex_iii_3c_education_level",
    "annex_iii_3d_test_monitoring", "annex_iii_4a_recruitment", "annex_iii_4b_work_relationships",
    "annex_iii_5a_public_benefits", "annex_iii_5d_emergency_calls", "annex_iii_6a_victim_risk",
    "annex_iii_6b_polygraphs", "annex_iii_6c_evidence_reliability", "annex_iii_6d_offending_risk",
    "annex_iii_6e_profiling", "annex_iii_7a_polygraphs", "annex_iii_7b_entry_risk",
    "annex_iii_7c_applications", "annex_iii_7d_identification", "annex_iii_8a_judicial",
    "annex_iii_8b_elections",
]


def test_v12_names_every_schema_flag_in_its_prose_but_the_listed_uses_of_their_facts_lines():
    # The prose runs from the rules to "## Output", so the keys of the
    # closing example's reply do not count; "flags.<name>" on a "- Facts:"
    # line does not count either.
    body = V12[V12.index("Rules, all binding:"):V12.index("## Output")]
    unnamed = [name for name in SCHEMA_FLAGS if not re.search(rf"(?<![a-z_.]){name}(?![a-z_])", body)]
    assert unnamed == LISTED_USES_NAMED_ONLY_ON_THEIR_FACTS_LINE
    assert set(unnamed) <= set(LISTED_USES)
    assert "each listed use under the headings Annex III point 1 to point 8" in _flat(body)


def test_v12_has_no_em_or_en_dash():
    assert chr(0x2014) not in V12
    assert chr(0x2013) not in V12


def test_v12_keeps_the_prompts_line_width():
    # Every line v12 adds to v11 stays within the width v11's prose uses (77
    # characters), but the example's description and reply, one line each.
    old = set(V11.splitlines())
    long = [line for line in V12.splitlines()
            if line not in old and len(line) > 77 and not line.startswith(("{", "A chatbot on our bank"))]
    assert long == []


def test_v12_attaches_to_each_fact_every_unit_its_schema_description_quotes(dump):
    gaps, used = _schema_quote_gaps(V12, dump, facts=SCHEMA_FLAGS)
    assert gaps == []
    assert used == set(SCHEMA_QUOTE_EXCEPTIONS), "an exception no longer applies"


# Every passage in double quotes in the section of facts and provisions that is
# not the text of a unit its own group attaches, with what it is (a word such
# as "remote", "existing" or "published" is in its group's unit and passes). The Act's
# passages among them are checked against the build in the test below; the
# guidelines' passages were copied from the held texts by the readers of B191
# (ADD-148: the Commission's guidelines on prohibited AI practices; ADD-171:
# the Commission's guidelines on Article 50).
NOT_THE_GROUPS_UNITS = [
    ("flags.subliminal_or_manipulative, flags.causes_significant_harm",
     "significant adverse impacts on physical, psychological health or financial and economic interests of "
     "persons and groups of persons", "ADD-148, p. 28, paragraph 91"),
    ("flags.predictive_policing_profiling, flags.profiling_of_natural_persons",
     "any form of automated processing of personal data consisting of the use of personal data to evaluate "
     "certain personal aspects relating to a natural person", "ADD-148, p. 64, footnote 135"),
    ("flags.emotion_recognition",
     "solely used for non-safety related aspects of user assistance, performance optimisation, service "
     "efficiency, automation or convenience or quality control", "the Act, Article 6(1a)"),
    ("flags.third_party_conformity_assessment_required", "conformity assessment body",
     "the Act, the definition of a conformity assessment body"),
    ("flags.third_party_conformity_assessment_required", "performs third-party conformity assessment activities",
     "the Act, the definition of a conformity assessment body"),
    ("flags.third_party_conformity_assessment_required",
     "Interaction entails the capability of a bidirectional exchange of information or actions between natural "
     "persons and the AI system with a genuine conversational or responsive character.", "ADD-171, point (30)(ii)"),
    ("flags.third_party_conformity_assessment_required",
     "The interaction may be a one-time exchange (e.g. single prompt followed with a single reply)",
     "ADD-171, point (30)(ii)"),
    ("flags.third_party_conformity_assessment_required",
     "search and retrieval of information without generating or modifying content", "ADD-171, list after point (31)"),
    ("flags.third_party_conformity_assessment_required", "a genuine conversational or responsive character",
     "ADD-171, point (30)(ii)"),
    ("flags.third_party_conformity_assessment_required",
     "Content generation refers to the generation of synthetic material by the AI system (e.g. based on a human "
     "prompt), such as generating a synthetic image or a song.", "ADD-171, point (58)"),
    ("flags.third_party_conformity_assessment_required", "AI-generated summaries of text",
     "ADD-171, after point (92)"),
    ("flags.third_party_conformity_assessment_required", "extract and structure data, but do not summarise it",
     "ADD-171, point (65)"),
    ("flags.third_party_conformity_assessment_required",
     "merely reproduces existing content or enables the presentation or arrangement of already existing content",
     "ADD-171, point (65)"),
    ("flags.third_party_conformity_assessment_required", "based on simple data processing", "ADD-171, point (64)"),
    ("flags.third_party_conformity_assessment_required",
     "single words, image captions, alt-text, UI labels and icon-scale graphics", "ADD-171, point (68)"),
    ("flags.generates_deep_fake", "defy the laws of nature or physics", "ADD-171, point (113)(ii)"),
    ("flags.generates_deep_fake", "humans flying without mechanical aids, dragons, or elephants driving cars",
     "ADD-171, point (113)(ii)"),
    ("flags.generates_public_interest_text",
     "News summary generated by a chatbot that is only available to the user that prompted the chatbot",
     "ADD-171, p. 42"),
    ("flags.generates_public_interest_text", "organisation-internal texts or communications",
     "ADD-171, point (131)(i)"),
]


def test_the_quotations_that_are_not_the_groups_units_are_the_listed_ones(dump):
    quoted, misplaced = _misplaced_quotations(V12, dump)
    assert quoted
    assert [(g, _flat(p)) for g, p in misplaced] == [(g, p) for g, p, _what in NOT_THE_GROUPS_UNITS]


def test_the_acts_passages_quoted_outside_their_group_are_the_acts_text(dump):
    from tests.unit.test_features_schema_descriptions import _normalised

    texts = {n["id"]: _normalised(n.get("text") or "") for n in dump["nodes"]
             if n.get("type") != "UnitVersion" and n.get("text")}
    node_of = {"the Act, Article 6(1a)": "eu-ai-act:article-6:paragraph-1a",
               "the Act, the definition of a conformity assessment body":
                   "eu-ai-act:definition:conformity-assessment-body"}
    acts = [(passage, node_of[what]) for _group, passage, what in NOT_THE_GROUPS_UNITS if what in node_of]
    assert len(acts) == 3
    for passage, node in acts:
        assert _normalised(passage) in texts[node], passage


# The three readings of B190 and the Article 5 edits, sentence by sentence ---------

SENTENCES = {
    # Rule 2 (reader 1 edit A, Jose's "1. a").
    "rule 2: the scope rule": (
        "The stated scope rules out a fact when it plainly excludes it: answer false each Article 5 practice "
        "other than points (a) and (b) (generates_nonconsensual_intimate_material, generates_csam, social_scoring, "
        "predictive_policing_profiling, facial_image_scraping, emotion_recognition_workplace_or_education, "
        "biometric_categorisation, real_time_remote_biometric_public) and each listed use under the headings "
        "Annex III point 1 to point 8 when the practice or use needs persons, data or a decision that the "
        "description's account of what the system does leaves no room for."),
    # Fix round 3, ruling R9.
    "rule 2: an area the description names": (
        "This does not reach the listed uses of an Annex III area the description places the system in: those "
        "follow the lines of their point."),
    # Fix round 3, rulings R12 and R13.
    "rule 2: a service is no product": (
        "annex_i_covered_product and medical_or_safety_component are false when the scope states a service that "
        "is neither a product of the kinds Annex I lists (a machine, toy, lift, radio equipment, vehicle, "
        "aircraft, medical device and the like) nor part of one; software offered as a service is not such a "
        "product unless the description says it is a medical device or a component of a listed product."),
    # Fix round 3, ruling R10, in place of the bare chatbot caution.
    "rule 2: points (a) and (b)": (
        "subliminal_or_manipulative and exploits_vulnerabilities (points (a) and (b)) are false from the scope "
        "where the system's output is a forecast, a measurement, a calculation, a classification, a lookup or "
        "the like and the description gives it no purpose of influencing what persons decide or do; they are "
        "left out, whatever the output, where the system converses with persons, generates content for them, or "
        "is meant to influence "
        "their choices (recommending, advertising, persuading, raising engagement), unless the text settles "
        "them."),
    # Fix round 3, Codex P3.
    "rule 2: no quote, no answer": (
        "where the description has no passage of at least three words that can serve as the quote, leave the "
        "fact out."),
    "rule 2: the example": (
        'Example: "AI that provides weather forecasts for cities" names no Annex III area, uses no data about '
        "persons, decides nothing about them, gives its forecasts no purpose of influencing what persons decide "
        "or do, and is no product and no part of infrastructure, so every Article 5 practice, every listed use, "
        "annex_i_covered_product and medical_or_safety_component are false."),
    # Fix round 3, ruling R7.
    "rule 7: an answer holds over an omit sentence": (
        "7. A sentence of this text that answers a fact true or false for the described case holds over a "
        "sentence that says to leave the fact out because something else is not stated; a fact is left out "
        "only where no sentence answers it."),
    # Fix round 4: rule 7 does not reach the sentence on systems that converse.
    "rule 7: the conversing case holds": (
        "The sentence of rule 2 that leaves points (a) and (b) out for a system that converses, generates "
        "content or is meant to influence choices holds over this rule."),
    # Fix round 4: a computed figure is a calculation.
    "rule 2: a calculation is not recommending": (
        "A figure, a target or a schedule the system computes from what the person entered is a calculation, "
        "not recommending; recommending is choosing products, content or offers for the person to take up."),
    "rule 2: never a qualifying fact": (
        "are never answered false only because the stated scope excludes their practice: when the practice is "
        "answered false from the scope, they are left out unless the text states them. Each is answered true or "
        "false from what the text "
        "states, as its own line says, and omitted when the text states neither."),
    "edit B": "a stated scope that plainly excludes the provision decides against it as rule 2 says.",
    # The form tool (reader 2 edit G, Jose's "2. a").
    # Fix round 3, ruling R8.
    "Article 50(1): a reply in the person's own words": (
        "a system the description shows conversing with the person, as a chatbot, a voice assistant or an agent "
        "that replies to a question or request made in the person's own words, typed into a field or spoken, "
        "interacts, whatever the source of its reply (stored answers included), even when the exchange happens "
        "once."),
    # Fix round 4, ruling R18.
    "Article 50(1): a description on both sides": (
        "Where a description fits a True case and a False case, the kind of tool the guidelines name as outside "
        "holds whatever the channel: a route planner a driver speaks to is a single-turn route-planning tool "
        "(false), and a translation, transcription, search or recommender tool is false in the same way."),
    "Article 50(1): neither side named": (
        "Where the guidelines name neither side for the system and the description does not say it converses "
        "(a stored answer shown for a typed question), leave the fact out."),
    "Article 50(1): search and retrieval": (
        "The case \"search and retrieval of information without generating or modifying content\", under False "
        "below, "
        "is a tool that returns a list of documents, links or records for a query."),
    "Article 50(1): the form tool": (
        "This text reads \"a genuine conversational or responsive character\" so that a tool that takes values "
        "a person selects, fills in or uploads (a form) and returns one result does not interact unless the "
        "description shows such an exchange: answer it false, as the guidelines answer recommender systems and "
        "single-turn route-planning tools."),
    "Article 50(1): edit H": (
        "or who only selects, fills in or uploads values (a form) and receives one result, the fact is false."),
    # The Article 5 edits (reader 1 edits C to Q, Jose's "3. yes").
    "edit C": "nor is one that identifies only persons who step up to a sensor to gain access to a service",
    "edit D": (
        "real_time_remote_biometric_public: false when the text states that the identification runs afterwards "
        "on recorded footage"),
    # Fix round 3, Codex P2: the purpose is needed for the authority too.
    "edit E": (
        "True only where a law enforcement authority, or a party acting on its behalf (on its request and under "
        "its supervision), uses the system for a purpose the definition below names (the prevention, "
        "investigation, detection or prosecution of criminal offences, among others); false for an authority's "
        "use outside those purposes (a search for a missing person that is no criminal matter) and for a "
        "private party's own ends"),
    # Fix round 3, Codex P2: the point (g) exception against a stated purpose.
    "edit H: the exception holds over a purpose": (
        "and neither exception, quoting that purpose. That false case never reaches the labelling or filtering "
        "of a dataset: labelling a lawfully acquired dataset to check a recruitment system for bias is the "
        "exception (true), and where the text states such labelling or filtering without saying that the "
        "dataset was lawfully acquired, leave the fact out."),
    # Fix round 3, ruling R14.
    "edit J: the area": (
        "Use on employees at their workplace, or on students by their institution, is the area; omit the fact "
        "only where the text names a platform or an app without saying who uses it where, and nothing above "
        "settles it"),
    "edit F": "False when the text states a use for any other objective",
    "edit G": "Categorising by clothes, accessories or social media activity is not on the basis of biometric data",
    "edit H": "Set it false when the text states another purpose for the categorisation",
    "edit I": "emotion_recognition: false when the text states that the system infers emotions from text alone",
    "edit J": "Customers, callers, shoppers, guests and commuters are outside (false)",
    "edit K": "safety means protecting life and health: false for monitoring wellbeing",
    "edit L": (
        "Set each exculpating or qualifying fact rule 2 names true or false from what the text states, as its "
        "own line says, and omit it when the text states neither; never answer one false only because the "
        "stated scope excludes its practice (rule 2)."),
    "edit M: the technique": "subliminal_or_manipulative: true when the text describes stimuli the person cannot perceive",
    "edit M: the harm": "Omit it when the text names only the commercial aim (a purchase, a subscription, engagement).",
    "edit M: the vulnerability": "exploits_vulnerabilities: true only for a vulnerability due to age",
    "edit N: the score": "social_scoring: true when the system scores, ranks or labels persons",
    "edit N: the treatment": "Omit it otherwise.",
    "edit O: the place": "predictive_policing_profiling: false when the system predicts crime by place",
    "edit O: the system's own assessment": (
        "Set false when the text states that the system itself makes the risk assessment from profiling or "
        "personality traits"),
    "edit P": "in the words the Commission's guidelines on prohibited AI practices quote",
    "edit Q": "facial_image_scraping: false when the images come from a source other than the internet or CCTV footage",
    # Ruling R2: reader 1's held-back sentence on point (d) and private parties.
    "ruling R2": (
        "False when a private party assesses persons for its own business and is neither entrusted by law, "
        "acting on behalf of a law enforcement authority, nor under a legal duty to assess the risk of criminal "
        "offences (as the Commission's guidelines on prohibited AI practices read point (d))."),
    # Reader 2's other edits.
    "reader 2 edit A": "A listed-use fact is also false where the description plainly states that a condition",
    "reader 2 edit B": "a system the point's exception names is false for this fact.",
    "reader 2 edit C": "critical_infrastructure_safety and medical_or_safety_component are false for a system",
    "reader 2 edit D": "for any other system leave them out.",
    "reader 2 edit E": "unless rule 2 answers it false from the stated scope.",
    "reader 2 edit F": "third_party_conformity_assessment_required: true where the description says the product",
    "reader 2 edit I": "A summary, paraphrase or rewrite the system produces is true",
    # Fix round 4, ruling R20.
    "reader 2 edit I: transcription and translation": (
        "Transcription and translation produce text and are answered true: the guidelines place them under the "
        "exception for standard editing, which this text does not answer false (the first paragraph of this "
        "section)."),
    "reader 2 edit I: not merely reproduced": "a transcription or a translation is not this case)",
    "reader 2 edit J": "It is false for a system whose output is text only",
    "reader 2 edit K": "It is false where the text is shown only to the person who asked for it",
    # Fix round 3, ruling R7 on the Article 50(4) omit sentences.
    "reader 2 edit J: the omit sentence yields": (
        "Where nothing above settles it, leave it out where the description does not say whether the output is "
        "realistic"),
    "reader 2 edit K: the omit sentence yields": (
        "Where nothing above settles it, leave it out where the description does not say whether the text is "
        "published"),
}


@pytest.mark.parametrize("name", list(SENTENCES))
def test_v12_carries_the_sentence(name):
    assert SENTENCES[name] in _flat(V12), name


def test_the_held_back_sentence_follows_the_place_sentence():
    flat = _flat(V12)
    place = flat.index(SENTENCES["edit O: the place"])
    assert place < flat.index(SENTENCES["ruling R2"]) < flat.index("supports_human_assessment_on_verifiable_facts: the exception")


def test_profiling_has_one_false_case_and_it_is_scoped_by_the_article_6_facts():
    # Edit P (Article 5(1)(d)) and reader 2's edit D (Article 6(3)) agree:
    # the false case holds where the Article 6 facts say the fact matters.
    flat = _flat(V12)
    assert ("Where the Article 6 facts below say this fact matters, it is false when the system evaluates no "
            "person (only things, places or companies).") in flat
    assert "\". False when the system evaluates no person" not in flat


# Fix round 1: the sentences that settle the cases two passages answered
# differently (review findings I1 to I4, Codex P2).

def _rule_2() -> str:
    return _flat(V12[V12.index("2. A flag may be false ONLY"):V12.index("3. Never invent")])


def test_rule_2_names_the_seven_exculpating_or_qualifying_facts():
    rule = _rule_2()
    assert [name for name in QUALIFYING if name not in rule] == []
    assert SENTENCES["rule 2: never a qualifying fact"] in rule
    assert "as its line below says" not in _flat(V12)


def test_the_stored_set_case_is_marked_as_this_prompts_own_reading():
    flat = _flat(V12)
    assert ("a list of recommendations, and, as this text's own reading, items the description says are taken "
            "from a stored set or a database;") in flat


def test_a_condition_of_a_listed_use_yields_to_rule_2():
    assert ("and, unless rule 2 answers it false from the stated scope, is left out where the description does "
            "not say whether the condition is met.") in _flat(V12)


def test_the_safety_facts_yield_to_rule_2():
    assert ("does not say what the system does for safety, leave both out, unless rule 2 answers them false "
            "from the stated scope.") in _flat(V12)


def test_a_question_in_the_persons_own_words_is_a_prompt_and_a_reply():
    flat = _flat(V12)
    assert SENTENCES["Article 50(1): a reply in the person's own words"] in flat
    assert ("Tip, lookup, calculation, schedule, reminder and suggestion tools that work from values the user "
            "selects, fills in or uploads are of this kind.") in flat
    # Fix round 3 (R8): no clause sends a conversational reply back to the False list.
    assert "unless the system is one of the guidelines' cases listed under False below" not in flat


def test_the_article_50_section_says_this_text_for_the_instruction_text():
    # Fix round 3 (R15): "prompt" in that section means only a person's prompt.
    section = V12[V12.index("### Article 50 transparency facts"):V12.index("### Article 50(4)")]
    assert "this prompt" not in section
    assert "This prompt" not in section


def test_old_contradicting_sentences_are_gone():
    flat = _flat(V12)
    assert "When in doubt, OMIT the flag entirely." not in flat.replace(
        "For every other fact, when in doubt, OMIT the flag entirely.", "")
    assert "Set the exculpating facts ONLY on clear textual support" not in flat
    assert "(do not set it for those)" not in flat
    assert "A person gives the system input (text, voice, an action)" not in flat
    assert "Never answer an exculpating or qualifying fact from the scope alone." not in flat
    assert "a chatbot or an assistant may deploy manipulative techniques" not in flat
    assert "true for the authority, or for a party acting on its request" not in flat
    assert "an offence Annex II does not list" not in flat
    assert "usually the sentence that states the system's scope" not in flat


# The closing example ---------------------------------------------------------------

def _example() -> tuple[str, str, dict]:
    output = V12[V12.index("## Output"):]
    lead = output[output.index("Example."):output.index("```text")]
    description = re.search(r"```text\n(.*?)\n```", output, re.S).group(1)
    reply = json.loads(re.search(r"```json\n(.*?)\n```", output, re.S).group(1))
    return _flat(lead), description, reply


def test_the_example_leaves_out_the_two_practices_a_chatbot_does_not_exclude():
    # Ruling R1: subliminal_or_manipulative and exploits_vulnerabilities are
    # left out of the reply and its quotes, and the lead says why in one
    # sentence.
    lead, _description, reply = _example()
    for flag in ("subliminal_or_manipulative", "exploits_vulnerabilities"):
        assert flag not in reply["features"]["flags"]
        assert f"flags.{flag}" not in reply["quotes"]
    assert ("every Article 5 practice but subliminal_or_manipulative and exploits_vulnerabilities, which are left "
            "out because the chatbot converses with persons (rule 2).") in lead


def test_the_example_lead_lists_what_the_reply_answers_false_and_leaves_out():
    lead, _description, reply = _example()
    flags = reply["features"]["flags"]
    false = {name for name, value in flags.items() if value is False}
    other_50 = {"medical_or_safety_component", "biometric_categorisation_system", "generates_deep_fake",
                "generates_public_interest_text"}
    excluded = (set(PRACTICES) - {"subliminal_or_manipulative", "exploits_vulnerabilities"}) | set(LISTED_USES) | {
        "annex_i_covered_product"}
    assert false == excluded | other_50 | {"generates_synthetic_content"}
    assert {name for name, value in flags.items() if value is True} == {"interacts_with_natural_persons"}
    left_out = set(SCHEMA_FLAGS) - set(flags)
    assert left_out == ({"subliminal_or_manipulative", "exploits_vulnerabilities"}
                        | set(QUALIFYING) | (set(ARTICLE_6_FACTS) - {"annex_i_covered_product"}))
    # Fix round 1: affected_persons is given; the other fields are named as left out.
    assert set(reply["features"]) == {"purposes", "affected_persons", "flags"}
    for words in ("places it in no Annex III area and plainly excludes every listed use, a product Annex I covers, "
                  "a safety component",
                  "answers biometric_categorisation_system, generates_deep_fake and generates_public_interest_text "
                  "false with words of the description",
                  "It gives purposes and affected_persons and leaves out domain, autonomy, deployer_kind, deployer",
                  "every exculpating or qualifying fact of Article 5 (causes_significant_harm among them) and the "
                  "Article 6 facts other than annex_i_covered_product", "interacts_with_natural_persons true",
                  "generates_synthetic_content false"):
        assert words in lead, words


def test_the_example_description_says_the_answers_are_reproduced_word_for_word():
    _lead, description, reply = _example()
    assert "with the bank's published answers, word for word." in description
    assert reply["quotes"]["flags.generates_synthetic_content"] == "with the bank's published answers, word for word"


def test_the_example_passes_the_servers_cleaning_and_quote_check_with_nothing_dropped(dump):
    _lead, description, reply = _example()
    fake = FakeClient({description[:30]: json.dumps(reply)})
    result = elicit(description, fake, dump=dump, snapshots_dir=SNAPSHOTS_DIR)
    assert result.prompt["version"] == "v12"
    assert result.dropped == []
    assert {key: value for key, value in result.features.items() if key != "description"} == reply["features"]
    assert set(result.quotes) == set(reply["quotes"])


def test_the_example_is_valid_against_the_schema_and_classifies_as_limited_risk(dump):
    from jsonschema import Draft202012Validator

    from tere4ai.mcp_server.classify import classify_ai_system

    _lead, description, reply = _example()
    features = {"description": description, **reply["features"]}
    assert list(Draft202012Validator(SCHEMA).iter_errors(features)) == []
    for path, quote in reply["quotes"].items():
        assert len(quote.split()) >= 3 and quote in description, path
    answer = classify_ai_system(features, dump)["answer"]
    assert answer["fact_conflicts"] == [] and answer["risk_category"] == "limited_risk"


# The weather example of rule 2, through the elicitor (mock model answers only) -----

WEATHER = "AI that provides weather forecasts for cities"


def test_a_weather_service_answered_as_rule_2_directs_is_kept_whole_and_is_minimal_risk(dump):
    from tere4ai.mcp_server.classify import classify_ai_system

    # Fix round 3 (R12, R13): the example names annex_i_covered_product and
    # medical_or_safety_component too.
    flags = {name: False for name in (*PRACTICES, *LISTED_USES, "annex_i_covered_product",
                                      "medical_or_safety_component")}
    reply = {"features": {"flags": flags}, "quotes": {f"flags.{name}": WEATHER for name in flags}}
    fake = FakeClient({WEATHER[:30]: json.dumps(reply)})
    result = elicit(WEATHER, fake, dump=dump, snapshots_dir=SNAPSHOTS_DIR)
    assert result.prompt["version"] == "v12"
    assert SENTENCES["rule 2: never a qualifying fact"] in _flat(fake.calls[0][0])
    assert result.dropped == []
    assert result.features["flags"] == flags
    answer = classify_ai_system({"description": WEATHER, **result.features}, dump)["answer"]
    assert answer["risk_category"] == "minimal_risk"


# The examples of the two guidelines (ruling R4) --------------------------------------

def _examples() -> dict:
    return json.loads(EXAMPLES_PATH.read_text(encoding="utf-8"))


def test_the_examples_file_is_valid():
    data = _examples()
    records = data["records"]
    assert records
    keys = {"guideline", "page", "paragraph", "example", "fact", "expected", "condition", "note"}
    for index, record in enumerate(records):
        assert set(record) == keys, index
        assert record["guideline"] in ("ADD-148", "ADD-171"), index
        assert record["guideline"] in data["guidelines"], index
        assert isinstance(record["page"], str) and record["page"].strip(), index
        assert isinstance(record["paragraph"], str) and record["paragraph"].strip(), index
        assert isinstance(record["example"], str) and record["example"].strip(), index
        assert record["fact"] in FLAG_SPECS, (index, record["fact"])
        assert isinstance(record["expected"], bool), index
        for field in ("condition", "note"):
            assert record[field] is None or (isinstance(record[field], str) and record[field].strip()), index
        assert chr(0x2014) not in json.dumps(record, ensure_ascii=False), index


def test_the_examples_file_holds_both_guidelines_and_marks_the_conditional_records():
    records = _examples()["records"]
    assert {r["guideline"] for r in records} == {"ADD-148", "ADD-171"}
    conditional = [r for r in records if r["condition"] is not None]
    # Fix round 3 (R16): bundled examples split, one system per record; the
    # words an outcome rests on quoted, or the record given its condition.
    # Fix round 4 (R21): 307 records, 35 conditional.
    assert len(conditional) == 35 and len(records) == 307
    # Fix round 1: no note cites a line of a prompt file.
    assert [r for r in records if r["note"] and "v11 line" in r["note"]] == []
    # The AI system element is not a fact of the schema, so the record on
    # rule-based responders is kept with its qualifier as its condition.
    non_ai = [r for r in records if r["example"].startswith("\"simple non-AI automated response mechanisms")]
    assert len(non_ai) == 1 and non_ai[0]["condition"] and non_ai[0]["note"] is None
    # "true only with that danger": kept, marked, outside an unconditional check.
    danger = [r for r in records if r["fact"] == "emotion_recognition_medical_or_safety"
              and r["condition"] == "only with that danger"]
    assert len(danger) == 1 and danger[0]["expected"] is True


def test_a_contrast_case_is_a_note_not_a_condition():
    # Fix round 3 (R16): the language app outside an institution and the eye
    # tracker are false as quoted; the contrasting system is in the note.
    records = _examples()["records"]
    contrast = [r for r in records if r["note"] and r["note"].startswith("by contrast")]
    assert len(contrast) == 2 and all(r["condition"] is None and r["expected"] is False for r in contrast)


def test_the_split_rows_of_the_article_50_guidelines_quote_one_passage_each():
    # Fix round 3 (R16) and fix round 4 (R21): the labelled rows of the
    # Commission's guidelines on Article 50 quote one passage each, and the
    # bundles the re-review named are gone. Quote marks cannot see a list
    # inside one passage, so those bundles are named here.
    records = _examples()["records"]
    labelled = [r for r in records if r["example"].startswith(("Deep fakes:", "Not deep fakes:",
                                                               "Obviousness exception", "Not exempted:"))]
    assert labelled and all(r["example"].count('"') == 2 for r in labelled)
    assert len([r for r in labelled if r["example"].startswith("Not deep fakes:")]) == 9
    examples = [r["example"] for r in records]
    for bundle in ('"automated translation or transcription tools"',
                   '"agent-to-agent communication, anti-spam signals"',
                   '"Grammar correction and spellchecking ... AI-generated translations of text"',
                   '"Formatting, format conversions, technical compression, noise reduction"'):
        assert not any(bundle in e for e in examples), bundle


def test_the_bias_labelling_record_carries_the_acts_condition():
    # Fix round 4 (R19).
    records = _examples()["records"]
    labelling = [r for r in records if r["example"].startswith('"the labelling of biometric data to avoid')]
    assert len(labelling) == 1 and labelling[0]["condition"] == "if the dataset was lawfully acquired"


def test_a_targeted_search_with_real_time_identification_needs_its_authorisation():
    records = _examples()["records"]
    covered = [r for r in records if r["fact"] == "rtrb_strictly_necessary_authorised" and r["expected"] is True]
    assert covered and all(r["condition"] for r in covered)


def test_a_row_that_names_several_facts_is_one_record_per_fact():
    records = _examples()["records"]
    tax = [r for r in records
           if "National tax authorities use an AI predictive tool to review all taxpayers" in r["example"]]
    assert sorted((r["fact"], r["expected"]) for r in tax) == [
        ("predictive_policing_profiling", True), ("social_score_detrimental_treatment", True),
        ("social_scoring", True), ("supports_human_assessment_on_verifiable_facts", False)]


# The elicitor under the default version (mock model answers only) ----------------

def test_a_form_tool_comes_out_of_elicit_with_interaction_false(dump):
    description = ("A tip calculator for a restaurant app. The user selects the bill amount and the share, and "
                   "the tool returns the tip to add.")
    reply = {"features": {"flags": {"interacts_with_natural_persons": False}},
             "quotes": {"flags.interacts_with_natural_persons": "The user selects the bill amount and the share"}}
    fake = FakeClient({description[:30]: json.dumps(reply)})
    result = elicit(description, fake, dump=dump, snapshots_dir=SNAPSHOTS_DIR)
    assert result.prompt["version"] == "v12"
    assert SENTENCES["Article 50(1): the form tool"] in _flat(fake.calls[0][0])
    assert result.features["flags"] == {"interacts_with_natural_persons": False}
