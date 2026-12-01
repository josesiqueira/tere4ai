# TERE4AI v2 Architecture and Specification

> Authoritative spec for the TERE4AI v2 core. Agent working rules live in
> @AGENTS.md; human context in @USER.md; the browser/web UI visual system in
> @docs/DESIGN.md; the paper reference register in @docs/references.md. Where a
> decision cites `grounded_by: REF-xx`, the citation lives in references.md.
> This document supersedes the earlier control-document drafts.
>
> Formatting rule: never use em dashes, and never use en dashes as a sentence
> break. Use commas, colons, parentheses, or separate sentences.

## 0. Thesis position, caveat, users

- Core position: TERE4AI is not a legal chatbot and not a flat graph of guessed
  connections. It is an evidence-gated compliance support system where every
  answer traces from project context to legal source text, normative
  obligation, required engineering evidence, and optional ethical alignment.
- Legal caveat (MUST hold in all output): TERE4AI provides engineering and
  documentation support. It must not claim to certify EU AI Act compliance and
  must not replace legal review, conformity assessment, or competent-authority
  interpretation.
- Primary user: a technical team, SME, AI engineer, or coding agent building an
  AI system and needing actionable, traceable engineering requirements.
- Novelty (RES-1): existing work maps requirements to standards (REF-10),
  extracts obligations (REF-11, REF-12), or does graph plus LLM-judge QA
  (REF-24). None close the loop to the developer. TERE4AI generates engineering
  requirements and evaluates project evidence inside the coding agent's
  workflow, gated by a build-time and a runtime judge, evaluated for calibrated
  reliance rather than raw accuracy.

## 1. Layered graph model
grounded_by: REF-08, REF-09, REF-24, ADD-01

Explicit layers in one physical store; every node and edge carries a layer and
provenance fields. The labels in backticks below are exactly the node labels the
graph store accepts (src/tere4ai/graph_store/store.py, NODE_LABELS), and
tests/unit/test_architecture_layers.py holds this section to that set (rewritten
2026-10-07, DEC-25, from the plan of 2026-07-08, which listed types never built).

- Layer 0 Source corpus: `SourceDocument`, `SourceFile`. `BuildRun` is accepted by the store and the node schema but created by no code: a build is recorded in the dump's build block and in the build record file (DEC-16). Spans are not nodes: each node that cites a source holds its span (file, sha256, offsets).
- Layer 1 Legal structure: `Regulation`, `Chapter`, `Section`, `Article`, `Paragraph`, `Subparagraph`, `Point`, `Annex`, `AnnexItem`, `Recital`, `Definition`, `CrossReference`, and `UnitVersion` (the 2024 wording of a unit the Digital Omnibus changed, DEC-23).
- Layer 2 Normative statements: `NormativeStatement`, `Condition`, `Exception`. The deontic type, the actor, the lifecycle phase and the requirement type are slots of a normative statement, and its required artifacts and evidence expectations are id lists on it (Section 3), not nodes.
- Layer 3 Ethics and alignment: `HLEGRequirement`, `HLEGRequirementSubtopic`, `AlignmentAssertion`, `MappingRun`, `JudgeRun`. ALTAI questions are not in the graph, by decision (ALTAI redistribution still needs its licence check, task C2, Section 15); an assertion's evidence is held as span ids on the assertion. The 23 `HLEGRequirementSubtopic` nodes (the publisher's headings, HAS_SUBTOPIC under their requirement, DEC-25) are structure of the HLEG text only: every alignment targets one of the seven `HLEGRequirement` nodes (align_hleg/pipeline.py, the closed set of seven) and no MCP tool reads a subtopic node; alignment at subtopic level is future work (thesis paper/threats_limitations_and_future_work.md row 2.12; Jose's words of 2026-11-02 in thesis sdd/2026-10-07-B143-hleg-source/ledger.md).
- Layer 4 Runtime project evidence: not in the graph. A project's facts, evidence and backlog are held by the dashboard's project store and in the MCP tools' answers (Section 8).
- Not built: the plan of 2026-07-08 named further types, none of which was built or is a label the store accepts: SourceVersion and SourceSpan (Layer 0); Obligation, Prohibition, Permission, Right, ActorRole, LifecyclePhase, RequiredArtifact, RequiredProcess, EvidenceExpectation, RiskCategory, ApplicabilityRule and ComplianceControl (Layer 2); ALTAIQuestion, EthicalPrinciple, MappingEvidence, StandardRequirement and OntologyConcept (Layer 3); and twenty Layer 4 types, from Project to BacklogItem.

Recitals are context only. A runtime requirement must cite an operative article,
paragraph, point, or annex item, never a recital.

## 2. Identity and provenance

- Node IDs use an ELI-like convention constructed deterministically by the parser
  from the source structure (see Section 6), for example
  `eu-ai-act:article-9:paragraph-1`, `eu-ai-act:annex-iii:point-5:a`. The served
  manifestations carry no eId attributes (spike-confirmed, Section 6), so IDs are
  derived from parsed structure, not lifted; provenance is EXTRACTED_SOURCE with
  the source span. grounded_by: REF-04
- No edge exists without provenance. Every edge carries: edge_id, edge_type,
  provenance_class, source_span_id or derivation_id, method, confidence,
  review_status, build_id.
- Provenance classes (grounded_by: REF-32): EXTRACTED_SOURCE,
  EXTRACTED_CROSS_REFERENCE, RESOLVED_DETERMINISTIC, LLM_CANDIDATE,
  LLM_JUDGED_ACCEPTED, LLM_JUDGED_REJECTED, HUMAN_REVIEWED_ACCEPTED,
  HUMAN_REVIEWED_REJECTED, AMBIGUOUS_NEEDS_REVIEW.
- Field-level JSON schemas for nodes and edges live in `schema/json_schemas/`
  and are the machine-readable source of truth; this document is the
  human-readable one.

## 3. Normative statements (deontic)
grounded_by: REF-11, REF-12, REF-07, REF-13, REF-14c

- An Article is not one requirement. Each extracted norm is a NormativeStatement
  node with, at minimum: norm_id, source_node_id, source_span_id, deontic_type,
  modal, actor_explicit, actor_inferred, actor_inference_source_node_id, action,
  object, target_system_category, condition_ids, exception_ids,
  lifecycle_phase_ids, required_artifact_ids, evidence_expectation_ids,
  requirement_type, extraction_method, extractor_model, confidence,
  judge_verdict, review_status.
- Requirement type (added 2026-10-01, DEC-19): an obligation or a
  prohibition addressed to an operator in a requirement group carries
  requirement_type, one of functional, quality or process, the types of
  ISO/IEC/IEEE 29148:2018 clause 5.2.8.3 (ADD-54); every other norm carries
  null, shown "not an operator requirement". The type is one more closed
  slot of the norm, one with no Institutional Grammar counterpart. The
  extraction judge records its view of the type without gating on it.
  grounded_by: ADD-54, ADD-55, ADD-56
- Target system category (added 2026-10-03, DEC-21): target_system_category
  names the part of the Act's rules the norm belongs to, by the category
  of AI systems those rules govern: any_ai_system (Chapter I),
  prohibited_ai_practice (Chapter II), high_risk_ai_system (Chapter III,
  Annexes III and IV, Articles 72 and 73) or article_50_ai_system
  (Chapter IV). It does not say which system a single paragraph talks
  about; the addressee stays in the actor fields. A rule sets it from the
  norm's source Article or Annex, never a model; null only for a source
  unit outside the rule table. grounded_by: REF-01
- Lifecycle phase (added 2026-10-13, thesis card B170 part 1, spec G
  D-G87 in the private research repository): as of 2026-10-13 the
  extractor no longer writes lifecycle_phase_ids. extract_norms v6 is v5
  without the slot and judge_norms v6 is v5 under the new version line;
  v6 is the default and the version of record (eval/config_evaluated.yaml),
  and a v6 norm has no lifecycle_phase_ids key. No source, decision or
  record grounds the ten values (searched 2026-10-13), and no rule reads
  them; the owner's words: "if it is not grounded in anything we will
  drop from everywhere". The list above still names the slot, which runs
  under v1 to v5 keep; removing it from the schema and the readers is
  card B170, after B74.
- Schema is named after the Institutional Grammar (OVR-9): actor (the addressee from norms schema version 2, DEC-27) maps to Attribute,
  deontic_type and modal map to Deontic, action and object and conditions map to
  Aim. The naming is the project's own (DEC-03, as rewritten 2026-11-02, B162):
  the Institutional Grammar primaries (Crawford and Ostrom 1995; Ostrom 2005)
  are not in the register (REF-14b is held for background only and dropped),
  REF-14c is Liga and Palmirani's deontic sentence classification, not a
  primary, and REF-13 (PRE) supports the naming without grounding it.
- The addressee (the Institutional Grammar's Attribute; until B145 the
  "actor") is placed on one value of the Act's parties, the one list
  schema/act_parties.json (37 values: the six AI Act roles of Article
  3(8), 9 authorities, 2 bodies, 9 institutions, 9 persons and 2 values
  that name no single party), and the value is stored on every norm a v5
  run writes (norms schema version 2: addressee_explicit,
  addressee_inferred, addressee_inference_source_node_id, addressee,
  addressee_method, addressee_placement; DEC-27). Inferred addressees
  record their inference source node (for example provider inferred via
  Article 16(a), or via the sentence of the same Article that sets up the
  thing the norm's subject names). grounded_by: REF-11, REF-12
- Requirements of Articles 8 to 15 (added 2026-10-07, DEC-26): a norm of
  Chapter III Section 2 that states or qualifies one of its requirements
  for the high-risk AI system and whose text names no person or body that
  must act has no written actor, the inferred actor provider and the
  Article 16(a) node, eu-ai-act:article-16:paragraph-1:point-a, as its
  inference source, whatever the sentence's subject and whether its verb
  is active or passive. The system's words stay in the norm's source unit
  and span; no slot holds them. A person or body the text names keeps its
  written actor; outside Articles 8 to 15 a thing may still stand as the
  written actor (Article 17's "that system") (until B145; from
  extract_norms v5 a covered thing's duty is the party's that sets it up,
  DEC-27). grounded_by: REF-01, REF-11

## 4. Reified alignments
grounded_by: REF-24, REF-21, REF-10

- Do not store `Article --ALIGNS_WITH--> HLEGRequirement` as a truth edge. Store
  an AlignmentAssertion node connected to source norm, target HLEG or ALTAI
  requirement, mapping evidence spans on both sides, a MappingRun, and a
  JudgeRun.
- AlignmentAssertion carries the score dimensions (semantic similarity,
  normative relevance, operational utility, evidence strength, judge
  confidence), a final score, generator and judge model and prompt versions,
  judge verdict, rationale, and review status.
  Since DEC-28 (2026-10-12) it also keeps the relation type the generator
  claimed (proposed_relation_type) and the generator's rationale
  (generator_rationale); relation_type and rationale stay the judge's
  correction, where there is one, and the judge's rationale.
- Relation types: directly_operationalizes, partially_operationalizes, supports,
  related_to, conflicts_with, no_clear_relation.

## 5. Store decision: Neo4j primary plus RDF export
OVR-8. grounded_by: REF-21, REF-22, REF-08, REF-25, REF-23

- Operational store: Neo4j (labeled property graph). Rationale: provenance sits
  on every edge, which is native to property graphs and awkward in RDF
  (reification or RDF-star); the task is to reject (validation gates), not to
  infer via OWL reasoning; property-graph legislation pipelines are established.
- RDF/OWL export via neosemantics (n10s) used only for alignment to AIRO and
  TAIR (OWL) and for legal-informatics interoperability artifacts. Do not run a
  triplestore as the primary store in v2.
- Reified AlignmentAssertion nodes port to both models, so this choice does not
  lock out RDF later. Validation is Pydantic plus Cypher constraints; RDF export
  is the interoperability path.

Added 2026-10-13 (correction, Jose's request): as of 2026-10-13 Neo4j is
not the store the tools serve from. The MCP server and the HTTP facade read
the versioned JSON dumps (data/graph_dumps/layer1.json, norms_core.json,
alignments_core.json): "no running Neo4j is required"
(src/tere4ai/mcp_server/server.py:5 to 8; DUMP_PATH, NORMS_PATH and
ALIGNMENTS_PATH at :70 to :72; http_facade/app.py:150). Neo4j is loaded by
scripts/publish_layer23.py at publication, where the post-load gates run
on it; the publication then records the digests of the files it verified
in build_chain_<id>.json, and the server checks at start that the files it
serves reproduce a recorded build chain (server.py:812 to 840). No tool and
no dashboard page queries Neo4j at run time (checked 2026-10-13). The RDF
export is scripts/export_rdf.py, run by hand against a loaded Neo4j with
n10s, not a step of publication. The record above, written for v2's start,
says "Operational store: Neo4j (labeled property graph)"; why the serving
path differs: not recorded in this file (the MCP server's header gives the
dumps as "versioned build artifacts"). The edge-native provenance and the
reject-not-infer rationale still hold for the graph as built and checked.

## 6. Build-time pipeline and ingestion
Engineering MUST (determinism and reproducibility, see Section 13);
corroborated by REF-27, REF-26. Structure and identifiers grounded by REF-03,
REF-08, REF-05; the Ethics Guidelines (route (d)) by ADD-01.

Two lanes: deterministic first, LLM-assisted second.

1. acquire and freeze sources (checksum, never LLM memory, never live scraping).
2. parse legal structure deterministically. No LLM in Layer 1 (RegReAct shows
   LLMs hallucinate hierarchy, REF-27).
3. resolve cross-references by rule first; LLM repair only for unresolved or
   ambiguous cases, stored as AMBIGUOUS_NEEDS_REVIEW until judged (references
   and conditionals are the highest-error zone, REF-26).
4. extract normative statements (rules for structure and modals, LLM for deontic
   content, judge for grounding).
5. canonicalise terms and actors.
6. align to HLEG/ALTAI with an LLM, then judge.
7. validate graph, then publish a versioned dump and the MCP contract version.

Ingestion route (OVR-2, spike-confirmed 2026-07-08): the ELI URL
`http://data.europa.eu/eli/reg/2024/1689/oj` resolves only to EUR-Lex HTML and
ignores content negotiation; it does not serve structured XML and carries no eId
attributes. Layer 1 therefore uses two authoritative manifestations, each frozen
by checksum:
(a) EUR-Lex HTML manifestation, for coarse structure: article (`id="art_9"`, 113
    of them), recital (`id="rct_12"`, 180), annex (`id="anx_III"`, 13), and
    paragraph (numeric `id="009.001"`, article.paragraph, about 509). It has no
    point or annex-item anchors. Sufficient for the MILESTONE1 structural mirror and the
    113 / 180 / 13 acceptance.
(b) Formex 4 (fmx4) manifestation from CELLAR, for point, subparagraph, and
    annex-item granularity, which the HTML lacks and the high-risk core needs.
    Retrieval (verified 2026-07-08): GET the CELLAR work URI
    `http://publications.europa.eu/resource/cellar/dc8116a1-3fe6-11ef-865a-01aa75ed71a1`
    with headers `Accept: application/zip;mtype=fmx4` and `Accept-Language: eng`.
    The zip holds the main body (113 ARTICLE with IDENTIFIER attributes, 509
    PARAG, points as NP with NO.P markers) plus one file per annex. Point and
    annex-item markup is confirmed present: Article 5(1) points (a) to (d) with
    nested romanettes, and Annex III point 5(a), both individually addressable.
    The package is frozen under data/snapshots/formex/ with per-file checksums.
(c) Since B132 (2026-10-03), the AI Act in force: EUR-Lex's consolidated text
    of 27 July 2026 in Formex 4 (CELEX 02024R1689-20260727, CELLAR work
    b1730fb2-8f1c-11f1-9262-01aa75ed71a1), from which Layer 1 is parsed, and
    the Formex 4 of the Digital Omnibus, Regulation (EU) 2026/1744 (CELEX
    32026R1744, CELLAR work b459c07f-86fb-11f1-bf5e-01aa75ed71a1), against
    which every unit it amended is checked (Section 11). Retrieval (verified
    2026-10-03): the CELLAR SPARQL endpoint gives each work's fmx4
    manifestation and its item (cdm:resource_legal_id_celex for the CELEX,
    then cdm:expression_belongs_to_work, cdm:expression_uses_language ENG,
    cdm:manifestation_manifests_expression, cdm:manifestation_type and
    cdm:item_belongs_to_manifestation); GET the items
    `http://publications.europa.eu/resource/cellar/b1730fb2-8f1c-11f1-9262-01aa75ed71a1.0001.01/DOC_1`
    and
    `http://publications.europa.eu/resource/cellar/b459c07f-86fb-11f1-bf5e-01aa75ed71a1.0006.02/DOC_1`
    (two zips); the consolidated text's XHTML, kept for EUR-Lex's sentence
    that it "is meant purely as a documentation tool and has no legal
    effect", comes from GET of the consolidated work URI with headers
    `Accept: application/xhtml+xml` and `Accept-Language: eng`. The zips,
    their members and the XHTML are frozen under data/snapshots/ with
    per-file checksums. As for the 2024 files, no fetch script exists: the
    freeze is done once.
(d) Since B143 (2026-10-07, DEC-25), the Ethics Guidelines for Trustworthy AI
    (High-Level Expert Group on Artificial Intelligence, 2019; ADD-01), which
    Layer 3 reads: the Publications Office edition, publication
    d3988569-0434-11ea-8c1f-01aa75ed71a1 (English PDF, ISBN
    978-92-76-11998-2, DOI 10.2759/346720, catalogue number
    KK-02-19-841-EN-N), the only edition with an ISBN, a DOI and a CELLAR
    identifier. No structured manifestation is served: read 2026-10-07, the
    publication record and the CELLAR branch notice of the English expression
    list pdf, pdfx and print only, and the Commission's page offers PDFs only.
    Retrieval (verified 2026-10-07): GET the item
    `http://publications.europa.eu/resource/cellar/d3988569-0434-11ea-8c1f-01aa75ed71a1.0004.03/DOC_1`,
    byte-identical to the PDF frozen under data/snapshots/ on 2026-07-08. As
    for the legal files, no fetch script exists: the freeze is done once. The
    text of Chapter II Section 1 (the seven requirements) is derived from the
    PDF's own tags by `python -m tere4ai.ingest.hleg_text --write`, which
    writes the derived text and its derivation record beside the PDF; every
    Layer 0+1 build checks them against the PDF with a second reader, pypdf
    (checks HLEG_CHECK0 to HLEG_CHECK4, DEC-25), a failure stopping the parse.
Node IDs are derived deterministically by the parser from this structure
(Section 2); this Regulation carries no eId attributes to lift. HTML and PDF
renderings are also kept for human verification. Do not plan to download clean
Akoma Ntoso XML; it is not served that way for this Regulation.

## 7. Judges and model configuration
grounded_by: REF-16, REF-24, REF-27

Three judges, kept separate:

- Build-time extraction judge: before a norm is accepted, checks source span
  exists, deontic type is supported by the text, actor is explicit or a valid
  recorded inference, action and object are grounded, conditions and exceptions
  are not dropped, and no recital, guidance, or proposal is treated as binding.
  Since judge_norms v2 (2026-10-01, DEC-19) it also receives the verbatim
  text of an inferred actor's source unit (DEC-04), and it records whether it
  agrees with the norm's requirement type, and its own type when it does
  not, without that record changing the verdict. Since judge_norms v3
  (2026-10-03, DEC-21) the candidate it receives no longer carries
  target_system_category, which a rule sets after the verdict; its checks
  and verdict values do not change. Since judge_norms v4 (2026-10-07,
  DEC-26) check 3 accepts the provider inferred through Article 16(a)
  (eu-ai-act:article-16:paragraph-1:point-a) for a requirement of Articles
  8 to 15 whose text names no person or body that must act and rejects
  that inference elsewhere, and a point given as the inference source
  reaches the judge with the paragraph that holds it. Since judge_norms v5
  (2026-10-09, DEC-27) its check 3 also accepts an inference resting on
  the set-up rule and rejects, on a unit the set-up table covers, the
  row's thing or a pronoun in addressee_explicit; for a candidate on such
  a unit it receives the unit's set-up rows with the setting-up node's
  text, and its input labels say "Addressee-inference source"; its six
  checks, verdict values and scores do not change.
- Build-time alignment judge (judge_kind "mapping" in records): before an
  alignment is accepted, scores it, may correct the relation type, and
  rejects any alignment whose rationale relies on concepts absent from
  both source spans. Since judge_alignment v2 (2026-10-12, DEC-28) it
  receives the five relation-type definitions the generator receives,
  from one shared file, and no_clear_relation is only the corrected type
  of a rejection: a reply that pairs it with another verdict goes to human
  review; the message it judges, its verdict values and its scores do
  not change.
- Runtime grounding judge: on every generated requirement, backlog item, or
  evidence evaluation, checks that cited nodes support the claim, that law,
  ethics guideline, guidance, and inferred engineering practice are
  distinguished, that conditions and exceptions are kept, that classification is
  marked uncertain when facts are incomplete, and that no citation is
  hallucinated and no compliance is asserted. Since runtime_grounding v2
  (2026-10-01, DEC-19) it records its view of each generated control's
  requirement type, which never changes the backlog's verdict.
  Added 2026-11-04 (B181, DEC-30): the tool it gates is
  generate_tailored_requirements and the thing it judges is a tailored
  requirement; "backlog item" and "generated control" in this bullet are
  that thing under the names of its day, and the versions of record are
  runtime_grounding v4 with generate_backlog v4 (the paragraph of
  2026-10-15 below names v3, the version of its day).

Why the judge matters, and the claim discipline: sibling systems ground legal
references correctly only around 50 to 68 percent of the time without gating
(REF-16), so the judge is the control that closes that gap. The thesis claim is
therefore calibrated reliance and improved grounding, with judge false-accept
and false-reject rates as headline metrics, never "accurate compliance".

Added 2026-10-15 (B174, Jose: "make that standard for any model we
eventually use as judge"): every judge prompt states, in one paragraph
after its first, that the legal text it receives is Regulation (EU)
2024/1689 as amended by Regulation (EU) 2026/1744, in force since 27 July
2026, that the inserted and replaced units (Article 4a, Article 5(1) points
(ba) and (bb), Article 6(1a), Annex XIV) are binding law, not a proposal,
and that the judge reads the text in front of it as the law whatever its
own knowledge predates. The versions of record are judge_norms v7 (with
extract_norms v7, byte-identical to v6), judge_alignment v3 (with
align_hleg v3, identical to v2) and runtime_grounding v3 (with
generate_backlog v3, identical to v2; the evidence tool's judge and the
E6 ablation's runtime judge read v3 too); the checks do not change. Why:
claude-opus-5-5 re-judging the build 2026-10-14-gpt-6-astra-high under
judge_norms v6 rejected every norm on an Omnibus-changed unit as "a
proposal" (check 6) from its own knowledge of the Act, while gpt-6-sol had
accepted them (corrected 2026-10-16: sol under v6 accepted 8 of Article 4a's
17 norms and rejected 9 on their content; Opus under v6 accepted none); a
verdict driven by a model's knowledge cutoff is not a
judgment of the candidate. The re-judge command (B173) judges at the
code's default versions and accepts a source judged under an older
version when the candidate shape is the same, recording both versions.
Earlier entries of this file that name v6, v2 or v1 as the version of
record are history.

Model configuration (updated per @USER.md, supersedes the earlier OVR-4
recommendation):
- TERE4AI internal models default to OpenAI, carried from v1. This is the
  generator for extraction, alignment, and runtime generation.
- Judge model family (DECIDED 2026-07-08, was OPEN-JUDGE): generator on OpenAI,
  judge on an independent non-OpenAI family (Anthropic Claude), because
  same-family judges have correlated failure modes, which weakens the control
  (REF-24). Both are config values in .env / eval config, never hardcoded.
- All judge models are config values, never hardcoded. Every judge decision is
  logged (input, verdict, scores, rationale, model, prompt version, timestamp).
- The HTTP facade's demo mode (added 2026-10-06, DEC-24): /api/backlog and
  /api/evidence can answer from the generator alone, signed, and a judge
  route judges the kept answer later with a demo judge of the generator's
  own family (TERE4AI_DEMO_JUDGE_MODEL, never the generator's model id),
  every such answer labelled so. The MCP tools and the inline routes keep
  the independent judge above.
- Note: the coding agents that BUILD the software (Opus 4.8 planning, Fable 5
  implementation) are a separate layer from these internal runtime models. Do
  not confuse them.

## 8. MCP access and tool contract
grounded_by: REF-31, REF-32

- TERE4AI is an MCP server in front of the graph. Coding agents consume
  versioned MCP tools and must not touch the database directly in production.
- Do not expose arbitrary write Cypher. Any exposed Cypher is read-only,
  limited, logged, and disableable per key. Per-consumer keys are revocable and
  scoped.
- Required tools: classify_ai_system, get_applicable_requirements,
  explain_requirement, evaluate_project_evidence, trace_alignment,
  generate_control_backlog, coverage_report, source_trace.
  Added 2026-11-04 (B181, DEC-30): generate_control_backlog is named
  generate_tailored_requirements since that day; the list above keeps the
  name of its day.
  (classify_ai_system: the FLI rule-based checker, REF-30, is a
  classification-logic source and a baseline to beat, not a grounding for a
  MUST.)
- Every user-facing response includes: answer, status, confidence, source_nodes,
  source_spans, graph_evidence_subgraph, legal_status_notes, missing_facts,
  judge_verdict, generated_at, graph_version, non_legal_advice_notice.
- Output status vocabulary (MUST): not_applicable, potentially_applicable,
  applicable_missing_evidence, partially_satisfied, satisfied_with_evidence,
  rejected_as_unsupported, requires_human_review. Never: compliant, certified,
  legally approved. Scope (decided 2026-07-21, characterization corrected
  2026-07-30): the banned-term ban covers every system-generated text field
  (status, composed answer text, notes, summaries, messages, backlog titles
  and descriptions; a backlog title is model-generated, so it is in scope).
  Two categories of field are exempt, because they carry regulatory content
  rather than a TERE4AI verdict, and only the first is byte-exact. (a)
  Byte-exact quotes-of-record: frozen source span text and verbatim quotes
  lifted from the frozen corpus (the source span text and alignment evidence
  quotes). These are preserved byte-for-byte and must never be altered,
  because that byte-exactness is the traceability guarantee; the Act's own
  sentences say "compliant with the requirements" (Article 8(2), Article 16
  point (a)). (b) Normalized deontic extractions: the norm action and object
  wording (Institutional Grammar, DEC-03) carry the regulator's own
  vocabulary, so they are exempt from the verdict-ban as extracted regulatory
  content, but they are normalized (case-folding, whitespace, elision of long
  inline material) and are NOT claimed to be byte-exact verbatim quotes; the
  byte-exact quote-of-record for a norm is its source span text. Exempt fields
  are structurally marked by their field name (see VERBATIM_QUOTE_FIELDS in
  mcp_server/tools.py) and are never presented as a system verdict.
- MCP security (REF-31, revision 2026-07-28). What the spec itself says:
  authorization is OPTIONAL; over HTTP it recommends OAuth 2.1 with
  audience-bound tokens (SHOULD), and for stdio it directs credentials to the
  environment. Phase 1 deviates deliberately from the OAuth recommendation:
  scoped, revocable t4a_ Bearer keys (keys.py) fit the self-hosted Mode B
  scope; a Phase 2 hosted deployment revisits OAuth conformance. Properties
  the revision demands that this server satisfies structurally: no token
  passthrough (consumer keys are never forwarded; model credentials are
  server-side configuration), statelessness with no state handles, and scope
  minimization (six narrow scopes; paid tools behind their own scopes).
  Engineering MUSTs of this project, corroborated but not mandated by the
  spec: read-only default, request logging, rate limiting, secret redaction,
  no arbitrary command execution, no unscoped filesystem access. Treat project
  artifacts and legal source text as untrusted input; keep instructions
  separate from evidence so retrieved text cannot override policy (engineering
  MUST; the spec's tool-safety principle treats tool descriptions as
  untrusted but no longer carries this exact separation rule).
- MCP revisions and transports (C3, 2026-10-02, REF-31). One process serves
  revision 2026-07-28 and legacy initialize-based clients (2025-11-25 and
  earlier) over stdio and streamable HTTP; both eras are tested with the
  official MCP Python SDK client (tests/unit/test_mcp_protocol_revisions.py).
  The server advertises no MCP logging capability (a middleware in server.py,
  because fastmcp registers logging/setLevel on every server) and keeps its
  diagnostics as Python logging on stderr. The four paid tools share a replay
  window (mcp_server/replay.py): an identical call inside the window gets the
  kept answer and no second model call, so a client retry is not charged
  twice; the kept answers are per process, so two replicas do not share them.
  Client support as reported by the vendors is listed in
  docs/server/index.md.
- The public explanation of the server is docs/server/index.md, its
  drift-prone parts generated from the running server (DEC-22).

## 9. Deployment and data sovereignty

- Mode A Hosted SaaS: TERE4AI operates the MCP server and graph; consumers use a
  URL and API key; HTTPS; EU-region hosting by default; usage accounting.
- Mode B Self-hosted Docker: the consumer runs the MCP server and graph locally;
  docker-compose plus a graph dump and source manifest; stdio or localhost/HTTP.
- Same server code across both; only transport, authentication, graph location,
  and model configuration vary. Phase 1 is self-hosted and INCLUDES a thin demo
  Web UI; Phase 2+ is the multi-tenant hosted SaaS (accounts, keys, metering)
  over the same service layer and graph.
- Demo Web UI (Phase 1): a thin, read-only HTTP facade over the same service
  layer, never touching the database directly. Purpose: demos, paper
  screenshots, and the coverage matrix. Every screen must render the source
  citations (spans), the judge verdict, the calibrated status vocabulary, and
  the non-legal-advice notice, because a screenshot showing traceability is the
  evidence artifact. Visual system: @docs/DESIGN.md. Multi-tenancy, auth, and
  billing are explicitly out of scope for the Phase 1 UI.
- Sovereignty tiers (state explicitly): self-hosting the graph alone does not
  give full sovereignty, because the coding agent's prompts still reach whatever
  LLM it uses. Tier 1 hosted graph plus cloud LLM; Tier 2 self-hosted graph plus
  cloud LLM; Tier 3 self-hosted graph plus local model (strongest, lower model
  quality, experimental in v2, not promised to match cloud quality).

## 10. Scope for v2
OVR-1. grounded_by: REF-17, REF-15

- Layer 1 structural mirror: FULL Act in force (DEC-23). All chapters and
  sections, the 119 Articles (1 to 113, 4a, 60a and 75a to 75d), Recitals 1
  to 180, Annexes I to XIV, with hierarchy and explicit cross-references.
  Deterministic, cheap, and this is the whole picture. Acceptance: 119
  articles, 180 recitals, 14 annexes (113, 180 and 13 for the Act as
  enacted); Chapter III Section 2
  holds Articles 8 to 15; Article 6 links Annexes I and III; Article 11 links
  Annex IV; Annex III use cases and Annex IV items individually addressable.
- Layers 2 and 3 deep extraction (v2 core, high-risk build journey only):
  Article 3 (definitions used by classification), Article 4a (the
  processing of special categories of personal data for bias detection and
  correction, inserted by the Digital Omnibus with the rule Article 10(5)
  held; B132, data/graph_dumps/core_nodes.txt), Article 5 (prohibited),
  Articles 6 to 7 plus Annex III (classification), Articles 8 to 15 plus Annex
  IV (requirements), Articles 16 to 27 including the Article 27 fundamental-
  rights impact assessment (provider and deployer obligations), Article 50
  (transparency), Articles 72 to 73 (light post-market monitoring), the seven
  HLEG requirements, and ALTAI items where license allows (ethics-layer source:
  REF-33).
- Structural only in v2, deep extraction deferred to v2.1+: Articles 1 to 2 and
  4, 28 to 49, 51 to 71 (60a included), 74 to 113 (75a to 75d included), and
  the remaining annexes (Annex XIV included). Units the Omnibus deleted are
  never extracted. The core holds 424 source units of the Act as amended
  (30 Articles and Annexes; 405 on the 2024 text).
- Deep-extraction acceptance applies only to the v2 core set above, not the
  whole Act.

## 11. Legal versioning
OVR-3. grounded_by: REF-01, REF-02, REF-04

- Sources carry legal_status: in_force, adopted_not_yet_applicable, proposed,
  draft, non_binding, superseded, unknown_needs_review.
- The Digital Omnibus on AI (REF-02) is in force (Regulation (EU) 2026/1744,
  OJ L, 2026/1744, 24.7.2026, in force since 27.7.2026) and changes the base
  text and the high-risk dates (standalone Annex III high-risk to at the
  latest 2 December 2027; embedded Annex I to 2 August 2028). It is a
  distinct SourceDocument linked to the base Act by AMENDS and HAS_VERSION
  edges.
- THE ACT IN FORCE (B132, 2026-10-03, DEC-23; it replaces the version pin
  of MILESTONE1 and the overlay of B59): every build is made from Regulation (EU)
  2024/1689 as amended by Regulation (EU) 2026/1744.
  (1) Layer 1 parses the in-force tree from EUR-Lex's consolidated text of
  27 July 2026 in Formex (CELEX 02024R1689-20260727, Section 6 (c)), one
  file in which every unit, container or leaf, has one span. The file keeps
  deleted wording in place, so an in-force span lists the deleted ranges
  under exclude, and the node's text and resolve_span's answer leave them
  out. Text is taken the same way from every Formex file
  (parse_legal_structure/units.py): quotation marks kept, inline elements
  add no space, footnotes left out. The recitals still come from the 2024
  act's HTML, as consolidated texts leave the preamble out.
  (2) The consolidated text "is meant purely as a documentation tool and
  has no legal effect" (EUR-Lex), and only the electronic edition of the
  Official Journal is authentic and produces legal effects (ADD-83,
  Regulation (EU) No 216/2013, Article 1(2)), so every unit is checked
  before the parse completes (parse_legal_structure/amendments.py): an unchanged unit equals
  the 2024 unit of the same id, Formex against Formex; a replaced or
  inserted unit is in the Omnibus quotation of the point that enacted it; a
  partly amended unit is checked as composed (its marked parts in the
  quotation, the rest equal to its 2024 text); Annex XIV equals the Omnibus
  annex member file; every quotation of the Omnibus's Article 1 is in a
  marked range of its own point; an unchanged or composed container's wording outside its
  units (an annex's opening sentence, the Section headings inside an annex)
  equals its 2024 wording. The consolidated text's 77 change markers (72 Omnibus
  points) are read per unit, written to the reviewed file
  data/amendments/omnibus_markers.json and each checked against the Omnibus
  text, the 2024 tree and the verified inventory docs/omnibus_amendments.md.
  Any other difference stops the parse unless a row of the reviewed
  exception list data/amendments/omnibus_exceptions.json covers it, and a
  row no check needs stops it too. Where a marker and the Omnibus disagree
  the Omnibus decides, through such a row.
  (3) Unchanged and replaced units keep their ids; inserted units take the
  Act's numbers (eu-ai-act:article-4a, eu-ai-act:article-6:paragraph-1a,
  eu-ai-act:article-5:paragraph-1:point-ba, eu-ai-act:annex-xiv); an Article
  number or paragraph index is the Act's label with a sort key. A deleted
  unit stays as a node marked deleted, with every unit inside it, and has no
  text and no span; extraction and cross-reference resolution skip it. Each
  replaced or deleted unit and each composed container keeps its 2024
  wording as a UnitVersion node, its span named with the version date
  (span:010.005@2024-07-12), linked by HAS_VERSION; nothing that walks the
  unit types meets it.
  (4) Layer 0 freezes the Omnibus and the consolidated text in Formex, the
  consolidated text with legal_status non_binding. The Omnibus
  SourceDocument says merged_into_base true with the date and the marker
  list's sha256. The checks run in the parse, which raises on any failure,
  so no dump is written; gate PUBLICATION_GATE6 does not run them again: it verifies that a
  merged Omnibus comes with the build's record of the checks and the same
  marker list digest, which catches a record that is missing or edited. The
  build id is a digest over every frozen legal
  source the parse reads, so a build with the Omnibus and one without it
  never share an id.
  (5) The answers follow the same text (B132's second plan, 2026-10-04):
  classify_ai_system cites Article 5(1) points (ba) and (bb) as their nodes,
  with Article 5(1a) and (1b); a third fact of the Article 6(1) route,
  annex_i_section_b_legislation, names the Annex I section of the product's
  legislation (answer field annex_i_section: A, B or unknown). For Section
  B, under Article 2(2), only Article 6(1), Article 60a and Articles 102 to
  112 shall apply (and Articles 57 to 59 on the condition it states and the
  answer does not decide): with no Annex III
  match no Chapter III requirement and no Article 50 duty is served, and
  the provisions are cited without norms; Article 2(2) limits only what
  that classification brings, so the Annex III rules are still checked and
  a match decides the route, the FRIA and the Article 50 duties; while its
  Annex III facts are unknown the answer requires human review and names
  them. While the section is unknown and the Article 6(1) route alone
  holds, the Chapter III requirements are served and the fact is named.
  Every high_risk answer names the routes that hold (high_risk_routes:
  Article 6(1) with Annex I, Article 6(2) with Annex III), and every
  classification and every served requirement group carries the dates its
  provisions apply from, by those routes (both points of Article 113(c)
  when both hold; the requirement groups of a Section B product on the
  Annex III route, and every provision its classification cites but
  Article 6(1) and Annex I, carry point (c)(i) only, because Article 2(2)
  excludes Chapter III on the Article 6(1) route), from the reviewed table of
  Article 113 as amended (mcp_server/application_dates.py: an Annex dated
  through the Article that brings it into application, a wording the
  Omnibus inserted or replaced no earlier than 27 July 2026, Article 111(4)
  a note on Article 50(2)), as data; every answer names the text it
  follows. The elicitor prompt is v7, the extraction scope holds Article 4a
  (424 core source units), the dev norms and alignments keep only those on
  units unchanged in force, and gates PUBLICATION_GATE3 and PUBLICATION_GATE4 refuse a norm or alignment
  on a deleted unit, as the evaluation harness refuses a test-set item
  citing one.

## 12. Evaluation
OVR-10. grounded_by: REF-15, REF-16, REF-17, REF-18, REF-24

- Ablation ladder: plain LLM, vector RAG over Act chunks, graph without judge,
  graph plus build judge, graph plus build and runtime judge, graph plus
  runtime judge only (six conditions; the sixth added by B126).
- Primary dataset: the open AI Act Evaluation Benchmark (REF-15), covering
  classification, article retrieval, obligation generation, and QA. Verify its
  coverage against the high-risk core first.
- Hand-built gold set: around 60 to 80 items on the high-risk core, each
  labelled by two annotators independently and their disagreements
  adjudicated by a person who did not produce them (spec G Sections 6 and
  10.4); report the agreement before adjudication with a chance-corrected
  statistic. A label comes from the Act, never from the classifier, whose
  answer is what the ablation scores.
- Baselines to beat and position against: XTRAREG-style extraction without a
  graph or judge (REF-16), and the requirement-to-verification mapping of
  REF-17.
- Metrics: structural coverage accuracy, cross-reference resolution accuracy,
  obligation extraction precision and recall, deontic and actor classification
  accuracy, condition and exception recall, mapping precision, judge false-accept
  and false-reject rates, runtime citation completeness, hallucinated citation
  rate, human-review disagreement, developer usefulness.
- Analysis of E6 (spec G D-G84 in the private research repository, B150): three primary contrasts, declared in eval/e6_declaration.json before the main run, each read on the hand-made gold set as the paired difference of majority outcomes with a 95% percentile bootstrap interval, McNemar's exact test and Bonferroni's correction (ADD-73, ADD-74); the runtime judge read by four shares on the answers it gates; the number of repetitions fixed by a pilot run on a random sample of the REF-15 items outside the frozen sample with the frozen sample's composition (32 scenarios, 8 per risk level, and 15 question pairs, B150 Q10) (scripts/analyse_ablations.py).
- Caution: existing compliance benchmarks are thin for systemic risk (REF-18);
  v2 excludes GPAI systemic risk, so exposure is limited.

## 13. Non-functional requirements and acceptance

- Traceability, reproducibility, explainability, and no silent degradation are
  MUST. If the graph, judge, or source trace is unavailable, return a degraded
  status, never confident compliance-like advice.
- A build that fails critical validation is not published. Validation gates
  include: no orphan legal nodes, no source-derived node without a source
  document, no norm without a source span, no accepted alignment without
  evidence spans on both sides, no recital treated as binding, no proposed
  amendment silently replacing the in-force source.
- Observability: log graph version, tool call, latency, token usage, model,
  judge verdict, error state, and tenant key; redact secrets and sensitive
  project text.

## 14. Milestones

- MILESTONE1 (DONE 2026-07-08) Structural mirror plus versioning plus coverage_report. Deterministic Layer
  1 over the full Act from the frozen EUR-Lex HTML manifestation (Section 6;
  Formex point-depth deferred to MILESTONE2); Omnibus modelled as an amending
  source; source_trace and coverage_report tools. Demo UI increment: a single
  page rendering the coverage matrix and a browsable Act structure (first
  screenshot artifact).
  Build order for MILESTONE1: (1) freeze the HTML snapshot and derive the ID scheme from
  its anchors (ingestion spike done, Section 6); (2)
  apply the version pin (Section 11); (3) write schema/json_schemas/ first, since
  Section 2 declares them the machine-readable source of truth; (4) Neo4j plus
  Cypher constraints; (5) the deterministic parser and cross-reference resolver;
  (6) the CI tag-checker that generates docs/traceability.md and fails on a
  missing @implements or an unknown REF id. Write the acceptance fixtures
  (113 / 180 / 13; Chapter III Section 2 equals Articles 8 to 15; Article 6 links
  Annexes I and III; Article 11 links Annex IV) first, as the target.
- MILESTONE2 (DONE 2026-07-08; v1-slice migration replaced by regeneration through the
  judged pipeline per user decision, regression fixture from the new graph)
  High-risk-core normative graph plus reified alignments plus build judges.
  Layers 2 and 3 over the v2 core only. Migrate the existing v1 slice (Articles
  9, 10, 13, 14, 15 and the seven HLEG nodes) into the new judged, reified
  pipeline; keep the old poster query as a regression fixture.
- MILESTONE3 (DONE 2026-07-08/09 for the four journey tools, facade, MCP, demo flow;
  explain_requirement and trace_alignment in progress, tasks 41-42)
  Runtime tools plus runtime judge. classify_ai_system,
  get_applicable_requirements, evaluate_project_evidence,
  generate_control_backlog, end-to-end audit log. Demo UI increment: the full
  demo flow (describe system, see classification, requirements with citations,
  evidence evaluation, judge verdicts), screenshot-ready for the tool paper.
- MILESTONE4 (harness DONE, first two live sweeps run 2026-07-08/09; open: full gold
  set authoring, judge FA/FR labeling, full-benchmark run, variance study)
  Evaluation harness plus gold set plus ablations.
- Deferred to post-thesis / v2.1: GPAI deep extraction, standards mapping (TAIR),
  full-Act deep extraction, the trust/HCI study.

Paper mapping (RES-3): MILESTONE1 to MILESTONE3 produce the tool/method paper (RE or SE venue);
MILESTONE4 produces the empirical ablation paper (empirical SE venue); together they
feed the integrative journal article. A legal-informatics paper (deontic
extraction plus reified alignment) and a trust/HCI calibrated-reliance study are
stretch, not on the critical path.

## 15. Highest-risk components and open decisions

Highest-risk components (evaluate explicitly, do not fold into general numbers):
- Evidence evaluation (does artifact X satisfy requirement Y) is the most novel
  step and the least de-risked by prior work; the siblings do generation and
  mapping, not evidence evaluation, so there is no external accuracy baseline.
- Applying the Omnibus amendments to the base text deterministically is fiddly.
- The end-2026 timeline is tight even scoped; protect MILESTONE1 to MILESTONE3, the tool paper,
  and one evaluation paper.

Open decisions:
- OPEN-JUDGE: RESOLVED 2026-07-08. OpenAI generator plus an independent
  non-OpenAI judge (Anthropic Claude); see Section 7.
- OPEN-VENUE: exact target venue and deadline per planned paper.
- OPEN-LICENSE: RESOLVED 2026-07-23. Server and all code AGPL-3.0-or-later
  (LICENSE at the repo root); graph metadata CC BY 4.0
  (data/graph_dumps/LICENSE); EU legal text under EU reuse terms (no ownership
  claimed, quotes byte-exact); ALTAI redistribution still needs its license
  check before the ethics layer ships ALTAI items (task C2).
- OPEN-STANDARDS: standards mapping (TAIR) deferred to v2.1.

Sources to verify before the thesis (see references.md [VERIFY] tags): the
Omnibus final OJ citation, the Institutional Grammar primaries (not in the register; REF-14c is Liga and Palmirani, see DEC-03), the
exact XTRAREG and Galli metrics, AIRO's canonical URL, and the AI Act Evaluation
Benchmark coverage.

## 16. Traceability matrix (decision, grounding, defense, verify)

Per decision: grounded_by, a one-sentence viva defense, and verify_in_code
(where an auditor or the agent confirms it was built). Modules carry
`@implements` and `@grounded_by` tags; see Section 17.

Two kinds of decision (stated 2026-11-02, card B180, on Jose's word; the
rule is AGENTS.md's grounding bar): a research or empirical MUST carries
grounded_by with at least one PEER, STD or OFF source, and a PRE, PROJ or
PRAC source may only support it (DEC-03 to DEC-12, DEC-19, DEC-26, DEC-27);
an engineering MUST (determinism, reproducibility, security, performance,
serving, naming) is labelled "Engineering MUST" or "engineering decision",
claims no literature grounding, and may name sources that bear on it as
"corroborated by" without claiming they ground it (DEC-01, DEC-02, DEC-13 to
DEC-18, DEC-20 to DEC-25, DEC-28 to DEC-32). The thesis presents the first kind
as grounded design and the second as engineering practice, never the other
way round.
Amended 2026-12-01 (B187, DEC-34): DEC-33 is of the second kind (it is
labelled "Engineering decision" and needs no literature grounding), and
DEC-34 of the first (it carries grounded_by ADD-171, an OFF source, and is
not labelled an engineering decision).
Amended 2026-12-01 (B191, DEC-35): DEC-35 is of the first kind (it carries
grounded_by ADD-148 and ADD-171, OFF sources); its freeze rule is the owner's
decision on how the prompt changes and claims no literature grounding.

- DEC-01: Layer 1 parsed deterministically, no LLM. Engineering MUST (determinism,
  reproducibility, no-silent-degradation, Section 13); corroborated by REF-27, REF-08.
  Defense: the authoritative structure must be deterministic and reproducible;
  LLMs also hallucinate legal hierarchy, so no model touches Layer 1.
  verify: src/parse_legal_structure/ has no model calls; tests assert 119/180/14
  for the Act in force (tests/integration/test_acceptance_in_force.py) and
  113/180/13 for the 2024 parse (tests/integration/test_acceptance_m1.py).
- DEC-02: cross-references resolved by rule first. Engineering MUST (determinism);
  corroborated by REF-26, REF-29.
  Defense: references are exact pointers, so rule resolution is deterministic;
  references and conditionals are also the highest-error zone for LLMs.
  verify: src/resolve_crossrefs/ rule pass plus AMBIGUOUS queue; crossref test.
- DEC-03: NormativeStatement first-class; norms extracted per operative sentence
  within a paragraph or point, with the Article as context; slots named after
  the Institutional Grammar. grounded_by REF-11, REF-12 (thesis refs/notes/REF-11.md
  q5 to q9 and REF-12.md q5 to q11, written 2026-11-02, card B162): both papers
  decompose the regulation into its paragraphs, isolate the sentence carrying
  the modal as the object of analysis (so an Article holds many obligations),
  and represent an obligation as a deontic construct with recurring elements
  (deontic modality, addressee, predicate, target, specifications,
  pre-conditions, beneficiary); REF-12 also gives the model the whole Article
  and the cited paragraphs as context and reports that the sentence-level
  focus improves classification. What neither paper grounds, stated here as
  the project's own choices (B162): (a) the slot names after the Institutional
  Grammar (Attribute, Deontic, Aim; Crawford and Ostrom 1995): neither paper
  names it, both rest on legal theory and analytical philosophy; REF-13 (PRE)
  cites the Institutional Grammar Tool and supports but cannot ground; the
  correspondence (addressee to Attribute, deontic_type and modal to Deontic,
  action, object and conditions to Aim) is this project's alignment of two
  schemes that overlap element by element; (b) the split of one sentence into
  several norms when it lists duties or parties (extract_norms v7): both
  papers analyse one sentence as one obligation, and REF-12's "one or more
  obligations/prohibitions of action" once the addressees are identified is
  the nearest statement, made about obligations of being; (c) the exceptions
  slot, which neither paper has, and the absence of their beneficiary and
  specifications elements. Until 2026-11-02 this line read "NormativeStatement
  first-class, Institutional Grammar. grounded_by REF-11, REF-12, REF-13", with
  no note quoting either paper on the decomposition.
  Defense: deontic-KG practice; an article holds many norms.
  verify: src/extract_norms/ emits norm nodes; norm_extraction test.
- DEC-04: actor inferred via Article 16, canonicalised. grounded_by REF-11, REF-12.
  Defense: multi-party texts cause object/actor misidentification.
  verify: src/canonicalize/ actor table; actor_inference test.
  Amended 2026-10-09 (B145, DEC-27): the closed table is
  schema/act_parties.json, the Act's parties; src/canonicalize/canonicalizer.py's
  canonicalize_actor reads it through tere4ai.act_parties.place; the 13-value
  table is gone.
- DEC-05: reified AlignmentAssertion nodes. grounded_by REF-24, REF-21, REF-10.
  Defense: a mapping is an auditable claim, not law; store-portable.
  verify: src/align_hleg/; query for accepted mapping without evidence returns zero.
- DEC-06: dual/triple judges. grounded_by REF-16, REF-24, REF-27.
  Defense: unjudged legal grounding is only 50 to 68 percent correct.
  verify: src/judge/ three entry points; runtime_grounding test asserts no answer without a verdict.
- DEC-07: OpenAI generator, independent non-OpenAI judge (decided 2026-07-08).
  grounded_by REF-24, ADD-84, ADD-85, ADD-126; ADD-91 (PRE) supports (the
  three ADD sources attached 2026-11-02, card B180, on Jose's word; their
  quote-checked notes are in the thesis repository, refs/notes/). What each
  grounds: ADD-84 (Panickssery, Bowman and Feng, NeurIPS 2024), an LLM
  evaluator that recognises its own text scores it higher, the self-preference
  result that a same-family judge would import; ADD-85 (Ye et al., ICLR 2025),
  twelve measured bias types in LLM judges, self-enhancement among them, and
  the authors' recommendation to separate generator and judge; ADD-126 (Goel
  et al., ICML 2025), models that err alike undermine each other's oversight,
  so a held-out judge of another family is a comparison, never a neutral
  control (the reading spec F takes for its hypotheses); ADD-91 (Spiliopoulou
  et al., preprint), family bias measured with quality held fixed, supporting
  only. Until 2026-11-02 the line read "grounded_by REF-24" alone while these
  sources were cited in spec F and the threats register.
  Defense: same-family judge failure modes correlate; an independent judge
  family strengthens the control and the thesis claim.
  verify: eval/config_evaluated.yaml records generator and judge models.
- DEC-08: calibrated vocabulary, never "compliant". grounded_by REF-16, and the
  legal non-goal (Section 0). Defense: measured grounding limits and the legal
  caveat make any certified-compliance claim unsupportable.
  Scope (decided 2026-07-21, characterization corrected 2026-07-30): the ban
  covers all system-generated fields, including model-generated backlog
  titles. Exempt fields fall in two categories: (a) byte-exact
  quotes-of-record (frozen source span text and corpus or evidence quotes),
  preserved byte-for-byte because that is the traceability guarantee; and (b)
  normalized deontic extractions (norm action and object, DEC-03), exempt as
  extracted regulatory content carrying the regulator's vocabulary but NOT
  asserted byte-exact. Exempt fields are structurally marked via
  VERBATIM_QUOTE_FIELDS in mcp_server/tools.py and are never presented as a
  system verdict.
  verify: MCP output enum lacks compliant/certified; no_compliance_claim test;
  tests/unit/test_banned_term_scope.py encodes the scoped contract.
- DEC-09: Neo4j primary plus RDF export. grounded_by REF-21, REF-22, REF-08, REF-25, REF-23.
  Defense: edge-native provenance and a reject-not-infer task fit property graphs.
  verify: graph_store/ uses Neo4j; rdf_export_roundtrip test.
  Added 2026-10-13 (correction): the tools serve from the published JSON
  dumps, not from Neo4j; Neo4j holds a build at publication, where the
  post-load gates run, and the RDF export is a script run by hand. See
  Section 5, the entry of the same date.
- DEC-10: full structural mirror, deep only on high-risk core. grounded_by
  REF-17, REF-15, ADD-24.
  Defense: value and benchmarks concentrate on the high-risk regime.
  verify: coverage_report shows full Layer 1, Layer 2/3 only on Section 10 set.
- DEC-11: reuse open benchmark plus sibling baselines. grounded_by REF-15, REF-16, REF-17.
  Defense: an open benchmark covers our tasks; siblings are the baselines.
  verify: eval/ loads REF-15; src/tere4ai/eval/strategies.py implements the
  vector-RAG and no-judge baseline conditions.
- DEC-12: Omnibus modelled as an amending, versioned source. grounded_by REF-02, REF-04.
  Defense: it is adopted and changes the in-force text and the dates.
  Amended 2026-10-03 (B132, DEC-23): the Omnibus is no longer kept apart
  from the base text. Layer 1 is the Act as amended, and the Omnibus
  SourceDocument records the merge (merged_into_base true, merged_on,
  marker_list_sha256); the parse enforces the checks and gate PUBLICATION_GATE6 verifies
  the build's record of them.
  verify: SourceDocument for COM(2025)836 with AMENDS/HAS_VERSION;
  tests/unit/test_sources.py, tests/unit/test_in_force_build.py.
- DEC-13: feature elicitation splits fact extraction from decision (added
  2026-07-09). Engineering MUST (the trust split of Section 0: the LLM never
  decides classification); corroborated by REF-17, REF-16 and, since
  2026-11-02 (B180), ADD-112 (selective classification: an answer is a label
  or a reject, never a guess).
  Defense: free-text inputs need facts extracted before rules can run; the
  elicitor emits only schema-valid facts with textual support, omits unknowns,
  and never outputs a risk category, so the deterministic ladder and its
  missing_facts guard stay the sole decision path. Since prompt v6 (B10,
  2026-10-02) the textual support is checked by code: each fact, true or
  false, keeps only with a quote of at least three words that is found in
  the description as whole words (character identity after collapsing
  whitespace runs, no case folding, a match starting and ending at a word
  boundary); any other fact is dropped and named (the answer's dropped list
  and missing_facts), a field the model sets to null or to an empty list is
  unknown and removed without a dropped entry, and the answer carries each
  kept fact's quote with its offsets. Code checks that the words are there;
  a person judges whether they support the fact.
  verify: src/tere4ai/elicit_features/ never outputs a classification; flags
  without textual support omitted; elicitor.elicit drops an unquoted fact
  (tests/unit/test_elicit_features.py); elicitation-vs-abstention measured in the
  ablation artifacts (eval/results/FULL_RUN_ANALYSIS.md, docs/variance_study.md;
  earlier sweep in eval/results/RUN2_ANALYSIS.md).
- DEC-14: FRIA applicability (Article 27(1)) decided by a deterministic rule,
  never a model (added 2026-07-20). Engineering MUST (the same trust split as
  DEC-13); the rule mirrors the operative sentence of the frozen source text
  (REF-01); corroborated by REF-30, whose rule-based checker also treats FRIA
  applicability as form-decidable.
  Defense: Article 27(1)'s trigger is a closed set of structured facts (the
  Article 6(2) route, the Annex III point 2 exception, the two deployer
  categories, Annex III points 5(b) and (c)), so applicability is
  rule-decidable; only the obligation's applicability is decided, never the
  assessment's content (scope decision 2026-07-20: TERE4AI will not generate
  FRIA content), and unsettled facts yield "unknown" with each missing fact
  named, including a pending Article 6(3) derogation candidacy. The
  application date rides on the block as data (applies_from), never as
  control flow. Amended 2026-10-04 (B132): the date is Article 27's row of
  the reviewed table of Article 113 as amended (application_dates.py,
  point (c)(i)), the table every classification and requirement group
  reads.
  Added 2026-10-02 (B125): on a limited_risk or minimal_risk answer, an
  unknown Annex III fact that could make Article 27(1) apply keeps the
  answer unknown and is named in the block's missing_facts (the point 2
  area is excepted by Article 27(1); other areas whose trigger is the
  deployer count only until the deployer is known to be neither category;
  points 5(b) and 5(c) count for any deployer); the level, the status and
  the envelope's missing_facts do not change. Widened the same day (B125
  final review, R5): the same reading holds on a high_risk answer through
  the Article 6(1) route only or in the point 2 area only, once the point
  5(b) and 5(c) facts are known false.
  verify: src/tere4ai/mcp_server/fria.py (no model imports); classify answers
  carry the fria block and get_applicable_requirements passes it through;
  tests/unit/test_fria.py.
  Amended 2026-11-26 (B185, DEC-33): the block never counts a point that
  rests on the area as a confirmed area. When the level rests on the area
  alone it answers unknown, with a sentence that names the area and its
  unknown listed uses (FRIA_AREA_ALONE_REASON), before any other reading;
  beside a proven Article 6(1) route it answers as for that route when the
  point is 2 and unknown otherwise (FRIA_AREA_BESIDE_ARTICLE_6_1_REASON).
  Every cause of review the classification holds is named, the area first,
  and never a cause it does not hold (DEC-33, ruling R6); a candidacy holds
  the block at unknown only when article_6_3_exception_candidate is true,
  so an unknown candidate does not. The unacceptable_risk branch answers
  unknown for an area conflict as for a fact conflict. A refused input
  carries fria null, no block, where the text above and the block of its
  day gave a block on every answer. On limited_risk and minimal_risk
  answers the reading of B125 above stays. Tests:
  tests/unit/test_review_causes.py and tests/unit/test_area_reading.py.

- DEC-15: requirement-to-code traceability for consumer projects, stored in
  the code and generated on demand, never hand-maintained (added 2026-08-24).
  Engineering MUST (traceability and no-silent-degradation, Section 13; the
  same generated-record rule as Section 17); corroborated by ADD-14 (the
  traceability problem) and ADD-15 (trace links decay unless maintained with
  the artifact they describe).
  Defense: a consumer marks code with `@implements: <norm-id>` tags; the link
  lives in the code so it moves with refactors and shows in diffs, and the
  requirement-to-code matrix is generated per call by joining tags against
  the graph, so it cannot drift. Scanning is client-side (the server never
  reads a consumer filesystem, Section 8); the server validates every cited
  id against the judge-accepted set, so tags citing review-queue, rejected,
  or invented ids are reported and never joined, preserving the review
  queue's exclusion guarantee. A trace is a developer claim, not evidence:
  rows say traced or untraced, never an evidence status, and the evidence
  path remains evaluate_project_evidence (DEC-08 ladder).
  verify: src/tere4ai/mcp_server/trace_code.py and src/tere4ai/trace_scan/
  (no model imports); trace_implementation MCP tool in server.py;
  tests/unit/test_trace_code.py.

- DEC-16: every build command writes an execution record; a frozen
  campaign's decisions are materialised once into a reference file;
  publication writes the chain record only after the post-load gates and
  activation is explicit (added 2026-09-19, revised 2026-09-20; spec G
  D-G20, D-G21, D-G27 in the private research repository). Engineering
  MUST (reproducibility, traceability, no silent degradation, Section 13);
  corroborated by ADD-20 (PROV activities link used entities to generated
  entities) and REF-27.
  Defense: a build in progress has no build id, so it is named by a stable
  record id holding one execution record per command attempt (run id, the
  steps covered, start, end, heartbeat, inputs and outputs by digest,
  models, prompt hashes, sampling, usage, counts, one outcome per gate);
  checkpoint lines carry the run id and a resume validates the inputs and
  configuration it inherits; an expired heartbeat is reported as liveness
  unknown, never as failed; the dump slug is an alias resolving to the
  newest record; a published record is frozen and later work continues as
  a descendant. Human decisions enter the graph through
  scripts/materialize_reference.py, which applies a freeze's decisions
  exactly once (apply_decisions then canonicalize_norms) into a new file
  whose build block records the freeze manifest's identity and coverage,
  after checking the manifest against its typed schema, its digest and
  the build the freeze was taken on; the pristine dump is never edited and
  nothing is overwritten. publish_layer23 binds every human-gated layer to
  exactly one freeze manifest, verifies that the alignments were computed
  over the norms file it is given, runs the gates, records the Neo4j
  target as loading, loads, runs the post-load gates, and only then writes
  build_chain_<id>.json (published_at, per-gate outcomes, gating per layer,
  the whole-build label llm-gated or human-adjudicated, or none for an
  intermediate or partial build) and publications/<id>.json; several
  manifests enter the chain id order-independently.
  Publication also gives the build its build number (added 2026-09-27,
  spec G D-G50 in the private research repository): under a numbering lock
  taken after the post-load gates, 1 above every number held by the build
  records, the counter build_records/numbering.json, the publication
  manifests and the chain records of the dump directory, refused when the
  counter is absent and one of them cannot be read; the publication is dated
  under the same lock, and the number is written into the chain record, the
  frozen record and the manifest, never reused and never changed. A chain a
  record already published is refused again even when its chain record or
  manifest is gone. Numbers are per dump directory; the chain records and
  manifests that carry them are tracked, so a lost build_records/ never
  lowers the next number. The builds list row carries the number, the build
  id and manifest_present (derived, beside served).
  BUILD_CHAIN_CURRENT.txt records the latest publication and selects
  nothing; scripts/activate_build.py
  verifies the publication's files and writes the activation pointer; the
  facade (at startup) and the MCP server (once per tool call) load through
  one loader and serve the pointer's build, a drifted file refusing
  service. GET /api/builds and GET /api/builds/{ref} serve the records per
  request, every field marked recorded, derived or unavailable with a
  reason, with an observation time; builds made before this decision are
  synthesised from their artefacts with nothing invented, matched to a
  chain record by their full input set. Contract with the dashboard:
  schema/json_schemas/build_record.schema.json and
  tests/fixtures/build_records/. Tests: tests/unit/test_build_record*.py,
  test_checkpoints.py, test_parse_cli_record.py, test_materialize.py,
  test_publish_layer23.py, test_publication.py, test_present.py,
  test_builds_routes.py, test_build_numbers.py,
  test_write_publication_manifest.py.

- DEC-17: every measurement run of the Evaluate steps E1 (judge error
  rates) and E6 (benchmark, ablations, variance) writes one immutable
  evaluation record, and the July 2026 measurements are presented as
  legacy records that state only what their files state (added
  2026-09-23; spec G D-G33, D-G34, D-G39, D-G44 in the private research
  repository). Engineering MUST (reproducibility, traceability, no silent
  degradation, Section 13); corroborated by ADD-20 (PROV activities link
  used entities to generated entities) and REF-27.
  Defense: a measurement the record cannot tie to the exact files it
  measured cannot be a thesis figure. Each record names the step and the
  kind of act, the command line with key material scrubbed, start and
  end, origin (recorded, legacy) and outcome (completed, partial, failed)
  as two fields, the digests of every file read plus the publication
  observed at start, the models with prompt versions and hashes, the
  sampling and usage, the strategy, metrics and code versions, the
  outputs by digest with an immutable copy of their bytes (the harness
  and the ablation runner overwrite deterministic filenames), and the
  relations to other records (a repeat, a resume, a comparison, the
  sample id of the E1 acts). E1 is three recorded acts: the draw under an
  immutable sample id, refusing to overwrite any existing sheet without
  --force; the label act, recording who labelled each item and when; the
  analysis over the exact labelled bytes, with rates per judge kind and
  pooled, null on an empty denominator, worded "sample estimate",
  unweighted by decision with each stratum's population and sample
  counts beside them (spec G D-G82 (10)). Two free read-only routes
  serve the records grouped by build identity; an
  unreadable file is its own row and an outage is an outage, never an
  empty list. The builds list carries the lineage relationships the
  dashboard joins on, and the units and trace routes carry the judge
  run's completed time and prompt hash where the dump records them.
  Consequence: eval records live under data/graph_dumps/evaluation_records/
  (git-ignored like the build records); the compatibility files keep
  being written where they are; metrics.judge_error_rates returns None
  on an empty denominator (METRICS_VERSION metrics.v2).

- DEC-18: the classification answer says "not known" for a prohibition it
  cannot settle, and a high-risk answer keeps its Article 50 duties (added
  2026-10-01; extended 2026-10-02, B123; thesis tasks B36.1 and B36.2,
  brief sdd/2026-10-01-B36-classifier-answer/brief.md in the private
  research repository). Engineering MUST (no silent degradation, Section
  13; the same missing_facts discipline as DEC-13 and DEC-14; corroborated
  since 2026-11-02 (B180) by ADD-112, selective classification: an answer is
  a label or a reject, never a guess); the rules
  mirror the frozen source text (REF-01): Article 5(1) points (a) to (h)
  with their statutory qualifiers, and Article 50(6), under which the
  transparency obligations "shall not affect the requirements and
  obligations set out in Chapter III"; the Omnibus points (ba) and (bb)
  are grounded in the amending source (REF-02, DEC-12), cited as today
  through its SourceDocument with the applies-from date as data.
  Defense: false and unknown do not mean the same thing, and a reader of
  `prohibited: false` beside an unresolved Article 5 fact is told
  something the rules never established. Each Article 5 path is resolved
  on its own: proven (its flag true, for point (h) both
  real_time_remote_biometric_public and law_enforcement_use true, and,
  where the point has an exculpating fact, that fact known and not
  exculpating), ruled out (its flag false, for point (h) either fact
  false; or its exculpating fact known and exculpating), or unresolved (a
  fact it needs is missing). An exculpating fact rules out a path whose
  flag is absent only where it is the statute's complete element: points
  (a) and (b) (causes_significant_harm false), (c)
  (social_score_detrimental_treatment false), (f)
  (emotion_recognition_medical_or_safety true) and (h)
  (rtrb_strictly_necessary_authorised true); the point (d) and (g)
  exception facts do not, because their definitions were wider than the
  Act's exceptions (Codex review of this decision, finding 2) and an
  answer of "no" must not rest on them, and points (e), (ba) and (bb)
  have no exculpating fact. `prohibited` is true when a path is proven,
  null when none is proven and any is unresolved, false only when every
  path is ruled out; the rejected-input answer, where no rule ran, gives
  null. The same resolution decides the existing status lowering and the
  uncertain exit, so an answer never says false beside "unknown
  prohibition-relevant flags". null rather than a string, so a client that
  tests the field for truth reads unknown as "not known to be prohibited",
  never as "prohibited"; a reader still shows null as unknown, never as
  no. The Article 6(1) route is resolved the same way (B123, 2026-10-02;
  spec G D-G59 in the private research repository): proven when
  annex_i_covered_product and third_party_conformity_assessment_required
  are both true, ruled out when either is known false, open otherwise; an
  open route's unknown fact is named in missing_facts on every exit but
  the rejected-input one (the third-party assessment only once the product
  is known to be covered by Annex I), turns the last exit to uncertain
  instead of minimal_or_none, and lowers the Article 50 exit's status; a
  medical or safety component with the Annex I fact unknown holds the
  answer at uncertain only while the route is open.
  "uncertain" is an assessment state (facts the rules need are missing),
  never a legal risk level. The answer carries `transparency_duties` on
  every exit: the Article 50 paragraph nodes whose trigger fact is true,
  listed on every exit except the prohibited and rejected-input ones,
  where it is empty (an empty list means none triggered by a known fact,
  never ruled out). A listed paragraph is triggered, not proven: the
  paragraphs' own exceptions (an interaction obvious to the person,
  assistive editing, uses authorised by law to detect, prevent,
  investigate or prosecute criminal offences in 50(1) and 50(2), uses
  permitted by law to detect, prevent or investigate criminal offences in
  50(3)) and paragraphs 4 and 5 are not decided by the
  rules, and the answer says so in legal_status_notes. The triggers are 50(1)
  interaction with natural persons, 50(2) synthetic content, and 50(3)
  emotion recognition or a biometric categorisation system. Biometric
  categorisation is three facts, one per provision, each defined in the
  schema and the elicitor by the Act's own words (Jose, 2026-10-01):
  biometric_categorisation_system (Article 3(40); the 50(3) trigger), a
  fact for categorisation by sensitive or protected attributes (Annex III
  point 1(b); a high-risk rule beside point 1's others), and the existing
  biometric_categorisation narrowed to the traits Article 5(1)(g) lists.
  The point (d) and (g) exception facts are redefined by the Act's text
  ("directly linked to a criminal activity"; labelling or filtering of
  lawfully acquired biometric datasets, or categorising of biometric data
  in the area of law enforcement), and the elicitor's prompt takes a new
  version (v5). Since v6 (B10, 2026-10-02) the prompt quotes no provision
  by hand: each provision it shows is the node text of the build the call
  is served on, read from the graph at call time after its source span is
  verified against the frozen snapshot, and a provision that does not
  resolve stops the call before any model call. risk_category
  keeps its values: transparency_only stays reserved for Article 50
  without high-risk. An absent Article 50 trigger fact is named in
  missing_facts on the high-risk and minimal exits without changing the
  status or the category (Jose, 2026-10-01: "Keep minimal, name the
  fact"). get_applicable_requirements keeps serving the whole Article 50
  group to every high-risk system: the triggers do not cover every
  paragraph (50(4), 50(5)), so the requirements stay on the conservative
  side and the answer's list is the side triggered by known facts.
  verify: src/tere4ai/mcp_server/classify.py (per-path Article 5
  resolution, _unresolved_article_6_1_facts, transparency_duties);
  tests/unit/test_classify.py (the six cases of the brief, the
  ruled-out-by-exculpating-fact cases and the B123 cases);
  CHANGELOG.md names the contract change.
  Amended 2026-11-26 (B184, DEC-32): DEC-32 amends this decision for
  point (h). Point (h) reads law_enforcement_purpose (Article 3(46)) in
  place of law_enforcement_use, which left the schema: it is proven with
  real_time_remote_biometric_public and law_enforcement_purpose both true
  and the strict-necessity carve-out known false (unknown, it is pending
  and named, as before), and ruled out when either fact is known false or
  the carve-out is known true; with the
  biometric fact true and the purpose unknown the answer is marked for
  human review and names the purpose. When point (h) is the only
  prohibition that fired, its legal_status_notes line and the applicable
  requirements' message carry the point (h) sentence of DEC-32; the text
  above, which names law_enforcement_use, is the reading of its day.
  Amended 2026-11-26 (B185, DEC-33): Article 50(4) is decided by two facts,
  one per duty: generates_deep_fake (Article 3(60), cited
  eu-ai-act:article-50:paragraph-4) and generates_public_interest_text
  (cited eu-ai-act:article-50:paragraph-4:subparagraph-2); each answers no
  for a use authorised by law to detect, prevent, investigate or
  prosecute criminal offences, the text also under human review or
  editorial control with a person's editorial responsibility, and a deep
  fake in an evidently artistic, creative, satirical, fictional or
  analogous work answers yes, since only the manner of the duty changes.
  A true fact is a trigger of limited_risk like the other Article 50
  facts, and the triggers above gain the two. The words "triggered by a
  known fact" and "paragraphs 4 and 5 are not decided by the rules" above
  are of their day: transparency_duties lists the paragraphs or
  subparagraphs triggered by a fact that is true, and the note says so and
  leaves only paragraph 5 and the exceptions of 50(1) to 50(3) outside the
  rules. An absent trigger fact is named on every exit on which Article 50
  can apply, the limited_risk exit and the undetermined exits included,
  and still leaves a minimal_risk answer as it is; it is not named on a
  refused input, the unacceptable_risk exit or a Section B product
  Article 2(2) limits. get_applicable_requirements still serves the whole
  Article 50 group to every high-risk system; of the paragraphs the
  triggers do not cover, 50(5) remains.
  Amended 2026-11-27 (B185, DEC-33, ruling R9 of the card): the words above
  "the third-party assessment only once the product is known to be covered
  by Annex I" state ruling R1 of B123, which R9 replaces. While
  annex_i_covered_product is unknown, third_party_conformity_assessment_required
  is named too, in the form and tag of the Article 6(1) facts
  (ARTICLE_6_1_THIRD_PARTY_UNKNOWN_FACT), wherever answering it false, which
  rules the route out (R4), changes the answer: on the undetermined exits
  where the answer would then be limited_risk or minimal_risk, and on the
  limited_risk exit where the open route is the only cause of review, so the
  status would be settled. R1 rested on the premise that the assessment
  "decides the route only once the product is known to be covered", untrue
  since R4; the owner's rule on card B185, "An absent fact is never a silent
  no", is later. The line of the same fact once the product is covered by
  Annex I is unchanged and never stands beside the new one.

- DEC-19: every operator obligation or prohibition among the norms, and
  every generated control, carries its requirement type, functional,
  quality or process, the types of ISO/IEC/IEEE 29148:2018 clause
  5.2.8.3; the judges record their view of the type and never gate on it
  (added 2026-10-01; thesis task B65, brief
  sdd/2026-10-01-B65-requirement-type/brief.md revision 3 and its
  rulings file progress.md in the private research repository; thesis
  task B4 folded into the same prompt version). Research claim (the
  thesis reports the Act's obligations and the generated controls by
  type): grounded_by ADD-54 and ADD-55 (STD) and ADD-56 (PEER); ADD-57
  (STD) and ADD-58 (OFF) support; ADD-11 links regulatory rules to
  software requirements.
  The types. One field, requirement_type, holding three of the examples
  of the requirements type attribute in 29148 clause 5.2.8.3 ("Examples
  of the requirements type attribute", printed pp. 15 and 16, ADD-54).
  The clause gives examples, not a closed list; this project uses three:
  functional: "Functional/Performance. Functional requirements describe
  the system or system element functions or tasks to be performed by the
  system." (p. 15); the vocabulary standard defines a functional
  requirement as "1. statement that identifies what results a product or
  process shall produce 2. requirement that specifies a function that a
  system or system component shall perform" (ADD-55, 3.1704, p. 195).
  Here: the AI system or one of its elements shall perform a function or
  produce a result (Article 12(1): the system technically allows the
  automatic recording of events).
  quality: the type 29148 names Quality (Non-Functional) Requirements,
  whose entry reads "Include a number of the 'ilities' in requirements to
  include, for example, transportability, survivability, flexibility,
  portability, reusability, reliability, maintainability and security."
  (p. 16); 24765 defines a quality requirement as a "requirement that a
  software attribute be present in software to satisfy a contract,
  standard, specification, or other formally imposed document" (ADD-55,
  3.3287, definition 1, p. 364). Here: the system or its data shall have
  a property or meet a level (Article 15(1): accuracy, robustness and
  cybersecurity; Article 10(3): data sets that are relevant and
  sufficiently representative). Applying the definition, which speaks of
  "a software attribute" present "in software", to the training,
  validation and testing data is this project's reading beyond the
  source.
  process: "Process Requirements. These are stakeholder, usually
  acquirer or user, requirements imposed through the contract or
  statement of work." (p. 15). Here: the obligation constrains the
  operator's activities, organisation or records rather than the AI
  system or its data, as project requirements "constrain the project
  that constructs the software." (ADD-57, Software Requirements 1.3,
  p. 1-3), extended to the operator's activities after development
  (deployment, use, monitoring, reporting): Article 17's quality
  management system, Article 19's keeping of the logs, Article 72's
  post-market monitoring. The clause's sentence that process
  requirements include compliance with national, "state or local laws,
  including environmental laws, administrative requirements,
  acquirer/supplier relationship requirements and specific work
  directives." (p. 16) is not read as making every legal obligation a
  process requirement: the type follows what the obligation constrains,
  not where it comes from.
  Process is a peer of functional and quality, never a kind of
  non-functional: "As project and process requirements are conceptually
  different from system requirements, they should be distinguished at
  the root level and not in a sub-category such as non-functional
  requirements." (ADD-56, Glinz, section 4.2, p. 24); SWEBOK V4.0a's
  "Figure 1.2. Categories of Software Requirements" (ADD-57, p. 1-4)
  places project requirements beside product requirements at the root.
  The Commission's standardisation request for the Act separates
  "requirements applicable to high-risk AI systems or process
  requirements" (ADD-58, Annex II, section 1, p. 4); it is cited for that
  separation only, since it splits by provision and not obligation by
  obligation as this decision does. 29148's other examples are read as
  follows: interface as functional; usability and human factors as
  quality. On screen: "functional", "quality (non-functional)",
  "process".
  Scope. A norm carries a type when it is an obligation or a prohibition
  whose source unit is in a requirement group
  (src/tere4ai/mcp_server/requirements.py _is_requirement_group: not
  Articles 5 to 7, not the annexes) and whose actor, explicit or inferred
  (DEC-04), is an operator: one of the actorRole values provider,
  deployer, importer, distributor, authorised_representative,
  product_manufacturer, operator_general and unspecified_needs_review
  (norms.schema.json). (Amended 2026-10-09, B145, DEC-27: from
  extract_norms v5 the condition reads the addressee's value of
  schema/act_parties.json: the six AI Act roles and the two sentinels,
  operator_general and unspecified_needs_review; an addressee the list
  cannot place is unsettled and in scope; a norm addressed to an
  authority, a body, an institution or a person carries null. Runs under
  v1 to v4 read the condition as written above, frozen in
  src/tere4ai/extract_norms/scope_first_reading.py, because the scope is
  applied to the candidate before the judge sees it.) A norm carries null, shown "not an operator
  requirement", whatever the extractor proposed, when it is not an
  obligation or a prohibition (a definition, a right, a permission, an
  exemption), when its source unit is outside the requirement groups, or
  when it is addressed to someone who is not an operator: the
  commission, the ai_office, a member_state, a notifying_authority, a
  market_surveillance_authority, a notified_body, or an affected_person. The field is nullable in norms.schema.json, so
  an extractor reply that omits it is never dropped for that reason
  (today a schema failure drops the norm).
  Reading a norm. By the outcome the obligation constrains, not by its
  main verb: obligations that require the system to be designed and
  developed so that an outcome holds (Articles 13(1), 14(1), 15(1)) are
  typed by that outcome, not by the verb. A required level of a function's output is quality when
  the obligation is about the level (Article 15(1)). A duty to draw up,
  keep, update or submit documents or logs is process (Articles 11(1),
  18, 19, 47, 49); a required content of what is delivered with the
  system (the instructions for use, Article 13(2) and 13(3)) is
  functional, a result the product shall produce (24765 3.1704,
  definition 1). A typed norm has exactly one type; an obligation that
  mixes a system function and an operator process takes the type of the
  outcome it mainly constrains, and the annotators' agreement (spec G in
  the private research repository) measures how often that is contested.
  Norms. The extractor proposes the type with the slots; the extraction
  judge records whether it agrees and, when it does not, its own type,
  in two fields beside its verdict. The type never changes acceptance:
  the verdict rests on the six checks of Section 7 as before, so the
  Layer 2 counts and the judge error rates keep measuring what they
  measured, and type agreement is reported apart. The two fields are
  optional for the verdict: a judge reply that omits them or gives an
  invalid value keeps its verdict, and the recorded view is null; on a
  norm whose type the scope set to null the judge records nothing. The
  recorded view is compared with the adjudicated human type of the
  matched norm (the Layer 2 adjudication, spec G in the private research
  repository) and reported beside the judge error rates (E1) as judge
  type agreement: Cohen's kappa and percent agreement over the in-scope
  matched norms. Both prompts carry the
  definitions above and move together to extract_norms v2 and
  judge_norms v2 (they share one version). The same v2 carries thesis
  task B4: the judge's input gains the verbatim text of the
  actor-inference source unit (DEC-04), so an inferred actor is judged
  against the paragraph it came from. The type is stored on the norm,
  loaded into Neo4j, served by get_applicable_requirements,
  explain_requirement and the facade's units list, and carried by the
  human review lists, so the annotators keep, edit or add it as one more
  closed slot.
  Controls. The backlog generator writes each control's own type, never
  copied from the norms it cites: from Article 19's process obligation
  (the provider keeps the logs) come a functional control (the logging
  subsystem retains records for six months) and a quality one (retained
  records resist tampering). The generator's input digest leaves out the
  norms' types, so nothing invites a copy; a control and its norms stay
  linked by norm_ids. _clean_items keeps a control whose type is missing
  or invalid, with null and a note; _group_items merges by norm set as
  today and the merged control keeps the first item's type. (Amended
  2026-10-12, B159: _group_items merges by the norm set and the
  requirement type together, so the functional and the quality control of
  the Article 19 example above stay two controls, as rule 8 of
  generate_backlog v2 asks; controls of one type citing the same norms
  still merge, the first one's title, description and type kept, its
  evidence unioned and the strictest priority, with a note; a control
  whose type is null merges only with another null-typed control on the
  same norms; the prompt does not change.) The runtime
  judge records its view of each control's type; the backlog's verdict
  does not depend on it. That view is optional in the same way: a reply
  that omits it or gives an invalid value keeps its verdict and records
  null, and on a control whose type is null the judge records nothing.
  It is compared with the specialists' yes or no on "Is the control's
  type right?" and reported beside the runtime judge calibration (E5). generate_backlog and runtime_grounding move
  together to v2; evaluate_project_evidence keeps evaluate_evidence v1
  and runtime_grounding v1, its version no longer shared with the
  backlog's.
  Inspection. Code inspection follows the norm's type: functional and
  quality norms offer it; a process norm offers none and states the
  evidence it needs. Code tags cite norm ids (DEC-15) and no control is
  traced, so neither a process norm nor any control offers inspection. The
  consumer dashboard's hand-made per-article kind is retired in favour of
  this field.
  Defense: the thesis frames the Act's obligations as requirements, so
  the classification it reports must carry the requirements engineering
  standard's definition, not the author's hypothesis the per-article kind
  rested on; the type is set per obligation, not per article, because
  articles mix types (Article 15(1) asks for a quality of the system,
  15(4) for technical and organisational measures that are partly the
  operator's process). Recording the judges' view without gating keeps
  every verdict and every measured judge error rate comparable with the
  checks they had, and makes type agreement a figure of its own.
  verify: schema/json_schemas/norms.schema.json (requirement_type,
  nullable, three values); prompts/extract_norms/v2.md,
  prompts/judge_norms/v2.md, prompts/generate_backlog/v2.md,
  prompts/runtime_grounding/v2.md; src/tere4ai/extract_norms/pipeline.py
  (the field kept, the scope applied, the inference-source text in the
  judge's input), src/tere4ai/graph_store/layer23.py,
  src/tere4ai/mcp_server/requirements.py, explain.py and backlog.py,
  src/tere4ai/judge/runtime_grounding.py; tests/unit/test_extract_norms.py,
  test_get_requirements.py, test_backlog.py, test_runtime_grounding.py
  and test_review_queue.py; CHANGELOG.md names the contract change.
  Added 2026-11-04 (B181, DEC-30): "generated control", "control" and
  "backlog" in this decision are the tailored requirement and the
  generation under the names of their day; since that day the tool is
  generate_tailored_requirements, its answer field is
  tailored_requirements (before items), judge_type_views keeps its name
  with one view per tailored requirement, and the runtime judge's view of
  the type is read under runtime_grounding v4 with generate_backlog v4
  (the prompt directories keep their names as record keys). The field
  requirement_type keeps its name on the norm and on the tailored
  requirement; the three types and the rules above do not change.

- DEC-20: the classifier's levels and its yes or no field are named as the
  Commission's risk pyramid names them, one name everywhere (added
  2026-10-02; thesis task B118, brief
  sdd/2026-10-02-B118-level-names/brief.md revision 2 and spec G D-G60 in
  the private research repository). Engineering decision (one vocabulary
  between the answer, the screens and the thesis; no rule changes). The
  stored values are unacceptable_risk, high_risk, limited_risk,
  minimal_risk and undetermined (facts missing, not a level; DEC-18),
  replacing prohibited, high_risk, transparency_only, minimal_or_none and
  uncertain; the answer's field prohibited becomes unacceptable_risk
  (true, false, null). Tokens a program reads (risk_category, the field,
  the rationale's rule names) carry the stored value; sentences a person
  reads (the FRIA rationale, the requirements messages, the status lines,
  errors, the tool description) carry the shown name: Unacceptable risk,
  High risk, Limited risk, Minimal risk, "Undetermined: facts missing"
  (src/tere4ai/mcp_server/levels.py LEVEL_NAMES, level_name). Limited risk
  means Article 50 transparency obligations apply and the system is
  neither prohibited nor high-risk on the facts given; the Commission's
  policy page now heads that box "Transparency risk" (the 2021 pyramid
  and practitioner tools say Limited). The benchmark's own labels (REF-15)
  are kept; BENCHMARK_RISK_MAP maps them to the new values. Result files
  written before the rename are read through LEGACY_LEVEL_VALUES only
  when marked so (--legacy-levels), so the July numbers reproduce; fresh
  answers are scored as given; old stored answers are not converted and
  an unknown value renders as not classified. The evaluation's shared
  prompts (eval/strategies.py: the system prompt every model condition
  sends, the item question the plain LLM and vector RAG conditions
  classify from) ask for the new values, a change to a B74 instrument
  made before B74. Defense: a reader met two vocabularies for one thing;
  the pyramid's names are those the Act's readers know.
  verify: src/tere4ai/mcp_server/levels.py (RISK_CATEGORIES, LEVEL_NAMES,
  LEGACY_LEVEL_VALUES, level_name), requirements.py, fria.py,
  report/render.py, eval/harness.py, eval/metrics.py (current_level),
  scripts/ablation_deepdive.py, scripts/variance_report.py and
  scripts/elicitation_error_report.py (the three --legacy-levels
  readers); tests/unit/test_classify.py
  (test_levels_are_the_pyramids_names), test_fria.py,
  test_get_requirements.py, test_report.py; CHANGELOG.md names the
  contract change.

- DEC-21: each norm's target_system_category names the part of the
  Act's rules the norm belongs to, by the category of AI systems those
  rules govern; a rule sets it from the norm's source Article or Annex,
  never a model, under every prompt version (added 2026-10-03; thesis
  task B124, brief sdd/2026-10-02-B124-target-system-category/brief.md
  revision 2, its rulings file progress.md and spec G D-G62 in the
  private research repository). Engineering decision (one closed set
  named after the Act's own scope terms, REF-01; it replaces a label the
  extractor wrote from examples, which grew to twelve values and null in
  the aborted run of 2026-09-01).
  The values: any_ai_system, "AI systems" as Chapter I, "GENERAL
  PROVISIONS", addresses them (Article 4: "Providers and deployers of AI
  systems shall take measures"); prohibited_ai_practice, Chapter II,
  "PROHIBITED AI PRACTICES"; high_risk_ai_system, Chapter III,
  "HIGH-RISK AI SYSTEMS", Annex III, "High-risk AI systems referred to in
  Article 6(2)", Annex IV, "Technical documentation referred to in
  Article 11(1)" with Article 11(1), Article 72 by its title and Article
  73 by its paragraphs 1, 9 and 10; article_50_ai_system, Chapter IV,
  "TRANSPARENCY OBLIGATIONS FOR PROVIDERS AND DEPLOYERS OF CERTAIN AI
  SYSTEMS". The value does not say which system a single paragraph talks
  about: Article 6(4) ("A provider who considers that an AI system
  referred to in Annex III is not high-risk shall document its
  assessment") is a high-risk classification rule, so its norms carry
  high_risk_ai_system; the addressee stays in the actor fields. Article
  3's definitions, those of general-purpose AI models included, are
  general provisions and take any_ai_system.
  The rule: one row per Article or Annex of the extraction scope
  (data/graph_dumps/core_nodes.txt, 30 ids, 424 source units of the Act
  as amended; 405 on the 2024 text; Article 4a joined with Chapter I's
  value under this rule, B132, 2026-10-04), each with
  the Layer 1 wording that decides it; the value is read from the
  Article or Annex segment of source_node_id, not from the Chapter
  edges. The pipeline sets it when it assembles a norm, after the judge.
  Under extract_norms v1 and v2 the extractor still writes a label, which
  the judge reads as before and the norm does not keep; extract_norms v3
  does not ask for it and the v3 judge's candidate does not carry it
  (judge_norms v3 is v2 under a new version line; the two share one
  version; v3 was the default and the version of record in
  eval/config_evaluated.yaml until B144, and DEC-26 makes v4 both). A norm
  on a unit outside the table carries null, counted as
  without_target_system_category in the extraction stats and the
  execution record; extending the scope means adding rows.
  The review apply step sets the rule value on a norm a person adds or
  replaces and refuses one on a unit outside the table. The judge's
  checks and verdict values do not change; the Layer 2 annotators never
  see or set the field; the judge label sheet no longer prints it. Old
  builds are not converted; readers pass the value through and nothing
  branches on it.
  Defense: a field a reader is shown needs a definition and a closed set;
  the Act's own titles give both, and a rule over the source Article
  gives every norm in the scope the same value on every run.
  verify: src/tere4ai/extract_norms/target_system_category.py
  (TARGET_SYSTEM_CATEGORIES, RULE_TABLE, category_for);
  schema/json_schemas/norms.schema.json (targetSystemCategory);
  prompts/extract_norms/v3.md, prompts/judge_norms/v3.md;
  src/tere4ai/extract_norms/pipeline.py and __main__.py,
  src/tere4ai/review_queue/apply.py, scripts/sample_judge_decisions.py;
  tests/unit/test_target_system_category.py (every core unit of the
  Layer 1 dump), test_extract_norms.py, test_extract_norms_cli.py (the
  mock-model command line run), test_review_queue.py,
  test_layer23_schemas.py, test_judge_sampling.py; CHANGELOG.md names the
  contract change.

- DEC-22: the public explanation of the MCP server has one source,
  docs/server/index.md, and its drift-prone parts are generated from the
  running server (added 2026-10-03; thesis task B90, brief
  sdd/2026-10-03-B90-public-source/brief.md revision 2 and spec G D-G65
  in the private research repository). Engineering decision (one text
  for every reader, kept equal to what a client is served; it needs no
  literature grounding, AGENTS.md grounding bar). What a client sees
  is read by starting the server over stdio with the official MCP Python
  SDK client: the connect-time instructions, the tool list (names,
  descriptions, annotations, input fields), and the answers of two free,
  deterministic calls, coverage_report (the notice and the answer
  fields) and classify_ai_system (the example call, made with the
  request the source itself shows). No model keys are passed in the
  server's environment, but a paid tool would read the repository's .env
  when called, so the guard is the client: after the tool list is read,
  every call goes through a wrapper that records it and refuses, before
  sending, any tool that is not one of those two or is not served with
  openWorldHint false. These
  fill marked regions of the source and the tool reference
  docs/server/tools.md; nothing that depends on which build is served
  (a build id, a count, a time) is written. README.md's first screen is
  generated from the marked README part of the source, SKILL.md's
  section on reading every answer from the matching part, and SKILL.md's
  sentence naming the paid tools from the served openWorldHint; the Pages site
  is built from docs/server/ alone, so no page holds a sentence that is
  neither the source nor generated. Free or paid is the served openWorldHint, and the generator
  refuses to run when it, the word PAID in the served description and a
  paid scope in keys.py TOOL_SCOPES disagree for any tool. Tests cover
  the sentences the regions cannot: every served tool name appears in the
  instructions and SKILL.md; no backticked name, and no snake_case word
  written without backticks, in the prose of the source or SKILL.md is
  unknown to the code (one third-party flag is allowed, with its reason);
  no sentence of prose holds a count (a number word one to twenty or
  "dozen", or a digit run that does not cite a provision or a layer and
  is not a version, a decimal or a number with its unit) with tool, tools,
  free or paid within the four words after it, or, for every count but
  "one", the four words before it (a count that refers back to tools
  named in an earlier sentence, "All 12 run over stdio", is not found); the non-legal-advice notice is
  NON_LEGAL_ADVICE_NOTICE word for word wherever it is shown, /llms.txt
  and /.well-known/tere4ai.json included; the source links outside the
  site's own pages by absolute URL only, and holds nothing from the
  private repository. Span
  start and end are stated as code points in the snapshot decoded as
  UTF-8, not bytes. Considered and not taken: hand-written tool sentences
  checked only for names (a second copy the checks cannot compare); a
  `_meta` key for cost (no client reads it, and TOOL_SCOPES already
  records which tools spend money); the in-process tool list alone (it
  skips the transport and the start-up a client goes through); GitHub
  Pages' own Jekyll build from docs/ (it would publish every file there).
  Defense: on 2026-09-26 the instructions named 9 of 11 tools and no
  check noticed, because the check read the tool list and not the
  sentence; a text generated from what is served, with tests on the
  sentences around it, cannot drift that way. Cost if wrong: the
  generator is one script and its regions are comments in Markdown;
  removing it leaves the text as last generated.
  verify: src/tere4ai/server_docs/ (reading the served surface over
  stdio, rendering the regions), scripts/gen_server_docs.py (`--check` in
  CI next to the traceability diff), docs/server/index.md, docs/server/tools.md,
  README.md and SKILL.md (the generated regions), mkdocs.yml and the CI
  docs job (strict build), src/tere4ai/mcp_server/tools.py
  (NON_LEGAL_ADVICE_NOTICE), web/src/lib/notice.ts;
  src/tere4ai/server_docs/prose.py (the names and counts rules on
  prose); tests/unit/test_server_docs.py (names, counts, notice, links,
  the generator's calls, `--check`), test_server_docs_prose.py,
  test_notice_one_source.py, test_span_offsets.py,
  test_duplicate_keys.py; CHANGELOG.md names the change.

- DEC-23: Layer 1 is the AI Act in force, parsed from EUR-Lex's
  consolidated text in Formex and checked unit by unit against the Official
  Journal wording of the act that enacted it, the 2024 wording kept as each
  changed unit's earlier version (added 2026-10-03; thesis task B132, brief
  sdd/2026-10-03-B132-omnibus/brief.md revision 3, its rulings file
  progress.md and spec G D-G68 in the private research repository).
  Engineering decision (determinism, traceability, no silent degradation,
  Section 13) on the legal sources: REF-01 and REF-02 for the texts, REF-04
  (ELI) for naming a version by its date, REF-03 (Akoma Ntoso) for keeping a
  repealed provision's number and a provision's versions, REF-05 for the
  Formex markup.
  The text: one file, in which every unit, container or leaf, has one span;
  the deleted ranges it keeps are excluded from in-force spans and text; one
  text rule for every Formex file; the recitals from the 2024 HTML.
  The checks: an unchanged unit equals the 2024 unit, Formex against
  Formex; a replaced or inserted unit is in the Omnibus quotation of its
  point; a partly amended unit's marked parts are in the quotation and its
  unmarked rest equals its 2024 text; Annex XIV equals the Omnibus annex
  member file; every quotation in the Omnibus's Article 1 is in a marked range of its own point; a container's
  wording outside its units equals its 2024 wording; every marker
  is checked against the Omnibus, the 2024 tree and
  docs/omnibus_amendments.md; any other difference, and any exception row
  no check needs, stops the parse. Where a marker and the Omnibus disagree
  the Omnibus decides through a reviewed row (the Article 3(14a) and (14b)
  insertion is marked as point (14)(b); the Omnibus enacts it in point
  (4)(b)); nine rows (data/amendments/omnibus_exceptions.json), among them
  the double marks the Omnibus prints inside its own quotations, which the
  comparison reads as the Act's single marks only through that row and only
  where a comparison needs it.
  The ids: unchanged and replaced units keep theirs; inserted units take the
  Act's numbers (eu-ai-act:article-4a, eu-ai-act:article-6:paragraph-1a,
  eu-ai-act:article-5:paragraph-1:point-ba, eu-ai-act:annex-xiv,
  eu-ai-act:annex-i:section-b:point-21); an Article number or paragraph
  index is the Act's label, a string, with an integer sort_key; span names
  keep their scheme (span:005.001, span:004a.001). A unit the Omnibus
  deleted (Article 10(5) and its six points, Annex I Section A point 1,
  Annex VIII Section B points 7 and 9, and Article 56(6)'s second
  subparagraph, which the replacing wording no longer has) stays as a node
  with amendment deleted, deleted_by and deleted_from, no text and no span;
  norm extraction and cross-reference resolution skip it.
  The versions: each replaced or deleted unit and each composed container
  keeps its 2024 wording as a UnitVersion node (id
  version:2024-07-12:<unit id>, span <name>@2024-07-12 in the 2024 Formex,
  valid 2024-08-01 to 2026-07-26, legal_status superseded), linked by
  HAS_VERSION, which gate PUBLICATION_GATE1 follows; gate PUBLICATION_GATE2 refuses a span id carried by
  an in-force node and a version node.
  The build: Layer 0 freezes the Omnibus and the consolidated text in
  Formex (the consolidated text non_binding); the build id is a digest over
  every frozen legal source the parse reads. The checks are enforced by the
  parse itself (build_in_force_dump raises AmendmentCheckError, so no dump is
  written); gate PUBLICATION_GATE6 does not re-check the units: it accepts the Omnibus as
  merged only when the dump carries the build's record of the checks and the
  reviewed marker list's digest, so a dump whose record is missing or edited
  is refused. Counts: 119 articles, 571 paragraphs, 91 subparagraphs,
  521 points, 14 annexes, 247 annex items, 180 recitals, 70 definitions,
  515 cross-references; 11 deleted units and 130 earlier versions counted
  apart.
  Defense: the reader is quoted one file whose every unit was proved equal
  to the Official Journal wording that enacted it; composing amended units
  from Omnibus fragments over the 2024 tree cannot give a partly amended
  container one source, and the consolidated text unchecked would rest on a
  documentation tool, one of whose 77 markers is mislabelled.
  Amended 2026-10-04 (B132's second plan; spec G D-G68 (6) and (7)): the
  answers follow the same text. The classifier cites Article 5(1) points
  (ba) and (bb) as their nodes with Article 5(1a) and (1b); a third fact of
  the Article 6(1) route names the Annex I section of the product's
  legislation, the level unchanged under either section; for Section B
  without an Annex III match the requirements are what Article 2(2)
  applies, cited without norms, its condition on Articles 57 to 59 stated
  and not decided, and no Article 50 duty is listed; with an Annex III
  match the Annex III route decides, and while its Annex III facts are
  unknown the answer requires human review; an unknown section on the
  Article 6(1) route alone serves the Chapter III requirements and names
  the fact. Every high_risk answer names the routes that hold, and
  application dates are data by provision, by those routes, from a
  reviewed table quoting Article 113 as amended (an Annex through the
  Article that brings it into application; a wording the Omnibus inserted
  or replaced no earlier than 27 July 2026; Article 111(4) a note on
  Article 50(2)); every answer names the text it follows.
  explain_requirement shows the source unit's earlier version on request,
  or why it has none. The elicitor prompt is v7, the version of record for
  B74; the extraction scope gains Article 4a; gates PUBLICATION_GATE3 and PUBLICATION_GATE4 refuse a norm
  or alignment whose source unit is deleted, and the evaluation harness a
  test-set item that cites one; the pre-B74 dev norms and alignments on
  changed units are dropped.
  verify: src/tere4ai/parse_legal_structure/labels.py, units.py,
  amendments.py, consolidated.py and parser.py (build_layer1);
  src/tere4ai/ingest/sources.py; src/tere4ai/validate_graph/gates.py (PUBLICATION_GATE1,
  PUBLICATION_GATE2, PUBLICATION_GATE3, PUBLICATION_GATE4, PUBLICATION_GATE6); src/tere4ai/mcp_server/spans.py (exclude);
  src/tere4ai/mcp_server/application_dates.py, classify.py, requirements.py,
  explain.py, backlog.py; prompts/elicit_features/v7.md;
  data/amendments/omnibus_markers.json, omnibus_exceptions.json;
  tests/unit/test_labels.py, test_letter_suffixed_numbers.py,
  test_formex_units.py, test_omnibus_markers.py,
  test_omnibus_unit_checks.py, test_in_force_tree.py,
  test_in_force_build.py, test_application_dates.py, test_classify.py,
  test_get_requirements.py, test_validate_graph.py,
  tests/integration/test_acceptance_in_force.py.
  Added 2026-11-26 (B184, DEC-32): the sentence above, "The elicitor
  prompt is v7, the version of record for B74", is of its day; the
  prompt of record is elicit_features v9 since DEC-32 (v8 was between,
  from B160).
  Amended 2026-11-26 (B185, DEC-33): the prompt of record is
  elicit_features v10 since DEC-33; v9 stays the prompt of B184's record.
  Amended 2026-12-01 (B187, DEC-34): the prompt of record is
  elicit_features v11 since DEC-34; v10 stays the prompt of B185's record.
  Amended 2026-12-01 (B191, DEC-35): the prompt of record is
  elicit_features v12 since DEC-35; v11 stays the prompt of B187's record.

- DEC-24: the HTTP facade can run the generator of /api/backlog and
  /api/evidence without the judge and judge the kept answer on a later
  request, with a demo judge of the generator's own family; the MCP
  tools are unchanged and always judged under DEC-07 (added 2026-10-06,
  draft, revised after a Codex review and a second-seat review, 24
  findings; thesis task B138, spec G D-G74 and its rulings S48 to S85 in
  sdd/2026-10-05-B138-repository-evidence/progress.md in the private
  research repository; the owner's words: the judge "as a further, like
  'click here if you want to see the judge results' ... and the
  estimation of cost next to it", the split in the HTTP layer "yse", the
  judge on the click "An OpenAI model"). Engineering decision for the
  dashboard's demonstration of the tools on pasted repositories (cost
  and time in front of an audience); it needs no literature grounding
  (AGENTS.md grounding bar), and it weakens the control DEC-07 grounds
  in REF-24 only where it is labelled.
  The mode: both routes take judge, "inline" (the default, today's
  answer byte for byte) or "on_demand". On demand, the generator and
  the tool's mechanical checks run as today and no judge request is
  made; the answer has status requires_human_review and judge_verdict
  "not_checked" (Section 13: an unjudged generated answer is never
  surfaced under its generator-derived status), keeps every field of the
  inline answer (the assessment or items, notes, counts, prompts, the
  generator's usage) and, when its verdict is "not_checked", a signed
  record; a degraded generator answer is not signed and has nothing to
  judge. The request names the norms build it expects and a caller
  reference (the dashboard's project, repository run and document);
  another loaded build is refused (409) before any model call. Each
  route loads only what it calls: the generator-only mode the
  generator's settings and key, the judge routes the demo judge's and
  the signing key; neither reads the Anthropic judge's settings or key,
  which only the inline mode and the MCP tools need. /api/health reports
  the readiness of each apart (the generator-only mode, the demo judge
  with its declaration, the signing key present or missing, never its
  value). Every refusal before any model call (configuration,
  signature, build, a judge equal to the generator) carries model_called
  false.
  The signed record: the format version "tere4ai.signed_answer.v1", the
  route, a generation id drawn at random (UUID version 4), the caller
  reference, the sorted norm ids, the graph_version and norms_build, the
  generator's model id and prompt (name, version), the judge prompt
  (name, version), the SHA-256 of the untrusted text the generator read,
  and the answer's core as returned. Its bytes: JSON with keys sorted at
  every level, separators "," and ":" without spaces, non-ASCII as
  UTF-8, every field present (null where empty), no floating-point
  number. The signature: HMAC-SHA256 over those bytes under
  TERE4AI_ANSWER_SIGNING_KEY, 64 hexadecimal characters held by the
  facade alone (any other form is a configuration error), compared with
  hmac.compare_digest; test vectors (records, bytes, signatures under a
  test key) in the tests, shared with the dashboard. The facade keeps no
  state and builds its clients per request, so the signature is how a
  judge route knows it judges what the generator wrote, for the caller
  and generation it was written for; without the key, on_demand is a
  configuration error.
  The judge routes: POST /api/evidence/judge (the evidence request's
  fields, the signed record, the signature) and POST /api/backlog/judge
  (norm_ids, system_context, the signed record, the signature). Each
  verifies the signature, refuses a demo judge model equal to the
  record's generator model, checks the loaded build against the record,
  and compares every field sent apart from the record with it (the
  route called with the signed route, the SHA-256 of content or
  system_context with the signed hash, norm_id or the sorted norm_ids
  with the signed ids, artifact_type and artifact_id with the signed
  core), refusing any mismatch with 422 or 409 before any model call;
  it runs ground_check with the judge prompt the record names on the
  answer text built only from the verified signed core and on the
  verified untrusted text, and returns the judge's part only: the
  generation id, the verdict, rationale, run id, model, effort,
  temperature, prompt and usage, for the backlog under a typed prompt
  the cleaned judge_type_views (one entry per signed item, in order,
  DEC-19), the status after the tool's rule (an accepting verdict gives the tool's
  mapped status, any other requires_human_review), and judge_setting
  "demo". A judge request that fails after it was sent answers
  judge_error with requires_human_review and the judge's usage (for
  evidence a behaviour of this route of its own; the inline evidence
  route answers 502). The caller keeps the generator's answer as
  returned and shows the judge's part beside it.
  The demo judge: TERE4AI_DEMO_JUDGE_MODEL, built as an OpenAI client as
  the judge from its declared row in config/model_parameters.json
  (inference backend openai) and its row in config/model_prices.json, which a
  price loader of the judge's configuration reads, refused when either
  row is missing or when it equals TERE4AI_GENERATOR_MODEL or the
  record's generator model. The first model is gpt-6-sol (temperature
  N/A, effort xhigh, high since 2026-10-12 (B167, spec F D-F22 as
  amended); JSON mode sent, the owner's 2026-09-30 reading for
  gpt-6-astra extended to gpt-6-sol, not a statement of the gpt-6-sol
  pages; 2.00 and 10.00 USD per million input and output tokens at
  short context, 4.00 and 15.00 above 272,000 input tokens, batch 1.00
  and 5.00; read on OpenAI's GPT-6 guide, the gpt-6-sol model page and
  the pricing page on 2026-10-06, the quotes re-read when the rows are
  written). Every runtime log line the demo judge writes carries
  judge_setting "demo", and scripts/estimate_benchmark_cost.py leaves
  those lines out of its judge figures (as of 2026-10-10, B147, spec G
  D-G82 (12): the script no longer reads the runtime log; its judge
  reply size is the frozen RATIOS value runtime_judge_reply_chars,
  computed with the demo lines left out). The report takes a judge part
  as a session line of its own (tool "judge_on_demand", a Section 8
  envelope whose answer is the judge's part with the judged tool and the
  generation id): report/ingest.py attaches it to the exchange whose
  signed record holds the same generation id, and report/render.py
  shows it beside the unchanged generator answer, the item views beside
  their items, keys evidence answers by generation id so the documents
  of one norm are never reduced to the latest, and prints judge_setting
  in every judge record, so a demo verdict reads "judged by <model>, the
  generator's own family (demo setting)".
  DEC-07 stands for TERE4AI_JUDGE_MODEL (assert_independent_judge still
  refuses an OpenAI-family model there), for the MCP tools and for every
  measurement of the thesis; Section 9's rule that every demo screen
  renders the judge verdict reads, for an on-demand answer, "not checked
  by the judge" until a judge route has answered.
  Considered and not taken: trusting the caller's copy of the answer
  (any client could obtain a judged label on text the generator never
  wrote); keeping answers in the facade by id (state lost at a restart);
  a judge route that rebuilds the whole inline envelope from what the
  caller sends; an OpenAI judge under TERE4AI_JUDGE_MODEL (it would
  change DEC-07 for the MCP tools and the experiment); gpt-6-astra as
  the demo judge (the generator judging itself).
  Defense: the demo shows the tools' answers quickly and the judge only
  when asked, with its cost shown first; the signed record keeps
  "judged" true of exactly what was generated, for whom; the label and
  the log field keep a same-family judge from being read as DEC-07's.
  Cost if wrong: one facade mode, two routes, a report field, a log
  field and two settings to remove; the MCP tools and the inline routes
  never change.
  verify: src/tere4ai/http_facade/app.py (the judge field, the expected
  build, the caller reference, the judge routes, the signed record, each
  route's configuration, /api/health's readiness); mcp_server/
  evidence.py and backlog.py (each tool split into a generator part and
  a judge part, the MCP answers unchanged); judge/config.py (the demo
  judge's loading, refusals and price loader); judge/runtime_grounding.py
  (judge_setting on log lines); extract_norms/model_clients.py;
  report/ingest.py and report/render.py; scripts/estimate_benchmark_cost.py;
  config/model_parameters.json and config/model_prices.json (gpt-6-sol);
  .env.example (TERE4AI_DEMO_JUDGE_MODEL, TERE4AI_ANSWER_SIGNING_KEY);
  tests on mock clients: the inline envelopes byte for byte, the test
  vectors, a forged or stale signature, a judge equal to the signed
  generator and each field sent that differs from the record (route,
  content or system_context, norm ids, artifact fields) refused before
  any request, a judge_on_demand line attached to its generation in the
  report, an unexpected build refused,
  model_called false on every refusal before a request, demo lines left
  out of the estimate.
  Added 2026-11-04 (B181, DEC-30): the routes POST /api/backlog and POST
  /api/backlog/judge of this decision are POST /api/tailored-requirements
  and POST /api/tailored-requirements/judge since that day (the names
  confirmed by Jose, 2026-11-04, brief Q2: "yes"); "items" in the signed
  core is
  tailored_requirements, "one entry per signed item" one entry per signed
  tailored requirement, and the format version is
  "tere4ai.signed_answer.v2" for both routes, the evidence record's core
  unchanged; a v1 record presented to a judge route is refused by name
  before any model call, and a stored v1 record is still read for display
  by the clients with its bytes kept. The mode, the demo judge, the
  refusals and DEC-07's standing do not change.

- DEC-25: Layer 3 reads the Ethics Guidelines for Trustworthy AI (ADD-01)
  from a text derived from their official PDF by a committed command and
  checked against that PDF in every Layer 0+1 build, under a
  SourceDocument of their own, each of the seven requirements given whole
  (added 2026-10-07; thesis task B143, spec G D-G75 and the rulings in
  sdd/2026-10-07-B143-hleg-source/progress.md in the private research
  repository; the owner's words: "this can mean that we have a different
  approach from just me giving you a .txt that is a ctrl c ctrl vo f the
  pdf", and on Section 1 of this file: "we cant have a stale
  architecture.md or untruthful"). Engineering decision (determinism,
  traceability, no silent degradation, Section 13); it needs no literature
  grounding (AGENTS.md grounding bar). Until it, Layer 3 read a plain-text
  copy of the PDF made by hand for TERE4AI v1, checked against nothing:
  each requirement's text stopped at the first page break of its section
  (section 1.2 gave 1,743 of 4,639 characters, so 6 of the 23 subtopics
  could not be quoted), footnotes and page numbers sat inside it, two
  line-end hyphens were lost ("human-in-theloop") and the span of section
  1.7 ran 2,114 characters into the next part of the Guidelines.
  The source: the Publications Office PDF frozen on 2026-07-08, the only
  edition with an ISBN, a DOI and a CELLAR identifier; no structured
  manifestation exists (read 2026-10-07; Section 6 (d)).
  The derivation: `python -m tere4ai.ingest.hleg_text --write` reads the
  PDF through its checksum and writes the text of Chapter II Section 1,
  from "1.1 Human agency and oversight" to "2. Technical and
  non-technical methods to realise Trustworthy AI", exclusive, and a
  derivation record beside it; the rules are listed in the module and in
  the record: the structure tree's order, Note and Figure subtrees
  skipped, artifacts never read, characters below 0.75 times their
  paragraph's median size removed as footnote markers (each the number of
  a footnote on its page), words spaced by pdfplumber's word reading, a
  line-end hyphen kept and joined, a page's last paragraph that reaches
  the margin joined to the next page's first.
  The checks (`tere4ai.ingest.hleg_checks`, inside the parse before any
  node is built, and in the tests), against pypdf as a second reader: HLEG_CHECK0
  the derivation reproduces both files byte for byte; HLEG_CHECK1 every derived
  stretch between markers and joins is in pypdf's text of its page; HLEG_CHECK2
  pypdf's text of the pages, less the derived stretches, leaves only the
  excluded items, which equal a reviewed list item by item, location
  included, and each pass the test of its kind; HLEG_CHECK3 each page's words
  compared in order with pypdf's layout reading, every difference a
  reviewed row bound to its location; HLEG_CHECK4 the seven headings in order, the
  23 subtopic headings opening their paragraphs, no line of only digits.
  A failure raises HlegCheckError naming the check and its first
  differences; the parse writes no new layer1.json and records the failed
  execution; on success the outcome is in the build block (hleg).
  Layer 0 and Layer 3: as spec G D-G75 (4) to (8) state (the
  SourceDocument, the explicit table of source documents, DERIVED_FROM
  from the derived files to the PDF, post-load gate POSTLOAD_GATE5 limited to the
  Layer 2 and 3 edges, each requirement's section body as its
  description, the publisher's headings as subtopics, the pair's sha256
  recorded by the alignment run and checked by publication and by the one
  loader that serves HLEG spans).
  Defense: the quote check proves a quote is in the text it was given;
  this decision proves the text given is the publisher's.
  Cost if wrong: before B74, a derivation and its checks to redo, with no
  model call; after B74, every alignment made and graded again.
  verify: src/tere4ai/ingest/hleg_text.py and hleg_checks.py (the
  derivation, its record and the checks); parse_legal_structure/
  consolidated.py (the checks inside LAYER1_STEP1, the build block's
  hleg entry);
  ingest/sources.py (the SourceDocument, the table, DERIVED_FROM);
  validate_graph/postload.py (POSTLOAD_GATE5) and gates.py (hleg_failures);
  align_hleg/hleg_source.py, hleg_nodes.py, hleg_subtopics.py and
  __main__.py; scripts/publish_layer23.py; http_facade/app.py,
  mcp_server/server.py, explain.py and spans.py (the loader bound to the
  served build); tests/unit/test_hleg_text.py, test_hleg_checks.py,
  test_hleg_nodes.py, test_hleg_subtopics_crosscheck.py,
  test_hleg_serving.py, test_sources.py, test_postload_scope.py,
  test_in_force_build.py, test_parse_cli_record.py, test_align_cli.py,
  test_align_hleg.py, test_publish_layer23.py, test_v1_text_gone.py and
  test_architecture_layers.py; tests/integration/test_postload_gates.py.
- DEC-26: a requirement of Articles 8 to 15 (Chapter III Section 2,
  "Requirements for high-risk AI systems") whose text names no person or
  body that must act is the provider's duty, inferred through Article
  16(a): actor_explicit null, actor_inferred provider,
  actor_inference_source_node_id eu-ai-act:article-16:paragraph-1:point-a
  (added 2026-10-07; thesis task B144, spec G D-G76 and the rulings in
  sdd/2026-10-07-B144-system-subject-duties/progress.md in the private
  research repository; the owner's words, on the extraction rule giving
  such duties to the provider through Article 16(a): "im leaning towards
  a", then "yes a card for it and admited before b74"). grounded_by
  REF-01, REF-11. Article 8(1): "High-risk AI systems shall comply with
  the requirements laid down in this Section"; Article 16(a): "Providers
  of high-risk AI systems shall: (a) ensure that their high-risk AI
  systems are compliant with the requirements set out in Section 2";
  REF-11 (Section 3.3, p. 3): an addressee "must individually or
  collectively possess the capacity to act, such as a natural or legal
  person. Consequently, entities like 'AI systems', 'a process', or
  'adopted measures' cannot serve as addressees of obligations".
  Until it, extract_norms v3 gave a Section 2 duty to the provider only
  when it was stated in the passive voice, with the whole of Article 16
  as its source; a duty whose subject is the system kept the system as
  its written actor, which the role filter (mcp_server/requirements.py,
  _actor_matches) serves to no role, so Article 12(1), "High-risk AI
  systems shall technically allow for the automatic recording of events
  (logs) over the lifetime of the system", reached no provider.
  Which norms: an obligation or prohibition that states one of the
  Section's requirements for the high-risk AI system, and a permission or
  exemption that qualifies one (Article 9(7), 15(4), 14(5)), whatever the
  grammatical subject (the system, a part of it, a thing the Section
  requires of it) and whether the verb is active or passive; never a
  right, nor a norm read as the permission, ability or duty of a
  person the system must enable or inform (Article 14(4)(d) read alone);
  the duty to enable that person is the system's and is covered. A person
  or body the text names as the one that acts keeps its written actor
  (the Commission, notified bodies, SMEs and SMCs, providers); a person named
  only inside what a requirement must ensure is not its actor (Article
  14(5)'s measures, which must ensure that no decision is taken "by the
  deployer" unless verified, are the provider's).
  Outside Articles 8 to 15 extract_norms v3's rule stands. No slot is
  added: the system's words stay in the norm's source unit and span.
  extract_norms v4 states the rule with worked examples (Article 12(1),
  the Article 14(4) paragraph beside its point (d), Article 15(4));
  judge_norms v4's check 3 accepts that inference for a unit of Articles
  8 to 15 and rejects it outside them, where the text names the person
  who acts, for a norm read as an enabled person's own permission or
  ability, and the system in actor_explicit there; from v4 on a point
  given as the inference source reaches the judge with the paragraph that
  holds it, and the E1 label sheet shows the same text. v4 is the default and the version of
  record (eval/config_evaluated.yaml), so B74 extracts with it; v1 to v3
  stay runnable with the input they had. The extraction command stores
  two checks in the execution's counts: the accepted norms of Articles 8
  to 15 the provider is not served, and an audit of every norm of
  Articles 8 to 15 in four groups (rule applied, written party, outside
  the rule, against the representation), with the norms outside Articles
  8 to 15 that cite point (a). Reporting effects, disclosed and not
  corrected: the canonicalization moves a covered norm from
  actors_unresolved to actors_resolved, the near-duplicate report
  compares it inside its Article's provider block, and the digests given
  to models name provider as its actor; B74's figures are the first that
  count.
  This is the project's reading of Article 16(a), not the only one:
  REF-11 (Section 3.3, p. 4) reads the addressee of Article 14's "the
  oversight measures shall be commensurate with the risks" as the
  deployer. The reading is recorded on every norm with its source,
  checked by the judge and open to the annotators of LAYER2_STEP3 (the
  dashboard's annotation guideline v3).
  Defense: who must act decides who is told; the Act makes the provider
  answer for every Section 2 requirement whatever the sentence's
  subject, and the reading lives in the norm, where the judge checks it,
  the build record audits it and the annotators can correct it.
  Cost if wrong: before B74, two prompt versions, a judge input, two
  counts and a guideline version to redo, with no model call; after B74,
  a Section 2 norm the Act gives to someone else without naming them is
  served to the provider until LAYER2_STEP3 corrects it.
  verify: prompts/extract_norms/v4.md and prompts/judge_norms/v4.md;
  src/tere4ai/extract_norms/pipeline.py (DEFAULT_PROMPT_VERSION,
  judge_inference_block), actor_audit.py and __main__.py;
  scripts/sample_judge_decisions.py and scripts/estimate_benchmark_cost.py
  (the same inference text as the judge); eval/config_evaluated.yaml;
  tests/unit/test_norms_prompts_v4.py, test_extract_norms.py,
  test_judge_sampling.py, test_actor_audit.py (Layer 1's Section 2
  included), test_extract_norms_cli.py and test_section_2_provider_rule.py
  (the mock-model command line run, the requirements tool and the facade
  over its output); docs/benchmark_cost_estimate.md is regenerated with v4;
  CHANGELOG.md names the contract change.
  Amended 2026-10-09 (B145, DEC-27): outside Articles 8 to 15 a thing a
  sentence of the same Article makes a named party set up no longer
  stands as the written actor under extract_norms v5; it is that party's
  (DEC-27). Inside Articles 8 to 15 this decision stands unchanged.
- DEC-27: the Act's parties are one fixed list, every norm's addressee is
  placed on one value of it and the value is stored, and outside Articles
  8 to 15 a duty whose subject is a thing a sentence of the same Article
  makes a named party set up is that party's (added 2026-10-09; thesis
  task B145, spec G D-G80 and the rulings in
  sdd/2026-10-09-B145-act-roles/progress.md in the private research
  repository; the owner's words: "This should be normalized with the
  legal text and the provides be a fixed list that can't change").
  grounded_by REF-11. Article 3(8): "‘operator’ means a provider, product
  manufacturer, deployer, authorised representative, importer or
  distributor;"; REF-11 (Section 3.3, p. 3): "The addressee must
  individually or collectively possess the capacity to act, such as a
  natural or legal person."
  The list: schema/act_parties.json, 37 values by kind (role 6, the AI
  Act roles of Article 3(8) in its order; authority 9; body 2; institution
  9; person 9; sentinel 2), each with its Act term, its ground node, its
  Definition node where Article 3 defines it, the Act's other wordings
  placed on it with their grounds, and the values a request may name and
  still be served it (Article 3(47) and 3(48), one way). Written by hand
  and tested against layer1.json. src/tere4ai/act_parties.py places a
  written addressee on one value (full name, then the parties in the
  governing part, then the head; never a substring), reads a norm's
  addressee in either norms schema version, and serves a norm to a
  request when the values are equal, by also_served_to, or when the norm
  is addressed to operators in general and the request names an AI Act
  role.
  The set-up rule: outside Articles 8 to 15, a norm whose grammatical
  subject is a thing is the duty of the party that a sentence of the same
  Article makes set up, draw up, produce or carry that thing, when the
  subject refers to it (by its name, by another name the Article gives
  it, by "that", "this", "such" or "those", or by "referred to in
  paragraph N"), to a part of it, a copy of it, its implementation or the
  time set for it; never across Articles; one norm per party when two
  parties set it up. The extractor reads one unit, so the setting-up
  sentence of another paragraph reaches it as a row of a closed table
  (src/tere4ai/extract_norms/set_up_rule.py, 26 paragraph units of the
  core of B74 and the rows outside it), printed into extract_norms v5 for
  the core; the cases left alone are listed with their reasons. A point
  read alone that yields a norm under the rule takes as its source the
  paragraph that holds the setting-up sentence, never the point (R107);
  Article 22(3)'s points are not covered (their party is the authorised
  representative the paragraph's first sentence names, with node 22(3)).
  judge_norms v5 receives a covered unit's rows and checks the inference
  against the setting-up text; its check 3 accepts the set-up case (R107).
  The stored value is written by code when the norm is written after the
  verdict, so no judge input changes by it; a v5 run writes norms schema
  version 2 (schema/json_schemas/norms.v2.schema.json); version 1
  (norms.schema.json) is never edited and every reader reads either
  version through tere4ai.act_parties; the facade and the MCP server load
  a version 1 file into version 2's names in memory. A human norm added to
  a version 2 file is validated against norms.v2.schema.json (all 37
  values), a version 1 file keeps its version 1 check (R100). The
  normaliser leaves a phrase unplaced when a party is coordinated after an
  "of ... AI systems/models" descriptor (R98), and "european" is one of
  its head modifiers, with "national", "eu" and "union" (R99). Two party
  terms joined by "and" or "or", whatever words stand between them ("the
  provider or, where applicable, the deployer"), leave the phrase unplaced
  as well (R116), and the build record's count of norms on a covered unit
  whose written addressee is the row's thing counts judge-accepted norms
  only (R117). The served
  requirements entry names the value and the written words, and the
  argument is addressee (actor is refused). The extraction's build record
  holds schema/act_parties.json as an input with its digest and four
  counts: the norms per value, the written addressees the list could not
  place, the norms resting on the set-up rule, and the norms on a covered
  unit whose written addressee is the row's thing. The digests that pass a
  norm's party to other instruments' models keep the key "actor" and their
  content. The prompts are extract_norms v5 (24,863 characters) and
  judge_norms v5 (11,851 characters).
  Defense: one list read by every step, placed by deterministic code and
  checked against the Act's text, where fifteen lists disagreed; the
  set-up rule follows the Act's own back references within the Article
  that makes them, and the reading lives on the norm, where the judge
  checks it, the build record counts it and the annotators can correct
  it. Cost if wrong: before B74, a list, a normaliser, a rule table, two
  prompt versions, a judge input and four counts to redo, with no model
  call; after B74, a misplaced value or a misread back reference is
  listed by the counts and corrected in LAYER2_STEP3.
  verify: schema/act_parties.json; schema/json_schemas/norms.v2.schema.json;
  src/tere4ai/act_parties.py; src/tere4ai/extract_norms/set_up_rule.py,
  scope_first_reading.py, requirement_type.py, pipeline.py, actor_audit.py
  and __main__.py; src/tere4ai/mcp_server/requirements.py, explain.py,
  trace_code.py, server.py; src/tere4ai/http_facade/app.py;
  src/tere4ai/graph_store/publication.py and layer23.py;
  prompts/extract_norms/v5.md, prompts/judge_norms/v5.md,
  prompts/requirement_type/scope_v2.md; eval/config_evaluated.yaml;
  tests/unit/test_act_parties.py, test_norms_schema_v2.py,
  test_addressee_readers.py, test_served_addressee.py, test_set_up_rule.py,
  test_norms_prompts_v5.py, test_extract_norms_v5.py,
  test_addressee_counts.py, test_b145_mock_run.py (the mock-model command
  line run, the requirements tool and the facade over its output) and
  test_party_names_guard.py; docs/benchmark_cost_estimate.md is
  regenerated with v5; CHANGELOG.md names the contract change.
- DEC-28: Layer 3's two instruments, the generator's prompt align_hleg and
  the alignment judge's prompt judge_alignment, are revised together to
  v2, the alignment command's default and the version of record for B74
  (added 2026-10-12; thesis task B163, spec G D-G86 and the rulings in
  sdd/2026-10-12-B163-layer3-prompts/progress.md in the private research
  repository; the owner's words: "we can just revise the prompt which
  sounds normal", and on the spread of alignments across the seven
  requirements: "dont try to forcebly make it more even, because this just
  might be a finding we can discuss in the thesis"). Engineering decision
  (an instrument consistent with itself, with its pair and with the code
  that runs it; Section 7); it needs no literature grounding (AGENTS.md
  grounding bar).
  The changes, each answering a defect of the v1 files or a lesson of the
  Layer 2 revisions: the model-facing text says alignment, never mapping
  (the code identifiers mapping_run_id, judge_kind "mapping" and
  MappingRun stay); the judge receives the five relation-type definitions
  the generator has always received, from one file both prompts carry
  byte for byte (prompts/relation_type/definitions.md); no_clear_relation
  is only the corrected type of a rejection, and under v2 a reply that
  pairs it with any other verdict is unusable and goes to human review
  with zero scores, its reason holding the judge's verdict and rationale;
  the output example's relation type is partially_operationalizes, as the
  definitions give for its Article 9(1) quote against "developed with a
  preventative approach to risks"; the generator's input labels the
  norm's party "Addressee:"; and the prompt states the quote check the
  code runs (every run of whitespace counts as one space). A v1 run keeps
  v1's input and v1's handling of the judge's reply. Every assertion,
  whatever the version, keeps the generator's claimed type
  (proposed_relation_type) and rationale (generator_rationale); the
  alignment stats count, for each of the seven requirements, the
  assertions, the accepted ones and the distinct norm and requirement
  pairs, accepted and in all. The E1 label sheet shows an alignment as the
  judge received it (the claimed type, the definitions and, the owner's
  decision of 2026-10-12, spec G D-G86 (4) (d), the full legal text and
  HLEG description), the judge's correction only under the folded
  verdict, every item in one order, by the sha256 of its decision id,
  that does not follow the verdict, and every item under an opaque id,
  so no id joins an alignment item to an extraction item of the same
  norm. The E1 label judges the candidate as the generator proposed it,
  accept or reject, and a judge acceptance under a correction counts as
  an acceptance (Jose, 2026-10-12, B163 Q1: "Proposed claim only"; spec G
  D-G86 (4) (c)). Nothing is changed to move the spread across the seven
  requirements.
  Defense: a judge cannot check a type against definitions it was never
  given, and a prompt that allows in one check what another forbids
  leaves the outcome to the model; v1 stays runnable, so the July record
  keeps naming the instrument that made it, and the E1 labeller reads
  what the judge read without seeing what it decided.
  Cost if wrong: before B74, two prompt files, a reply guard, two record
  fields, four counts and a sheet to redo, with no model call; after B74,
  every alignment made and judged again.
  verify: prompts/align_hleg/v2.md, prompts/judge_alignment/v2.md and
  prompts/relation_type/definitions.md; src/tere4ai/align_hleg/
  relation_types.py, pipeline.py (DEFAULT_PROMPT_VERSION, judge_texts,
  the reply guard, the kept fields, SPREAD_KEYS) and __main__.py;
  src/tere4ai/mcp_server/trace.py (the claimed type, served when an
  assertion carries it);
  schema/json_schemas/alignments.schema.json;
  scripts/sample_judge_decisions.py (the E1 sheet, its opaque item ids) and
  scripts/estimate_benchmark_cost.py; eval/config_evaluated.yaml;
  eval/gold/ANNOTATION_PROTOCOL.md; tests/unit/test_align_prompts_v2.py,
  test_align_hleg.py, test_align_cli.py, test_judge_sampling.py and
  test_align_v2_mock_run.py (the mock-model command line run and the E1
  sheet over its output); docs/benchmark_cost_estimate.md is regenerated
  with v2; CHANGELOG.md names the contract change.
- DEC-29: tere4ai2 serves the newest published build: one resolver names
  the directory the MCP server and the HTTP facade read, the MCP server
  resolves it on every tool call, and the facade switches to a newer build
  while it runs, one build per request (added 2026-10-18; thesis task B177, plan
  sdd/2026-10-18-B177-newest-build/plan.md and its rulings R1 to R6 in the
  private research repository; the owner's words: "everytime thre is a new
  one, this latest should be th e one being served everywhere ... Make a
  mechanism so that everytime there is a new build it is the one that is
  being used EVERYWHERE"). Engineering decision (traceability, no silent
  degradation, Section 13); corroborated by ADD-20 and REF-27.
  The rule: resolve_served takes, in this order, the directory a caller
  passes (the facade's create_app argument, the tests); else
  TERE4AI_DUMP_DIR when it is non-empty, a pinned directory; else, when
  TERE4AI_BUILDS_DIR is non-empty, the newest published build in it; else
  data/graph_dumps. Both variables are read after load_dotenv_once, so an
  exported value wins over the .env. A published build is an immediate
  subfolder of the builds directory whose ACTIVE_MANIFEST.json names a
  chain with a readable publications/<chain>.json; the newest is the one
  whose published_at, read as an ISO 8601 time, is latest, a tie going to
  the greater folder name. A subfolder that cannot be read, without a
  pointer, with an unreadable pointer or manifest (invalid UTF-8
  included), with a chain_id or build_id that is no string, or with a
  published_at that is no ISO 8601 time, is not a candidate. A builds
  directory with no candidate, or that cannot be read, is an error naming
  the builds folder by its name only (an explicit or pinned directory is
  still served, with no newest build beside it), and the newest build is
  verified by load_active as every activated build is: a drifted newest
  build is refused as today, never replaced by an older one. Whatever the
  source, the newest published build of TERE4AI_BUILDS_DIR is reported
  beside the served directory, so a pinned directory can be compared with
  it. The one-way rule holds because the builds directory is a setting,
  never a path written in tere4ai2's code, tests or docs; with neither
  variable set every answer is today's. The MCP server's _active and its
  start-up integrity check use the resolver on every call, so the next
  call after a newer build is published serves it, with no restart. The
  HTTP facade holds the build it serves as one frozen ServedState (the
  payloads, the core node list, the served HLEG spans, the load error, the
  resolution and the publication the directory serves) in app.state.served;
  a middleware, first in the chain, copies that reference into the
  request's state before the handler runs, and every handler reads the
  build only from there, so one request sees one build from start to end.
  When the source is the newest published build, the same middleware
  rechecks the builds directory at most every TERE4AI_BUILD_RECHECK_SECONDS
  (default 30; 0 rechecks on every request; any value that is not a
  number of seconds, 0 or more, stops the facade at start-up); when the
  newest published build differs from the served one (a build is its
  folder and its chain id together, so identical inputs republished into
  a newer folder are loaded and verified as that folder), it loads the newer
  build in a worker thread, off the event loop, and replaces
  app.state.served in one assignment. A lock taken without waiting keeps a
  second request from starting a second load, and every request that
  arrives during a load is served by the build that is ready. A newer
  build that fails verification, or whose load raises, becomes the served
  build with its error, never an older one. While the served build has an
  error, each recheck loads the newest build again even when it is the
  same build (a build copied into the builds folder by hand can be read
  before its files are complete), and replaces the served state only when
  the result differs, the error gone or changed. A recheck that cannot
  read the builds directory keeps the served build and logs the reason,
  with no path. Each switch writes one line to the facade's request
  log with the old and the new chain id and published_at. A pinned,
  explicit or default directory is never rechecked. /api/health, on its
  200 and its 503 answers, carries served (source, the folder's name,
  chain_id, build_id and published_at, the last three null for the legacy
  files), newest_published (folder, chain_id, build_id, published_at, read
  on every call; null when TERE4AI_BUILDS_DIR is not set or holds no
  published build, or cannot be read) and served_is_newest (the folder
  and the chain id compared together; null when there is no newest build
  to compare with); its other fields keep their values.
  Defense: a build published and not served is a build nobody reads, and
  a server that keeps an older build without saying so is a silent
  degradation; ordering by the time the publication records, not by a
  folder name or a file time, follows the record the publication writes
  last, and refusing a drifted newest build rather than falling back
  keeps every answer tied to one verified build.
  Cost if wrong: one module and two call sites in the MCP server, one
  module, a middleware and the handlers' reads in the facade, with their
  tests; no data and no model call.
  verify: src/tere4ai/graph_store/served_build.py (resolve_served,
  newest_published); src/tere4ai/mcp_server/server.py (_active, the
  start-up check _check_dump_integrity_at_startup);
  src/tere4ai/http_facade/served_state.py (ServedState, load_served_state,
  build_recheck_seconds, BuildFollower, health_fields);
  src/tere4ai/http_facade/app.py (the lifespan, the serve_one_build
  middleware, _served, /api/health); .env.example (TERE4AI_BUILDS_DIR,
  TERE4AI_BUILD_RECHECK_SECONDS); tests/unit/test_served_build.py,
  tests/unit/test_facade_newest_build.py (the switch with no restart, the
  request in flight answered from its own build, one load for two
  requests, the health fields in each source, a drifted newer build
  answered 503), tests/unit/published_builds.py (the mock published
  builds both files use); tests/unit/conftest.py (the autouse fixture that
  keeps the developer's TERE4AI_BUILDS_DIR and TERE4AI_DUMP_DIR out of
  every unit test).
  Amended 2026-10-18 (the same card; Jose, on the newest build being the
  gpt-6-sol re-judge by publication time: "THE LATEST BUILD IS THE GPT 6
  ASTRA WITH THE OPUS 5-5 AS A JUDGE"): a build whose norms or alignments
  file records, in its build block's extraction_models or alignment_models,
  a judge that fails DEC-07 (judge/config.py assert_independent_judge: an
  OpenAI-family judge, or the generator judging its own output) is a
  comparison build and never a candidate; a build that records no judge
  stays one. The builds made with the build-only patch (an OpenAI judge,
  refused on main by DEC-07) are therefore kept and never served. verify:
  served_build.py _judged_independently; tests/unit/test_served_build.py
  (a newer build judged by an OpenAI model not served, a self-judging
  build not served, a build recording no judge still a candidate).
  Note 2026-11-05 (B182): a published build's directory must also carry
  core_nodes.txt, the one-line list of the core ids that /api/units
  serves (http_facade/served_state.py reads it from the served directory
  and the route answers 503 without it); the four builds published before
  this note were assembled without the file and answered 503 from the day
  this decision made them the served directory, which the dashboard's
  campaign builder and review item sources read. The file is copied
  beside each build's published files and scripts/activate_build.py
  refuses a directory that lacks it. verify: tests/unit/test_publication.py
  (the CLI refuses a directory without core_nodes.txt).
- DEC-30: three names for the three served things and no other, an
  applicable requirement, a tailored requirement and the generation: the
  tool generate_control_backlog becomes generate_tailored_requirements,
  the word "backlog" leaves everything a person or a model reads, and
  "control", "item" and "backlog item" never name the tailored
  requirement again (added 2026-11-04; thesis task B181, brief
  sdd/2026-11-04-B181-three-names/brief.md revision 3 and its rulings R1
  to R15 in progress.md in the private research repository; spec G
  D-G90, spec F D-F42, spec W D-W38; the owner's words, 2026-11-04: "we
  can keep applicable requirements, sounds ok"; "ok the name control is
  bad, and item, such a confusion. lets normalise for tialroed
  requirement because thats what ive been calling it, can you change
  everywhere"; "it hurts me to see 'items'"; "ultimately, we are going
  to drop the word backlog, because it causes confusion, so we will only
  have applicable requirement and tailored requirement"; on the tool's
  name: "i want this, but can become a card to be done soon", then "do
  this card now"; on the brief's questions, the same day: Q1, the
  dashboard's page and count, "Tailored Requirements generations"; Q2,
  the routes, "yes"; Q3, the stored keys and values, "b but you do
  carefully : so there is no risk :)"). Engineering decision (one name per thing, the rule
  DEC-28 applied to the alignment words carried to the runtime tool;
  traceability, Section 13); it needs no literature grounding
  (AGENTS.md grounding bar).
  The three names. An applicable requirement is a judge-accepted norm
  served by get_applicable_requirements for the system's level and role,
  grouped by Article (the answer field requirements_by_article): one
  norm, nothing else; around it the selection's bookkeeping (the Article
  group, the application dates, the party it is served for). A tailored
  requirement is one entry the generator writes from the norms it was
  sent and the system's context (title, description, priority,
  requirement_type, norm_ids, suggested_evidence), judged by the runtime
  grounding judge. The generation is one call of the tool with its
  answer (the tailored requirements, the judge's verdict, the notes); the
  server takes any list of norm ids, and both clients send one Article's
  norms per call. "Backlog" named the generation, the list, the phase,
  the routes and the prompt family, and leaves every label, docstring,
  description, generated page and model-facing prompt; "engineering
  requirements" for the served norms (the public docs, the tool's
  docstring) reads "applicable requirements"; "requirement group" stays
  where it is a schema field or a function name (norms.schema.json,
  requirements.py _is_requirement_group) and reads "the Article's
  applicable requirements" in prose about what a system is served; a
  norm is still a norm where the sentence is about Layer 2 or the build
  ("the served norms", as above and in spec G D-G90 (2)). The reading
  rule of spec G D-G90 (6) applies to this file's earlier sections too:
  Sections 3 and 11 keep their prose of their day, read as "the
  Article's applicable requirements", the way the dated notes under
  DEC-19 and DEC-24 are read.
  The rule that sorts every occurrence (ruling R11 as Jose decided it,
  brief Q3, option (b): "b but you do carefully : so there is no risk
  :)"): every word changes, the live answer's keys, the tool's name, the
  routes and the index keys, the scope value, the prompts' model-facing
  words, every word a person reads, and a key or a value inside a stored
  row or a kept file, which is migrated to the new word, carefully: a
  database backup taken before the first migration, one migration per
  value, the row counts before and after printed and recorded, and the
  kept files rewritten by one script that maps the keys and values and
  proves its result equal to its input apart from the renamed keys and
  values, the files being under git so the change is reviewable and
  revertible; a rewritten record's digest (the dashboard's frozen
  snapshot digests and event fingerprints) is recomputed by the app's
  own functions and printed before and after, and a published build's
  digests never change. In this repository the kept file is the sibling
  demo-systems file tests/unit/test_report.py reads (the demo sessions
  under tests/fixtures/demo_sessions and demo/mcp_demo/sessions hold no
  generate call, so nothing in them is rewritten); the clients' stored
  rows and kept files are spec G D-G90 (5) and spec W D-W38. Two
  exceptions, each with its reason: (i) the signed records of DEC-24
  keep their v1 bytes, because a signature is over those bytes and the
  facade cannot re-sign a past record; they are read for display through
  the reader and refused by name on a new judge request (ruling R4
  stands); (ii) the published builds' files and chain records, the
  prompt directory names generate_backlog and runtime_grounding,
  judge_kind and the usage log lines already written stay, because a
  build's files are frozen under digests the chain record verifies
  (DEC-16, DEC-29) and the prompt name with its version is the record
  key of every build, run and evaluation record (DEC-28). The one reader
  per repository (ruling R6) stays for files a migration cannot reach (a
  stored v1 signed record; a file restored from a backup) and never
  mutates its input.
  The tool (ruling R1): registered and described as
  generate_tailored_requirements ("Generate judged tailored requirements
  from judge-accepted norms"); the key scope row of keys.py TOOL_SCOPES
  names it, and the scope value backlog_paid becomes
  tailored_requirements_paid (ruling R3: the issue command writes and
  accepts the new value only, the keys store maps the old value to the
  new one on load through one function so a key issued before keeps
  working, the usage log writes the new names from then on, and
  docs/PHASE2_DESIGN.md's scope table follows); the replay window names
  the new tool; the report's ingest keys the exchange by the new tool
  name, and its render heads the section "Tailored requirements" (before
  "Control backlog") and counts the figure "tailored requirements"
  (before "backlog items").
  The routes (ruling R5; confirmed by Jose, 2026-11-04, brief Q2: "yes"):
  POST /api/backlog and POST /api/backlog/judge become POST
  /api/tailored-requirements and
  POST /api/tailored-requirements/judge; the old paths are removed, not
  redirected, and both clients change in the same run (the B160 rule, no
  alias on the live input). The facade's index answer and
  /.well-known/tere4ai.json carry the keys tailored_requirements and
  tailored_requirements_judge in place of backlog and backlog_judge, and
  the llms.txt text names the route and the tool by their new names.
  The answer keys (ruling R2): items, dropped_items and merged_items
  become tailored_requirements, dropped_tailored_requirements and
  merged_tailored_requirements; judge_type_views keeps its name, one view
  per tailored requirement (DEC-19). A live answer never carries the old
  keys. A kept file that carries them is rewritten once by the script
  above; a file a migration cannot reach is read through one function
  per repository (ruling R6, the B160 pattern of features_of_record)
  that maps the three keys before any schema validation, copies and
  never mutates its input and keeps the new key when both are present
  (here: the report's ingest of a recorded session, and
  test_report.py's loose-envelope case, which reads the rewritten
  sibling file and asserts the new names). The missing_facts sentence "backlog items define
  required work; no project evidence has been evaluated against these
  norms yet" reads "tailored requirements define required work; no
  project evidence has been evaluated against these norms yet".
  The signed record (DEC-24, ruling R4): its bytes hold the route and
  the answer's core keys, so the format version becomes
  "tere4ai.signed_answer.v2" for both routes (signed.py's one constant;
  the evidence record takes v2 with its core unchanged). A v1 record
  presented to a judge route is refused by name before any model call,
  check_record before verify, since verify swallows RecordError and
  would answer "the signature does not verify"; a stored v1 record is
  still read for display by the clients, its bytes kept. The test
  vectors shared with the dashboard are regenerated.
  The prompts (rulings R1 and R12): generate_backlog v4 and
  runtime_grounding v4, a wording change only: "control", "item" and
  "backlog" leave the model-facing text, "tailored requirement" and "the
  tailored requirements" enter, the generator's output key follows the
  answer keys, and the checks, the rules and the worked examples'
  content do not change; v4 is the default and the version of record
  (eval/config_evaluated.yaml), and the evidence tool's judge reads
  runtime_grounding v4 too, its text changing only where it names the
  backlog. The prompt directories keep their names, as DEC-28 kept
  mapping_run_id: a prompt's name with its version is a record key in
  every build, run and evaluation record. v1 to v3 stay runnable with
  their input and their reply handling (DEC-28's rule), which needs the
  runtime judge's input rendered by prompt version: v1 to v3 receive
  {"tool": "generate_control_backlog", "items": [...]} and their
  type_views are parsed on the position key item, as today (backlog.py
  builds one input for every version at present, and v3's type_views
  rule fires only on the old tool name and the items key); v4 receives
  {"tool": "generate_tailored_requirements", "tailored_requirements":
  [...]} and its type_views are parsed on the position key
  tailored_requirement. docs/benchmark_cost_estimate.md is regenerated,
  since the prompts' lengths change.
  The cap sentence (ruling R7): the tool's docstring "capped at 10; any
  truncation is noted in the answer, never silent" and its copy in the
  generated docs/server/tools.md are removed, with a CHANGELOG line, and
  no cap is added: backlog.py has said "No caps: every norm given
  reaches the generator" since B71 (2026-09-08) and the tool body has
  none, so the sentence was stale text, not a behaviour.
  The old demo UI (web/, Next.js, last changed 2026-10-12, built by the
  CI) calls the facade's route and groups by Article; it follows the
  route and the keys, with its labels reworded ("4. Control backlog"
  becomes "4. Tailored requirements"; "3. Applicable requirements" is
  kept), and the /mcp-demo page is rebuilt from the kept sessions
  (steps 2 and 3 of its pipeline, no server call); the sessions hold no
  generate call, so nothing is re-recorded.
  Defense: a thing with five names is read five ways ("item" was the
  tailored requirement, a served norm, a benchmark case and a review
  item in the clients), and a name that survives only in signed bytes,
  frozen builds and prompt versions of their day is history a reader can
  date; a route removed rather than aliased keeps one live contract both
  clients follow; a record refused by its version before any model call
  tells the caller what it sent; a stored value migrated with a backup,
  counted rows and a reviewable rewrite keeps the data and the words one
  thing, and a reader for what a migration cannot reach keeps every
  recorded answer readable without touching what was signed.
  Cost if wrong: before B74, the tool name, two routes, three index
  keys, one scope value with its mapping, three answer keys, one version
  string with its refusal branch, two prompt files, one reader and the
  labels back, with no model call; the migrated rows back from the
  backup and the rewritten files back from git.
  verify: src/tere4ai/mcp_server/server.py (the registration, the
  description, the docstring without the cap sentence), keys.py
  (TOOL_SCOPES, the scope value, the mapping on load, the issue
  command's choices), replay.py (the tool name), backlog.py (the answer
  keys, the missing_facts sentence, the judge input rendered by prompt
  version, the type_views parsed by version);
  src/tere4ai/judge/runtime_grounding.py; src/tere4ai/http_facade/app.py
  (the routes, the index answer, /.well-known/tere4ai.json, llms.txt)
  and signed.py (FORMAT v2, check_record before verify);
  src/tere4ai/report/ingest.py and render.py (the exchange keyed by tool
  name, the one reader, the section and figure names);
  prompts/generate_backlog/v4.md, prompts/runtime_grounding/v4.md;
  eval/config_evaluated.yaml; scripts/estimate_benchmark_cost.py;
  docs/server/index.md and tools.md, README.md, SKILL.md and
  docs/PHASE2_DESIGN.md (regenerated by gen_server_docs or reworded by
  hand, the mkdocs site built strictly as the CI builds it);
  web/src/app/(demo)/assess/page.tsx and the /mcp-demo page;
  tests/unit/test_backlog.py, test_backlog_on_demand.py,
  test_http_facade.py, test_http_facade_judge_routes.py,
  test_http_facade_on_demand.py, test_signed_answer.py (the regenerated
  vectors, a v1 record refused by name before any request),
  test_mcp_keys.py (the old scope mapped on load, refused at issue),
  test_mcp_replay.py, test_report.py (the loose envelope read through
  the reader), test_report_judge_on_demand.py, test_runtime_grounding.py
  (the v3 and the v4 input and type_views), test_server_docs.py and
  test_server_docs_prose.py; tests/fixtures/inline_answers_golden.json
  regenerated; docs/benchmark_cost_estimate.md regenerated with v4;
  CHANGELOG.md names the contract change.

- DEC-31: each tailored requirement carries the HLEG requirements its
  cited norms are aligned to, joined at use time from the judged
  alignments, and a free facade route serves the same join for any groups
  of norm ids (added 2026-11-05; thesis task B183; the owner's words,
  2026-11-05: "HLEG requirements at use time is a most , again it is one
  of the top reasons of why TERE4AI exists"). Engineering decision (a
  deterministic read of data already judged and published, traceability,
  Section 13); it needs no literature grounding (AGENTS.md grounding bar).
  What is joined, and when: after the runtime grounding judge has given its
  verdict, generate_tailored_requirements adds to each tailored
  requirement the key hleg_requirements, one entry per HLEG requirement
  (in the order of the seven, hleg_id and name) holding the alignments of
  the norms the tailored requirement cites to it (alignment id, norm id,
  relation type, final score), and adds to the answer hleg_caveat, the
  caveat explain_requirement shows beside every alignment: the alignments
  are LLM-generated and not expert-validated. The join reads accepted
  alignment assertions (review_status accepted) of two relation types
  only, partially_operationalizes and supports; directly_operationalizes
  never reaches it as a use-time claim here, and related_to,
  conflicts_with, no_clear_relation and any assertion not accepted are
  left out. When the alignments payload is not loaded the answer carries
  hleg_requirements_unavailable with the reason and keeps everything the
  paid call produced.
  The judge never sees it: the HLEG content enters no prompt, no text the
  judge or the grounding check reads, and changes no status, verdict,
  confidence or note; the join takes the finished envelope and returns a
  copy that differs only by the keys it adds, on the MCP tool (replayed
  answers too) and on the facade's inline route. On demand is untouched:
  the answer of POST /api/tailored-requirements with judge on_demand and
  its signed record do not carry the keys, so the signed bytes and the
  judge routes do not change.
  As of 2026-11-05 (B183 follow-up, the owner's decision: the tool shows
  one relation type): each entry carries "relation": "supports", meaning in
  whole or in part, and the alignments carry alignment id, norm id and
  final score, no longer the stored relation type; the join still reads the
  two stored kinds, nothing stored changes, and explain_requirement and
  trace_alignment stay the audit view of the stored type.
  The route: POST /api/hleg-requirements, free and deterministic (no model
  client is built), takes {"norm_id_groups": [[norm id, ...], ...]} (1 to
  500 groups of at most 200 ids, 422 beyond that) and answers {"groups",
  "caveat", "graph_version", "norms_build"}, one group per group sent, in
  order, each group the list of entries above; an unknown norm id gives an
  empty group, never an error; 503 with the payload of the alignments
  check when alignments_core.json is missing. A client with the tailored
  requirements of a judged-on-demand generation asks this route for their
  HLEG requirements.
  Defense: an HLEG requirement is one of the reasons TERE4AI exists, so a
  tailored requirement shows it where the developer reads it, from the
  alignments the build already judged, with the caveat beside it and
  without letting an unjudged text reach the judge. Cost if wrong: one
  module, two call sites and one route; no data and no model call.
  verify: src/tere4ai/mcp_server/hleg_requirements.py (hleg_requirements_of,
  with_hleg_requirements); src/tere4ai/mcp_server/server.py
  (generate_tailored_requirements); src/tere4ai/http_facade/app.py (the
  inline route, hleg_requirements_route); tests/unit/test_hleg_requirements.py
  (the two relation types only, accepted only, the judge's input free of
  every HLEG word, status and verdict equal without alignments, replay,
  on demand without the keys, the route's groups, limits, 503, no model
  client); CHANGELOG.md names the contract change.

- DEC-32: what a fact of the classifier means is the provision it is read
  for: each of the 25 uses listed in Annex III is one fact, whose
  description quotes the whole text of its legal unit (added 2026-11-26;
  thesis task B184, spec G D-G91, brief and rulings R1 to R12 in
  sdd/2026-11-26-B184-fact-definitions/ in the private research
  repository; Jose's words are those D-G91 quotes, among them, on the
  design, "if the elicited fact is the bigger domain ... then it COULD be
  chosen which one of them, 5a, 5b, 5c, 5d", and, on the Commission's
  draft guidelines on high-risk classification, "this cant guide OUR
  decision on what is elicited fact"). Engineering decision (what the
  facts mean, read from the Act's text, REF-01); it needs no literature
  grounding (AGENTS.md grounding bar).
  The facts (D-G91 (1)). Annex III lists 25 uses (point 1 (a) to (c),
  point 2, point 3 (a) to (d), point 4 (a) and (b), point 5 (a) to (d),
  point 6 (a) to (e), point 7 (a) to (d), point 8 (a) and (b)), and each
  is one fact. Six keep the names they had; the nineteen new ones are
  named by point and one word (annex_iii_4b_work_relationships). The
  description of each quotes the whole text of its legal unit, exceptions
  included, and a system inside an exception answers no; a test compares
  each quotation with the unit's text in the build and fails on a
  quotation cut short. The opening words of points 1, 6 and 7 ("in so far
  as their use is permitted under relevant Union or national law") are
  printed and are not a fact. The six broad facts and
  preparatory_or_narrow_procedural_task leave the schema; an input that
  carries one is rejected_as_unsupported, as any fact outside the schema
  is. Each of the 25 carries x-annex-iii-area (1 to 8) and
  x-annex-iii-use ("4(b)"; "2" for point 2), and the flags object carries
  x-annex-iii-areas, the eight headings in the Act's words, so that a
  client groups the facts and keeps no list of its own.
  The rule (D-G91 (2)). A point matches when one of its listed-use facts
  is true; point 1 also matches on real_time_remote_biometric_public;
  points 2 to 8 still match on the system's domain, which stops counting
  only when every listed use of the point is known false; an unknown
  listed-use fact is named among the missing facts and blocks
  minimal_risk. The answer gains annex_iii_listed_uses, the legal units
  of every listed use that is true, and cites each of them beside the
  matched point. A match by the domain alone keeps the status it has
  today until B185.
  The purpose of law enforcement (D-G91 (3), (4)). Article 5(1)(h) reads
  the fact law_enforcement_purpose, defined by Article 3(46), and no
  Annex III fact. This amends DEC-18 for point (h): it is proven with
  real_time_remote_biometric_public and law_enforcement_purpose both
  true, and ruled out when either is known false; with the first true and
  the purpose unknown the answer is marked for human review and names
  the purpose. When point (h) is the only prohibition that fired, the
  answer and the applicable requirements say that the Act prohibits the
  use for the purposes of law enforcement in publicly accessible spaces,
  that point (h) does not prohibit placing on the market, and that the
  system is listed in Annex III point 1(a); the level stays
  unacceptable_risk and no requirement is served.
  The readings (D-G91 (5) to (7)). emotion_recognition_workplace_or_education
  means inference from biometric data, as Article 3(39) defines an
  emotion recognition system, which is the project's reading, recorded as
  a reading; the drowsiness example leaves the prompt (recital 18). Three
  entailments come from the definitions (biometric_categorisation entails
  biometric_categorisation_system and the point 1(b) fact;
  real_time_remote_biometric_public entails biometric_identification;
  emotion_recognition_workplace_or_education entails emotion_recognition):
  a narrower fact true with the wider one false reads the wider as true,
  names the pair in fact_conflicts and among the missing facts, and gives
  requires_human_review with confidence 0.5; the wider fact unknown reads
  as true with a line in the rationale and no entry. The narrower fact is
  never changed, and the facts are corrected once, where
  classify_ai_system receives them. The Article 6(3) fact of points (a)
  and (d) is split into narrow_procedural_task and preparatory_task, each
  with its quotation and neither depending on autonomy.
  The prompt of record becomes elicit_features v9; v8 stays as the prompt
  of tag v2.0.0-beta.1, whose records are not adapted. Overtaken: DEC-30's
  sentence on the demo sessions, "hold no generate call, so nothing in
  them is rewritten", read the sessions of its day; B184 records them
  again in the new facts.
  Considered and not taken: all 25 facts renamed to one form, or named by
  point only (the six names are in every record of the tag, and a name
  with no word says nothing); point (h) taking the level high_risk for a
  provider (it changes what the level means, a larger decision, and the
  limit that such a provider is served no requirement goes to the
  threats register); refusing an input whose facts contradict a
  definition, or treating the wider fact as unknown (the first stops the
  work, the second gives a more settled answer to a system that answered
  no than to one that did not answer); keeping the Article 6(3) fact
  whole (one answer cannot say which of two points holds); a "none of
  these" control on an area (an answer the Act does not ask for).
  Defense: a fact named for a provision and defined by its words can be
  checked against the Act line by line, where a broad fact with a short
  description asked the elicitor and a person to decide a legal question
  the classifier then read as settled. Cost if wrong: before the next
  paid run, a schema, a rule table, a prompt and the recordings to
  redo, with no model call; after it, every elicitation made under the
  facts and every case answered under them.
  verify: schema/json_schemas/system_features.schema.json (the 25 facts,
  x-annex-iii-area, x-annex-iii-use, x-annex-iii-areas);
  tests/unit/test_annex_iii_facts.py (the whole-quotation test against
  the build's node texts, the area headings, the opening words);
  tests/unit/flags_of_record.py (the facts and rule tables of tag
  v2.0.0-beta.1, which the tests of prompts v5 to v8 read);
  tests/unit/test_elicit_envelope.py (the flag count). Completed in task
  10 with the rule, the prompt and the answer's fields.
  Completed 2026-11-26 (B184 task 10), as built; where this paragraph and
  the text above differ, this paragraph describes the code.
  The facts. The flags object of the schema holds 54 facts. Seven left
  it: the six broad facts (education_scoring_or_access,
  employment_decisions, essential_services_access, law_enforcement_use,
  migration_asylum_border_use, justice_democratic_use) and
  preparatory_or_narrow_procedural_task; 22 joined it: the nineteen new
  listed uses, law_enforcement_purpose, narrow_procedural_task and
  preparatory_task. The 25 listed uses stand together in point order, 1(a)
  to 8(b), each with x-annex-iii-area and x-annex-iii-use, and the keys
  "1" to "8" of x-annex-iii-areas hold each point's heading, the node
  text before its first ": " (ruling P1). An input that carries a removed
  fact is refused by the schema as rejected_as_unsupported, the fact
  named and no rule run; that answer carries annex_iii_listed_uses and
  fact_conflicts as empty lists. The twelve facts of points 1, 6 and 7
  add the rule for the answer: "Answer for the use the system is intended
  for; whether that use is permitted under Union or national law is not
  part of this fact." (ruling R15). real_time_remote_biometric_public
  quotes the whole of Article 3(42) and 3(44), the point 2 fact Article
  6(1a) and 6(1b), and emotion_recognition_workplace_or_education is
  defined on biometric data, as Article 3(39) defines an emotion
  recognition system.
  The rule. ANNEX_III_RULES (classify.py) holds for each of the eight
  points its node, its listed uses as pairs of fact and legal unit,
  also_matching (point 1 only: real_time_remote_biometric_public with
  unit 1(a), which matches the point and does not count for the domain)
  and its domain words. A point matches on a true listed use, on
  also_matching, or on its domain until every listed use of the point is
  known false; the first match in point order is annex_iii_category, and
  its node is cited with Article 6(2) as before. annex_iii_listed_uses,
  the function and the answer field, holds the legal units of every
  listed use that is true after the entailments, of every point, in point
  order; it is empty on a match by the domain alone. Each of those units
  is cited, node and span, beside the matched point, with one rationale
  line after the core's lines, "Annex III listed use true: flag <fact> is
  true for <unit>; cited with the answer", for every unit but the one the
  first "rule high_risk" line already names (rulings P7, P10). Two exits
  cite none: the rejected input, where no rule ran, and the
  unacceptable_risk exit, where only the Article 5 provisions are cited
  and the field still names the listed uses (ruling R14; USER.md: a
  prohibited system gets only the Article 5 prohibition citation and a
  message; D-G91 (10) carries the dated correction). An unknown listed
  use is named among the missing facts and keeps the answer from
  minimal_risk.
  Point (h). Article 5(1)(h) reads real_time_remote_biometric_public and
  law_enforcement_purpose (Article 3(46)), as the dated amendment of
  DEC-18 states. When the classification cites point (h) and no other
  Article 5 point, its legal_status_notes line for point (h) ends with
  POINT_H_PRACTICE_NOTE_END ("point (h) prohibits the use for the
  purposes of law enforcement in publicly accessible spaces and does not
  prohibit placing on the market; the system is listed in Annex III point
  1(a), and no tailored requirement can make the prohibited use
  permissible"), and get_applicable_requirements, which reads the point
  that fired from the classification's cited provisions, answers
  PROHIBITED_MESSAGE_POINT_H and serves no requirement. With another
  point beside it every line and the message keep the general sentence.
  The level is unacceptable_risk in both cases.
  The entailments. FACT_ENTAILMENTS holds four pairs of narrower and
  wider fact with the provision of the definition: biometric_categorisation
  with biometric_categorisation_system (Article 3(40)) and with
  biometric_categorisation_sensitive_or_protected_attributes (Annex III
  point 1(b)), real_time_remote_biometric_public with
  biometric_identification (Article 3(42)), and
  emotion_recognition_workplace_or_education with emotion_recognition
  (Article 3(39)) (ruling P9). classify_ai_system applies them once, by
  apply_entailments, before any rule reads the facts, so the level, the
  Article 50 duties, the Article 27 block, high_risk_routes and
  annex_iii_listed_uses read the same facts; the caller's input is never
  changed. A narrower fact true with its wider fact false reads the wider
  as true and gives an entry in fact_conflicts (narrower, wider,
  provision, note), the note among the missing facts, the status
  requires_human_review and the confidence 0.5 on every exit, the
  unacceptable_risk exit included, the level unchanged. The wider fact
  absent reads as true with one rationale line and no entry, so a settled
  prohibition stays settled. fact_conflicts is on every answer, an empty
  list when there is none, and an exception answered yes beside its
  practice answered no gives no entry. The mark reaches the Article 27
  block, computed after it (ruling P11): the block is unknown and its
  reason names the conflict, on the unacceptable_risk exit too. The
  applicable requirements read fact_conflicts from the classification
  they are given: a marked prohibited classification keeps the status
  requires_human_review and its confidence and is still served no
  requirement, and a marked high-risk one is served provisional
  requirements with the conflict lines among the missing facts.
  Article 6(3). ARTICLE_6_3_CONDITIONS holds one fact per point:
  narrow_procedural_task (a), improves_previous_human_activity (b),
  detects_patterns_without_replacing_human_assessment (c) and
  preparatory_task (d). A true condition beside an Annex III match flags
  the derogation candidate whatever the autonomy field says, and
  profiling_of_natural_persons true cancels it (the third subparagraph).
  The advisory condition of the earlier combined fact is gone: no
  classification rule reads autonomy, and the schema's description of
  autonomy says so (ruling R5). A candidacy holds the Article 27 block at
  unknown as before, and the level never drops.
  The prompt. elicit_features v9 is the default (elicitor.py
  DEFAULT_PROMPT_VERSION) and the prompt of record: it asks the 54 facts,
  the 25 listed uses under one heading per point with each use's legal
  unit printed from the build, law_enforcement_purpose under Article
  5(1)(h), the two Article 6(3) facts, and recital 18 as context under
  the emotion recognition facts; the driver drowsiness example of v8 is
  gone. v8 stays as the prompt of tag v2.0.0-beta.1. A field or flag the
  reply proposes outside the schema is not kept and is named once in the
  notes: "<path> was proposed but is not a fact of the schema; it was not
  kept". Section 11 (5)'s "The elicitor prompt is v7" stays as written,
  the version of its day.
  The records. The demo sessions under tests/fixtures/demo_sessions and
  demo/mcp_demo/sessions are recorded again in the new facts, each
  request translated by the plan's rule for recorded systems; the demo
  site's assess page reads the facts from GET /api/schema/system_features
  and groups them under the area headings. eval/gold/gold_seed.json, an
  input of the ablation, is rewritten in the new facts (its description
  lists each change); the other files of eval/ stay records of the tag.
  tests/unit/test_removed_facts_guard.py fails on a tracked file that
  names a removed fact and is not on its allowed list, where each entry
  carries its reason, and on an allowance whose file no longer names one.
  scripts/run_ablations.py stops with exit code 2, before the live gate
  and any model client, when the stored facts of an item it would
  classify do not fit the schema, on the main run and the pilot run
  alike, so no such item is scored as a wrong answer (ruling R16); its
  advice to elicit again is given only when facts outside the schema were
  found. scripts/draft_gold_candidates.py's draft mode writes facts of the
  tag, so at this commit it refuses with exit code 2 and is run at the
  tag.
  Not done in this decision: the domain words and the certainty of an
  answer matched by the domain alone are card B185, and until then such a
  match keeps the status it had; no fact of the Act's scope (Article 2) is
  added; the Article 50 exceptions stay undecided by the rules (DEC-18);
  the pair of point 6(e) and profiling_of_natural_persons is left open;
  the note for a fact conflict beside an Article 6(3) candidacy and the
  words "known fact" of the Article 50 note are left to B185.
  verify (task 10): src/tere4ai/mcp_server/classify.py (ANNEX_III_RULES,
  annex_iii_listed_uses, _cite_listed_uses, apply_entailments,
  FACT_ENTAILMENTS, POINT_H_PRACTICE_NOTE_END, ARTICLE_6_3_CONDITIONS,
  classify_ai_system); src/tere4ai/mcp_server/requirements.py
  (PROHIBITED_MESSAGE_POINT_H, the conflict mark); src/tere4ai/mcp_server/
  fria.py (FACT_CONFLICT_REASON); prompts/elicit_features/v9.md;
  src/tere4ai/elicit_features/elicitor.py (DEFAULT_PROMPT_VERSION,
  OUTSIDE_SCHEMA_NOTE); scripts/rerecord_demo_sessions.py;
  scripts/run_ablations.py (stored_facts_refusal);
  scripts/draft_gold_candidates.py; tests/unit/test_annex_iii_facts.py,
  test_listed_uses.py, test_point_h_purpose.py, test_fact_entailments.py,
  test_article_6_3_split.py, test_features_schema_descriptions.py,
  test_elicit_prompt_v9.py, test_removed_facts_guard.py,
  test_demo_session_parity.py, test_run_ablations_stored_facts.py and
  test_gold_drafting.py; CHANGELOG.md names the contract change.
  Added 2026-11-26 (B184 task 10, after its review).
  Names: the nineteen new facts are named by point and one or two words
  (ruling P2; annex_iii_3c_education_level, annex_iii_4b_work_relationships),
  which corrects "one word" in the text of 2026-11-26 above.
  The domain words until B185. ANNEX_III_RULES holds nine domain words:
  critical_infrastructure (point 2), education (point 3), employment
  (point 4), healthcare, banking and insurance (point 5),
  law_enforcement (point 6), migration (point 7) and justice (point 8).
  The domain rule keeps its form but reads every listed use of the point,
  so a domain word now counts where the main fact of the point at tag
  v2.0.0-beta.1 was known false and a narrower fact unknown. Domain
  banking, points 5(a), 5(c) and 5(d) false, 5(b) unknown and every other
  fact false: high_risk through point 5, status potentially_applicable,
  confidence 1.0, no listed use, and flags.creditworthiness_evaluation
  named among the missing facts. At the tag the corresponding input
  (essential_services_access false, 5(b) unknown, every other fact false)
  gave undetermined, requires_human_review, confidence 0.5. Such an answer
  raises the level with full confidence on the domain word alone. Reading
  the owner's rule for an area ("ruled out only when every use of it is
  answered no") on the nine domain words is Claude's ruling (R10; cost if
  wrong: more domain-only high_risk answers for the days between the two
  cards). Card B185 makes a high-risk answer that rests on the domain
  alone say so and marks it for human review.
  Point (h) with the purpose unknown: with
  real_time_remote_biometric_public true and law_enforcement_purpose
  unknown (the other facts false) the answer is high_risk through point
  1(a), unacceptable_risk null, status requires_human_review, confidence
  0.5, not undetermined.
  The schema: real_time_remote_biometric_public carries neither
  x-annex-iii-area nor x-annex-iii-use, so a client shows it as it shows
  the facts outside Annex III.
  Article 6(3) and the Article 27 block: the split makes a candidacy more
  frequent, since at the tag the combined fact raised it only with the
  autonomy advisory. On a system with both high-risk routes (Article 6(1)
  and Article 6(2)) the Article 27 block says that the classification
  flags an Article 6(3) candidacy while the answer's
  article_6_3_exception_candidate is false (the 2026-07-20 audit's D7),
  which is handed to card B185.
  Exceptions: quoting each listed use whole lets a system inside an
  exception answer no where the broad fact was answered yes (financial
  fraud detection in 5(b), the verification of travel documents in 7(d),
  "tools used to organise, optimise or structure political campaigns from
  an administrative or logistical point of view" in 8(b)); the lower
  level that follows is the Act's.
  gold_seed.json: a removed fact that was false became false on every
  listed use of its point, one that was absent stayed absent, and one that
  was true became the listed use its item's description states (gold:cls-02
  annex_iii_5d_emergency_calls; gold:cls-05 annex_iii_4a_recruitment and
  preparatory_task); only system_features.flags changed (gold:cls-02 to
  cls-05), the
  descriptions, gold answers, gold_citations and notes as written (ruling
  P13).
  The recordings: the demo sessions under demo/mcp_demo/sessions were
  recorded on build-bab25bf2e5d6+chain-24ea1a5ab6ca; the earlier ones were
  of build-3b753e5e9297+chain-7442562dce5c. The changes of the counts
  shown with them (the high-risk session's returned requirements 277 to
  336, the limited-risk session's 13 to 21) come from that change of
  build, not from DEC-32. The sessions under tests/fixtures/demo_sessions
  carry build-bab25bf2e5d6, read from data/graph_dumps. (Corrected 2026-11-26 after the re-review: this holds for the classification answers of those sessions; the applicable requirements answers of credscore-highrisk.jsonl and shopbot-transparency.jsonl carry norms_build_id build-3b753e5e9297, the build of data/graph_dumps/norms_core.json, from which scripts/rerecord_demo_sessions.py records them.) Added 2026-11-26 (B184, after the stress harness was run on the finished code): the applicable requirements of a prohibited classification marked for human review by a fact conflict carry every missing fact of that classification, as the requirements of every other unsettled classification do; a settled prohibited classification carries none.
  Added 2026-11-26 (B184, after the two whole-change reviews):
  annex_iii_category is the first matching point when Annex III decided the
  level and null when the Article 6(1) route or a prohibition decided it,
  even when annex_iii_listed_uses names a listed use; on the Article 6(1)
  exit the listed-use units are cited without their point and without
  Article 6(2). An Annex I Section B product with a domain word and one
  listed use of that point unknown (the point's other listed uses false,
  every other fact known) now takes the Annex III route on the domain
  alone, settled (status potentially_applicable, confidence 1.0), with the
  Chapter III requirements served, where tag v2.0.0-beta.1 marked it for
  review and served none (probe of the same day, domain banking, every
  other fact false: life_health_insurance_risk_pricing unknown gives
  high_risk_routes article_6_1 and article_6_2 and 236 requirements
  served, as point 5(a) unknown does; at the tag the same input gave the
  Article 6(1) route only, requires_human_review, none served). This is the study's finding 4
  made more frequent by the domain rule reading every listed use (R10), and
  card B185 owns it.
  Three fixed texts came with the same reviews. An input that carries a
  removed fact is still rejected_as_unsupported, and after the schema's own
  error line the answer names, for each removed fact it carries, the facts
  that replace it (REMOVED_FACT_REPLACEMENTS). A prohibited answer marked by
  a fact conflict ends each of its prohibited-practice notes, and its
  applicable requirements message, with one clause saying that it rests on
  the facts as read and stands for human review
  (PROHIBITION_FACT_CONFLICT_CLAUSE); an unmarked prohibited answer keeps
  its sentences. The applicable requirements read the point that fired from
  the answer's own rationale when they are given the bare answer, so point
  (h) alone gets its own message in both forms; a bare answer that names no
  point gets a message that makes no statement about placing on the market
  (PROHIBITED_MESSAGE_POINT_NOT_NAMED), and for points (ba) and (bb) the
  bare form does not carry the Article 5(1a) and 5(1b) citations the
  envelope form carries. The ablation harness also refuses stored facts
  elicited by a prompt other than the prompt of record, where the facts
  file records its prompt version.
  Not done in this decision, the benchmark features: 12 of the 32 items of
  eval/gold/benchmark_features.json and 92 of the 339 of
  eval/gold/benchmark_features_full.json carry facts of the earlier
  prompts (a removed fact in each), so a main run of the ablation harness
  stops (ruling R16) until those features are elicited again with prompt
  v9, a paid run that needs the owner's word.
  Considered and not taken, added: Article 5(1)(f) without the biometric
  basis (D-G91, brief Q3); the reading taken follows Article 3(39), and
  its cost if wrong is that an emotion inference tool that uses no
  biometric data is not marked prohibited under point (f) (ruling R3).
  Amended 2026-11-26 (B185, DEC-33): DEC-33 changes four statements of
  this decision. The rule: a listed use that is true decides the Annex III
  point, and the domain is read only when no listed use of any point is
  true; the domain is one of the eight areas of Annex III or
  none_of_these_areas, and the domain words of "The domain words until
  B185" above that are not values of the list (healthcare, banking and
  insurance) are refused with the schema's message. A match by the domain
  alone, which this decision kept settled with confidence 1.0 (ruling
  R10), is now high_risk on the area alone, with annex_iii_category null,
  annex_iii_area_unconfirmed set, high_risk_routes empty,
  requires_human_review and confidence 0.5; the Section B product of the
  probe above (domain banking, one point 5 use unknown) is served as
  Section B under Article 2(2), with essential_services as its domain,
  and is no longer moved to the Annex III route on the domain. Article
  6(3): article_6_3_exception_candidate is null when a condition is
  unknown and none is true, and on a system with both routes it describes
  the Annex III part, which closes the audit's D7 handed to B185 above.
  The prompt: the text above that names elicit_features v9 as the default
  and the prompt of record, and the sentence that the benchmark features
  wait for elicitation with prompt v9, are of their day; the prompt of
  record is elicit_features v10, and the benchmark features are elicited
  again with it. The flags object holds 56 facts, the two of Article
  50(4) added. The words "known fact" of the Article 50 note and the note
  for a fact conflict beside an Article 6(3) candidacy, left to B185
  above, are done: the note says "a fact that is true", and the causes of
  review are named together, in order, by review_causes.py.
  Amended 2026-12-01 (B187, DEC-34): the sentence above, "the prompt of
  record is elicit_features v10, and the benchmark features are elicited
  again with it", is of its day; the prompt of record is elicit_features
  v11 since DEC-34, v10 stays the prompt of B185's record, and the facts
  elicited with v10 are refused by a run that names them until they are
  elicited again with v11.
  Amended 2026-12-01 (B191, DEC-35): the prompt of record is
  elicit_features v12 since DEC-35, v11 stays the prompt of B187's record,
  and facts elicited with v11 or earlier are refused by a run that names
  them until they are elicited again with v12.
- DEC-33: the classifier's domain is a closed list of the eight areas of
  Annex III and none_of_these_areas, and a listed use decides: the domain
  is read only when no listed use of any point is true, a level that rests
  on the area alone says so and is marked for human review, and no value
  of the domain is a reason to read a fact as false (added 2026-11-26;
  thesis task B185, spec G D-G92 and the rulings of its plan in
  sdd/2026-11-26-B185-domain-and-certainty/ in the private research
  repository; Jose's words are those D-G92 quotes: on a sector word with
  nothing else known, "i think it should be high risk, and then flagged
  for human review"; on the values, "looks better that they are comming
  from Annex III lists", "i dont think you should change the name fo r
  that but add a tip in the dashboard to show these", and on a typed
  value "it doesnt seem like a good idea"; on an absent fact, "this should
  be addressed definetely, because it looks like a silent 'no' and the
  human can miss this"). Engineering decision (what the input means and
  how certain an answer says it is, read from the Act's text, REF-01); it
  needs no literature grounding (AGENTS.md grounding bar). D-G92 was
  corrected after its second review by items (i) to (xi) and after the
  plan's review by three added rules; this entry states the corrected
  text.
  The values. domain is one of nine values or unknown (null or absent):
  biometrics (Annex III point 1), critical_infrastructure (2), education
  (3), employment (4), essential_services (5), law_enforcement (6),
  migration (7), justice (8) and none_of_these_areas. The schema lists
  them (enum), maps each of the eight to its area number
  (x-annex-iii-area-values), from which a client shows the Act's heading
  of the point (the flags object's x-annex-iii-areas), and holds the one
  wording of the refusal (x-refusal) with the messages for the four words
  that left the list (x-removed-values). Any other value, a string with
  another case or a space added, a list or a number included, is refused
  as an input outside the schema (rejected_as_unsupported), and the
  refusal reads "domain '<value>' is not a value of the schema"; for
  healthcare, banking and insurance it adds "use essential_services if
  the system is in the area of Annex III point 5, none_of_these_areas if
  it is in none of the eight areas, or leave the domain unknown", and for
  consumer "use none_of_these_areas if the system is in none of the eight
  areas, or leave the domain unknown". No trimming and no change of case
  is applied. domain is the area a person places the system in; it says
  nothing about any listed use. A refused input returns before any lookup
  by domain and carries no Article 27(1) block.
  A listed use decides (D-G92 (2), (ii)). The Annex III point of the
  answer is the first point, in order 1 to 8, with a listed use that is
  true, as answered or by a definition of the Act (point 1 also on
  real-time remote biometric identification in publicly accessible
  spaces). This amends DEC-32 for D-G91 (2): the domain's point is read
  only when no listed use of any point is true.
  The area alone (D-G92 (3)). When no listed use is true, the domain names
  an area, at least one listed use of that area is unknown and the
  Article 6(1) route is not proven, the level is high_risk on the area
  alone: the point is carried in a new field, annex_iii_area_unconfirmed,
  with annex_iii_category null and high_risk_routes empty; a fixed line
  says that the level rests on the area alone, that no listed use of the
  point is confirmed, and names the unknown listed uses; no listed use is
  cited; the status is requires_human_review and the confidence 0.5. The
  answer cites Article 6(2) and the legal unit of the point and is dated
  as an Annex III system (vii). The applicable requirements of Chapter
  III are served as on any answer marked for review, with a note that
  gives this cause, and an answer that carries a point in that field with
  high_risk_routes empty is unsettled for the applicable requirements and
  for trace_implementation whether or not an envelope came with it (i).
  Point 1 gains this answer (domain biometrics). When every listed use of
  the area is known false the area stops counting and the answer says so
  in one line.
  None of these areas (D-G92 (4), (iii)). The classifier cannot tell a
  person's statement from a value a model proposed or a stored value, so
  this value is never a reason to read a listed use as no: an unknown
  listed use stays unknown and is named. A listed use that is true beside
  this value is not a contradiction of a definition of the Act and goes
  into a field of its own, area_conflicts, one entry per such listed use
  (the domain value, the fact and the note "domain is none_of_these_areas
  while flags.<fact> is true; the fact keeps its effect"); the answer is
  marked for human review on every exit, unacceptable_risk included, as
  an entry of fact_conflicts marks it, and the true fact keeps its
  effect. The elicitor's code drops a proposed none_of_these_areas as a
  dropped fact, whatever the prompt says, and a proposed value outside the
  list with the refusal, and no client applies one from a proposal.
  Routes that rest on an area (D-G92 (5), (vi), (vii)). high_risk_routes
  holds the routes that hold on confirmed facts and never a route that
  rests on the area. A product high-risk under Article 6(1) keeps that
  route whatever the domain; when the domain names an area whose listed
  uses are not all known false and none is true, annex_iii_area_unconfirmed
  carries the point and a fixed line says that the Annex III scope is not
  confirmed, and the answer is cited and dated as on the Article 6(1)
  route alone. An Annex I Section B product in that case is served as
  Section B, the provisions Article 2(2) names (D-G68): the check that
  moves a Section B product to Annex III, and the check that leaves the
  Annex I section unnamed, read listed uses that are true and never the
  domain.
  The Article 27(1) block (D-G92 (5), (v), and the rule added after the
  plan's review). This amends DEC-14: the block never counts a point that
  rests on the area as a confirmed area. When the area alone gives the
  level, the block answers unknown, with a sentence that names the area
  and its unknown listed uses, before any other reading; beside a proven
  Article 6(1) route it answers as for that route when the point is 2 and
  unknown otherwise, with the same sentence. Every cause that holds is
  named, the area first.
  Article 6(3) (D-G92 (6), (iv), passage (k)). article_6_3_exception_candidate
  describes an answer that has an Annex III point, a listed use that is
  true or a point that rests on the area: true when a condition (points
  (a) to (d)) is true and profiling is not true; false when profiling is
  true or every condition is false; null, shown as unknown, otherwise,
  with an unknown condition or unknown profiling named among the missing
  facts. On every other answer it is false and no condition fact is
  named. The level stays high_risk; an unknown candidate changes neither
  the status nor the Article 27(1) block, which holds at unknown for a
  candidate only when the field is true. A true candidate marks the
  answer for human review when Annex III decides what is served (Article
  6(1) does not also make the system high-risk, or its product
  legislation is in Annex I Section B); on a system with both routes the
  field follows this rule and the status stays what the Article 6(1)
  route gives. With a candidate, a fixed line cites Article 6(4): a
  provider who considers that the system is not high-risk documents the
  assessment before placing on the market or putting into service,
  registers under Article 49(2), and provides the documentation to the
  national competent authorities on request.
  Article 50 (D-G92 (7), (x)). This amends DEC-18: Article 50 is named on
  every exit on which it can apply (not a refused input, not
  unacceptable_risk, not a Section B product served under Article 2(2)),
  an unknown trigger fact named there. Paragraph 4 gains two facts, one
  for each duty of the paragraph, each quoting its sentence: a deep fake
  as Article 3(60) defines it, and text published to inform the public on
  matters of public interest. A use authorised by law to detect, prevent,
  investigate or prosecute criminal offences answers no; for the text
  also where the content has had human review or editorial control under
  a person's editorial responsibility; content that is part of an
  evidently artistic, creative, satirical or fictional work answers yes,
  since the duty stays and only its manner changes, which the answer's
  note states. A true fact is a trigger of limited_risk like the other
  Article 50 facts; a deep fake fact does not make
  generates_synthetic_content follow. The answer's note no longer says
  that paragraph 4 is not decided by the rules; paragraph 5 stays so. The
  facts of Article 50(1) and (2) keep their meaning.
  The sentences (D-G92 (8), (9)). Every fixed sentence that gives a reason
  for review, in the answer, the Article 27(1) block and the note of the
  applicable requirements, names the causes that hold, all of them, in
  this order: an unknown Article 5 fact; facts that contradict a
  definition; a listed use true beside none_of_these_areas; the area
  alone; an Article 6(3) candidate; an open Article 6(1) route; an unknown
  listed use. No sentence names a change to unacceptable_risk when
  unacceptable_risk is false. The Article 50 note says "a fact that is
  true". A system on both routes cites Article 6(1) and Article 6(2). The
  two deployer facts quote Article 27(1) and say that the Act defines
  neither category; purposes and affected_persons say that no
  classification rule reads them.
  The clients and the records (D-G92 (10), (11), (xi)). The area is chosen
  first, from the nine values under the Act's headings, with the listed
  uses of the chosen area under it; changing the area keeps every answer
  of every area, opening another area never changes domain, and an area
  with answers shows their count. The dashboard shows a tip beside the
  choice with, per area, the Act's heading and listed uses and, under
  them, the words of the Commission's draft guidelines on the
  classification of high-risk AI systems (19 May 2026), labelled as the
  Commission's draft and not binding, with the link; the other clients
  show the Act's headings and listed uses. The draft decides no fact and
  no rule. A stored domain outside the list is shown with the refusal's
  message and corrected by the person. The elicitation prompt becomes
  v10, in which the model proposes an area only from the description's
  own words. Stored inputs of the tests, the demo sessions, the presets,
  the dashboard's examples and the answer key are converted: a word that
  named Annex III point 5 becomes essential_services only where the
  description states a listed use of point 5, and unknown otherwise; any
  other word becomes the value of the area whose listed use the
  description states, and unknown otherwise; no conversion writes
  none_of_these_areas; each conversion is listed for the owner. Runs made
  before this decision are read with tag v2.0.0-beta.1.
  Amended 2026-12-01 (B187, DEC-34): the elicitation prompt of record is
  v11, v10 with one passage on how the Commission's guidelines on Article
  50 read two facts and one more flag in its closing example; v10 stays
  the prompt of B185's record.
  Amended 2026-12-01 (B191, DEC-35): the elicitation prompt of record is
  v12, v11 checked fact by fact; v11 stays the prompt of B187's record.
  Considered and not taken: positional identifiers or the headings as
  values; reading unknown listed uses as no on the value
  none_of_these_areas, a confident low answer on a value no person may
  have stated; a review mark for an unknown candidate; giving the facts
  of Article 50(1) and (2) a narrower meaning, which would lower stored
  answers; a domain of several values; trimming or case folding a given
  domain (the free-text normalisation of the 2026-07-20 audit, D8, which
  the closed list makes unneeded).
  Defense: a sector word read as an Annex III point gave a high-risk
  answer with full confidence on a word no listed use confirmed, and an
  absent fact read beside a broad domain looked like a silent no; a closed
  list of the Act's own areas, a listed use that decides, and a level on
  the area alone that says so and asks for review keep the answer as
  certain as its facts. Cost if wrong: a schema list, table rows and
  sentences in tere4ai2, reversed there with the demo sessions recorded
  again; no kept data depends on them, since B74 has not run.
  verify: completed in B185 task 9.
  Completed 2026-11-26 (B185 task 9), as built in tasks 1 to 9; where this
  paragraph and the text above differ, this paragraph describes the code.
  The rulings named are those of the plan (P1 to P33) and of its execution
  (R0 to R7), in sdd/2026-11-26-B185-domain-and-certainty/ in the private
  research repository; the cases (C1 to C23) are the table of area cases
  of the same plan, built as tests/unit/area_cases.py.
  The values and the refusal (rulings P1, P2, P3, P30). The schema's
  domain carries the enum, x-annex-iii-area-values, x-refusal and
  x-removed-values; ANNEX_III_RULES holds one domain value per point and
  ANNEX_III_POINT_OF_DOMAIN the point of each value. removed_facts.py
  builds the one wording of the refusal (domain_refusal, from x-refusal
  and x-removed-values) and holds DOMAIN_NONE_OF_THESE_AREAS. A value of
  another type, a list, a number or a set, is refused with its JSON text
  and never raises. The refused input's answer (rejected_as_unsupported)
  is returned before any lookup by domain, with fria null (P14),
  annex_iii_area_unconfirmed null and area_conflicts empty, and its
  missing facts hold the schema's error line and the refusal after it,
  once. The elicitor drops a proposed none_of_these_areas
  (DOMAIN_DROP_NONE_REASON) and a proposed value outside the list
  (DOMAIN_DROP_OUTSIDE_REASON) as dropped facts before the schema check,
  so one wrong word never fails a whole elicitation, and a dropped
  domain's quote is not reported as ignored.
  The Annex III reading (P4 to P7). read_annex_iii(flags, domain) returns
  one AnnexIIIReading that every reader of Annex III in classify.py reads:
  the confirmed points (a listed use true, as answered or by an
  entailment), the first rule and its trigger fact, and the point the area
  gives (area_point) only when no listed use of any point is true. The
  area-alone exit stands after the Annex III exit and before the
  undetermined exit of an open Article 6(1) route (P5), so an open route
  with an area gives high_risk on the area alone (C9). It writes the rule
  line ANNEX_III_AREA_ALONE_RULE_LINE ("rule high_risk_area_alone: ..."),
  whose grammar differs from the "rule high_risk: domain ... matches" of
  the runs before B185, which scripts/elicitation_error_report.py still
  reads (TRIGGER_DOMAIN_RE beside TRIGGER_AREA_RE, ruling R4), and puts
  ANNEX_III_AREA_ALONE_LINE in legal_status_notes. Case C1 (domain
  education, annex_iii_3a_admission absent, every other fact false) was
  high_risk under point 3, potentially_applicable, confidence 1.0, at
  09472d6; it is now high_risk with annex_iii_category null,
  annex_iii_area_unconfirmed point 3, high_risk_routes empty,
  requires_human_review and 0.5, the area line naming
  annex_iii_3a_admission. annex_iii_area_unconfirmed is null on every
  answer whose level is not high_risk (P6). Beside a proven Article 6(1)
  route the point is carried with ANNEX_III_SCOPE_UNCONFIRMED_LINE and
  the routes hold article_6_1 alone (C10); a Section B product there is
  served as Section B with SECTION_B_ANNEX_III_UNKNOWN_MESSAGE and no
  Chapter III norm (C11). When every listed use of the area is known
  false, ANNEX_III_AREA_RULED_OUT_LINE says so (C2). Point 1 gains the
  area-alone answer (C14, domain biometrics with biometric_identification
  absent, undetermined at 09472d6). A system on both routes cites Article
  6(1) and Article 6(2) (C15). route_of reads routes empty with the area
  set on a high_risk answer as the Annex III route.
  area_conflicts (P26, R0). area_conflicts(flags, domain) gives one entry
  {domain, fact, note} per listed use true after the entailments, in point
  order, while domain is none_of_these_areas, with AREA_CONFLICT_NOTE; it
  marks the answer for review with confidence 0.5 on every exit,
  unacceptable_risk included, the level unchanged. A prohibited answer's
  notes and the applicable requirements' message end with
  PROHIBITION_AREA_CONFLICT_CLAUSE. Case C23 (emotion recognition at work,
  domain none_of_these_areas) has two entries, emotion_recognition (the
  listed use of point 1(c)) and annex_iii_4b_work_relationships, where the
  plan's table first said one; the table was corrected (task 3). Case C20
  shows the entailed listed use: real_time_remote_biometric_public true
  makes biometric_identification true by Article 3(42), and that fact goes
  into area_conflicts although nobody answered it.
  The Article 6(3) candidate (P9, P28, P29, R5). article_6_3_candidate(flags)
  returns true, false or None; _annex_iii_candidacy keeps the profiling
  override and computes the field on the Annex III exit, the area-alone
  exit and the Article 6(1) exit when the reading has a confirmed or an
  area point; elsewhere it is false and no condition fact is named. An
  unknown condition is named with ARTICLE_6_3_UNKNOWN_CONDITION_LINE
  (C19: candidate null, status potentially_applicable), unknown profiling
  with ARTICLE_6_3_UNKNOWN_PROFILING_LINE. A candidate cites Article 6(3),
  its points and Article 6(4) with ARTICLE_6_4_LINE; Article 49(2) is named
  in the line and not cited, being outside the classification's cited set.
  On the Article 6(1) exit a true candidate writes
  ARTICLE_6_3_BOTH_ROUTES_LINE and ARTICLE_6_3_BOTH_ROUTES_NOTE and keeps
  the status the route gives (C16). The candidate is a cause of review
  when it is true and Article 6(1) is not a route, or when it is true,
  Article 6(2) is a route and the Annex I section is B or unknown (R5 as
  corrected): a Section B product with a true listed use would be served
  differently if the derogation held (C21), and a point that rests on the
  area alone never makes the candidate a cause. The two systems of the
  REFSQ 2027 study keep the candidate false, since both profile natural
  persons (tests/unit/test_refsq_systems.py, ruling P20).
  Article 50 (P10, P27). The flags object holds 56 facts: the two of
  Article 50(4), generates_deep_fake (cited
  eu-ai-act:article-50:paragraph-4) and generates_public_interest_text
  (cited eu-ai-act:article-50:paragraph-4:subparagraph-2), stand after
  generates_synthetic_content, each description quoting its sentence and
  its exceptions whole, and Article 3(60) for the deep fake; no entailment
  reads or writes them. An absent trigger fact is now named on the
  limited_risk exit and the two undetermined exits too, besides the exits
  that named it before; not on a refused input, the unacceptable_risk exit
  or a Section B product Article 2(2) limits. ARTICLE_50_TRIGGERED_NOTE
  says "a fact that is true", names the paragraphs or subparagraphs in
  transparency_duties (task 9), says that the two facts of 50(4) are false
  where its exceptions apply and that for a deep fake in an evidently
  artistic, creative, satirical, fictional or analogous work the duty
  stays and only its manner changes; paragraph 5 stays outside the rules.
  Prompt v9 reads the 54 facts of its day from tests/unit/flags_of_record.py
  (FLAGS_OF_V9, ARTICLE_50_RULES_OF_V9).
  The causes of review (P11, P12, P32, P33, R6, R7). review_causes.py
  decides the causes from the answer's own fields, in the order
  REVIEW_CAUSES gives: article_5_unknown, fact_conflict, area_conflict,
  area_alone, article_6_3_candidate, article_6_1_open,
  listed_use_unknown. The classifier writes one status line per cause
  that holds (review_status_line), on every exit marked for review except
  the undetermined exits, whose "rule undetermined:" line gives the reason
  (P32). Across the table of cases and the generated inputs of the task
  reviews, the status is requires_human_review exactly when the causes are
  not empty or the level is undetermined. The Article 27(1) block names the
  causes the classification holds, never a wider set (R6): on an area-alone
  answer it answers unknown with FRIA_AREA_ALONE_REASON first (C1),
  beside a proven Article 6(1) route with FRIA_AREA_BESIDE_ARTICLE_6_1_REASON
  unless the point is 2 (C10, C13), then FRIA_OTHER_CAUSES_TEMPLATE or
  FRIA_UNSETTLED_TEMPLATE with the other reasons; on limited_risk and
  minimal_risk answers it keeps the reading of B125 (P33). The applicable
  requirements read annex_iii_area_unconfirmed and area_conflicts from the
  classification they are given, so an envelope and its bare answer give
  the same status, note, groups and dates; on a bare answer the two causes
  decided from missing facts are read from its status lines (R7), so more
  bare answers are served as provisional than item (i) names, every cause
  being read alike. PROVISIONAL_NOTE_TEMPLATE names the reasons that hold,
  and no sentence names Unacceptable risk where unacceptable_risk is false
  (C21, C22). A Section B answer on the Article 6(1) route alone whose
  point rests on the area gets SECTION_B_ANNEX_III_UNKNOWN_MESSAGE and
  requires_human_review from the bare answer too (P25), with
  SECTION_B_AREA_UNCONFIRMED_FACT, or SECTION_B_LISTED_USE_UNKNOWN_FACT
  when only the status line names an unknown listed use.
  A defect older than the card, fixed in task 7: with
  real_time_remote_biometric_public absent and Article 5(1)(h) open, the
  fact was named only as a prohibition fact, so the unknown listed use of
  point 1(a) was not given as a cause; it is now named under both tags.
  The prompt and the tool description (P24, P27). elicit_features v10 is
  the default and the prompt of record: the domain bullet offers the eight
  areas with their point numbers, has the model propose an area only from
  the description's own words and never none_of_these_areas, and omits the
  field when the description does not settle it; the flag list holds the 56
  facts in the schema's order; "### Article 50(4)" prints the paragraph,
  its second subparagraph and Article 3(60) with the two facts and their
  answer rules; the worked example leaves out domain. v9 stays the prompt
  of B184's record, pinned by its sha256. The classify_ai_system tool
  description defines annex_iii_area_unconfirmed, names the nine values,
  area_conflicts, the candidate's null and the refused input's null fria.
  Amended 2026-12-01 (B187, DEC-34): elicit_features v11 is the default
  and the prompt of record; v10 stays the prompt of B185's record, pinned
  by its sha256 in tests/unit/test_elicit_prompt_v11.py.
  Amended 2026-12-01 (B191, DEC-35): elicit_features v12 is the default
  and the prompt of record; v11 stays the prompt of B187's record, pinned
  by its sha256 in tests/unit/test_elicit_prompt_v12.py.
  Measured by the reviewers of tasks 2, 4, 5, 6 and 7, on generated inputs
  paired against the commit before each task (the card's execution log in
  the private research repository holds each count): no level changed in
  any run; the statuses that moved went to requires_human_review only (300
  of 12,000 for the area alone in task 2, 38 for R5 in task 6), and task 7
  changed no classification answer.
  The records (P19, P20, P21, R1). The stored inputs converted in tasks 1
  and 9 are listed one by one for the owner, with the classifier's answer
  at 09472d6 and after, in the card's folder in the private research
  repository: the demo sessions' requests, the recording scripts' systems,
  the answer key gold_seed.json, the example request of docs/server, and
  the test inputs; test inputs whose subject is the domain rule keep an
  area value although their description states no listed use (R1), and
  are listed apart. The recording scripts state the two facts of Article
  50(4) false for the four titled demo systems, whose descriptions state
  neither (scripts/record_mcp_demo.py EVERY_FACT,
  scripts/make_compliance.py, scripts/make_prohibition.py), and
  tests/unit/test_stored_domains.py fails on a stored domain outside the
  enum. The benchmark features stay records of the tag (P21).
  The recordings (task 9): the five sessions under demo/mcp_demo/sessions
  were recorded again on build-bab25bf2e5d6+chain-24ea1a5ab6ca, the build
  of the recordings they replace, and the pages of /mcp-demo rebuilt from
  them; the four sessions under tests/fixtures/demo_sessions were recorded
  again from data/graph_dumps. Against the recordings of B184, no session
  changed its level, status, confidence, Annex III point, routes, groups
  served or dates. What changed: the requests (CredScore's domain banking
  to essential_services, SpamGuard's and ShopBot's consumer left out, the
  two facts of Article 50(4) stated false by the four titled systems);
  every answer carries annex_iii_area_unconfirmed null and area_conflicts
  empty; the Article 50 note's words; the abstention session names the two
  new facts as unknown, and its Article 27(1) block and provisional note
  name the cause, an unknown Article 5 fact, where they named Unacceptable
  risk as an example; the first round of the prohibited session names
  real_time_remote_biometric_public as an Annex III fact too (the fix of
  task 7). demo/mcp_demo/projects/credscore/COMPLIANCE.md changed only in
  its two timestamps.
  Not done in this decision, and open: the demo site, the dashboard, its
  examples and tere4ai-web are converted in tasks 10 to 14 and the study's
  cases in task 15; four questions to the owner are open in the card's
  execution log (Q1, the identifiers of the values; Q2, one action that
  answers no to every listed use as a person's own answers, which task 16
  waits for; Q3, no review mark for an unknown candidate; Q4, two facts
  for Article 50(4)), each built as the provisional choice D-G92 states;
  prompt v10 has not been run with a model, a paid run that needs the
  owner's word, and does not say what places a hospital or a bank system
  in Annex III point 5 (Q5); the benchmark features hold facts of earlier
  prompts and are elicited again before B74; the Article 27(1) block
  answers unknown on an area-alone answer even where no listed use of the
  area could bring Article 27(1) in (D-G92 (v), the cost a block that
  abstains where it could have said does_not_apply); on the Article 6(1)
  exit with an area point and a true candidate the both-routes lines are
  used, which say that the level stays high_risk under Article 6(1), true
  there although the second route is only the area's.
  verify (task 9): schema/json_schemas/system_features.schema.json (domain:
  enum, x-annex-iii-area-values, x-refusal, x-removed-values; the two
  facts of Article 50(4)); src/tere4ai/mcp_server/classify.py
  (read_annex_iii, area_conflicts, article_6_3_candidate,
  _annex_iii_candidacy, ARTICLE_50_RULES, route_of);
  src/tere4ai/mcp_server/review_causes.py; src/tere4ai/mcp_server/fria.py;
  src/tere4ai/mcp_server/requirements.py;
  src/tere4ai/mcp_server/removed_facts.py;
  src/tere4ai/elicit_features/elicitor.py; prompts/elicit_features/v10.md;
  tests/unit/test_domain_values.py, test_refsq_systems.py,
  test_area_reading.py, test_area_conflicts.py, test_candidate_field.py,
  test_article_50_facts.py, test_review_causes.py,
  test_requirements_area.py, test_elicit_prompt_v10.py and
  test_stored_domains.py; CHANGELOG.md names the contract change.
  Added 2026-11-27 (B185, the evidence task): the card's evidence run
  (enumeration-b185-summary.json in the card's folder of the private
  research repository, 72,336 generated inputs at ddd2e32) found 3,849
  rows of its invariant K-unnamed, an absent fact whose completion changes
  the answer while the answer names it nowhere; 1,584 of them were four
  facts, left unnamed against the owner's rule on the card ("An absent
  fact is never a silent no") and DEC-18's rule. Three are named now, each
  only where it could change the answer: (1) medical_or_safety_component
  (434 rows), on the limited_risk exit while annex_i_covered_product is
  unknown and the third-party assessment is not known false, where
  answered true it gives undetermined (MEDICAL_OR_SAFETY_UNKNOWN_FACT); (2)
  the other fact of an open Article 5 point (990 rows):
  causes_significant_harm, social_score_detrimental_treatment and
  emotion_recognition_medical_or_safety while the flag of their point ((a)
  and (b), (c), (f)) is unknown, and law_enforcement_purpose and
  rtrb_strictly_necessary_authorised while point (h) is open by an unknown
  fact, each named past the Article 5 rule, never on the unacceptable_risk
  exit, never for the point (d) and (g) exception facts, and never twice
  (_article_5_other_fact_lines); (3) the deployer fact of the Article
  27(1) block (87 rows), in the block's missing facts only, when the other
  deployer fact is known false and only listed uses whose trigger is the
  deployer keep the block unknown, so that answered false it settles the
  block at does_not_apply (fria.py, _deployer_fact_that_settles). The
  fourth, third_party_conformity_assessment_required while
  annex_i_covered_product is unknown (73 rows, on the undetermined
  exits), stays unnamed: ruling R1 above names it only once the product is
  known to be covered by Annex I, and tests/unit/test_classify.py's lift
  case holds that, although answered false it rules the route out (R4);
  whether to name it is put to the owner. The same invariant at ddd2e32
  and after: the three kinds fall from 434, 990 and 87 rows to none, the
  fourth stays at 73, and the other 2,265 rows, which the spec decides, are
  unchanged. Compared with ddd2e32 on the 23 table cases and 7,500
  generated inputs, the envelope and the bare answer through
  get_applicable_requirements: 647 inputs gain missing-fact
  lines (the table cases none), and no level, status, confidence, duty,
  candidate, route, date or requirement served changes.
  tests/unit/test_classify.py's ALL_FLAGS now holds the schema's 56 facts
  (the six exception facts were missing). Tests:
  tests/unit/test_absent_facts_named.py, the invariant over the table cases
  and 1,500 generated inputs with its allow list.
  Added 2026-11-27 (B185, the final fix wave, after the two final reviews of
  tere4ai2 and the review of the three clients, the findings tables in the
  card's folder of the private research repository): what the code now does.
  (1) Ruling R9: the fourth fact of the paragraph above,
  third_party_conformity_assessment_required while annex_i_covered_product
  is unknown, is named, in the form and tag of the Article 6(1) facts and
  once, wherever answering it false changes the answer: on the undetermined
  exits where the answer would then be limited_risk or minimal_risk, and on
  the limited_risk exit where the open route is the only cause of review
  (DEC-18 as amended the same day). The paragraph above says that this fact
  mattered "on the undetermined exits" and stayed unnamed; it is now named,
  and it also changed the status on the limited_risk exit, where answered
  false it settles the answer. The allow entry of R1 left
  test_absent_facts_named.py, and test_classify.py's lift case asserts the
  fact is named. Naming it makes no cause of review hold where none held:
  the Annex I line already gives "an open Article 6(1) route" on those
  answers. (2) Ruling R10, extended by the coordinator the same day to its
  whole case: on the Article 6(1) exit with a point that only rests on the
  area (routes [article_6_1], no listed use true), nothing of Article 6(3)
  or 6(4) is cited or dated and no line about the derogation is written,
  whatever the candidate (not the third subparagraph of Article 6(3) when
  profiling is true beside a true condition, not a point, not Article 6(4);
  no Article 6(4), both-routes or profiling line), on Section A, B or
  unknown; the missing-fact lines that name unknown facts and the
  candidate field stay as computed, and the answer is cited and dated as on
  that route alone (D-G92 (vii) holds over (6) there). The note of every
  Article 6(1) exit that the derogation applies only under Article 6(2)
  stays: it belongs to the route, cites nothing and is dated nowhere. The sentence of the paragraph "Not done in this decision, and
  open" above, that on this exit the both-routes lines are used, is of its
  day. A confirmed listed use beside Article 6(1) keeps them. (3) The
  Article 2(2) answer of get_applicable_requirements names every cause of
  review that holds, from the envelope and from the bare answer, in the
  order of D-G92 (8), through review_causes.py: its message gains
  SECTION_B_REVIEW_SENTENCE, and from the bare answer form, which carries no
  missing facts, a line names the causes no other line names
  (SECTION_B_CAUSES_FACT), in place of the general fallback line; a Section
  B product with an unknown Article 5 fact was explained only by Article
  2(2) before. The clause that reads annex_iii_area_unconfirmed for a
  Section B answer stays: it decides one case, a bare answer built by hand
  with an area and no status line, which a test holds. (4) A classification
  envelope whose missing_facts or source_nodes is not a list of strings, or
  whose confidence is not a number, is refused with words in the form the
  server gives a classification that is not an object (no answer, status
  requires_human_review, confidence 0.0, the reason as the one missing
  fact), by get_applicable_requirements and so by trace_implementation; it
  raised before, or was served with the wrong field echoed. A null field is
  read as absent. (5) A refused domain is never echoed whole: the schema's
  x-refusal-value-limit (80 characters, counted as code points) and
  x-refusal-value-cut ("... ({count} characters left out)") cut the shown
  value, in the refusal and in the schema-validation line for the field; a
  string's control characters are escaped as JSON text escapes them, and a
  value that is not a string is shown as its compact JSON text (removed_facts.py
  domain_value_shown); the demo site follows the same rule. (6) The
  elicitor drops a proposed domain that is not a string, an empty list
  included, as a dropped fact with the reason of a value outside the list,
  and keeps the valid facts of the reply; the empty list was removed as
  unknown before it could be named. (7) One place decides the causes of
  review: the ladder writes no status line and lowers no status for a
  cause; the wrapper sets the status, the confidence and the lines from
  review_causes.py, and a status is settled exactly when no cause holds and
  the level is not undetermined. The for_fria path of review_causes.py,
  which no caller used since ruling R6, is removed, the two Article 6(1)
  fact names are defined once (review_causes.ARTICLE_6_1_FACTS), and the
  constants FACT_CONFLICT_STATUS_LINE, AREA_CONFLICT_STATUS_LINE and
  ARTICLE_50_TRIGGER_FLAGS, which no code read, left classify.py (the last
  is the tests' own now). (8) The schema's descriptions a client shows hold
  no decision id, and the description of domain, like the tool
  description, says when the area gives the level: no listed use of any
  point is true, a listed use of that area is unknown, the Article 6(1)
  route is not proven and no prohibition applies; the tool description and
  the changelog say the candidate is null only while profiling is not true.
  Prompt v10 says that the facts of Article 50(1) and (2) are answered by
  what the system does, whatever exception of the paragraph applies, while
  the two facts of Article 50(4) are answered with their exceptions, and
  its worked example says that the description places the chatbot in none
  of the eight areas' listed uses; v10 has still not been run with a model.
  A cost ruling R7 names, stated here as the first final review asked: a
  bare answer stripped of its rationale carries none of the status lines
  from which an open Article 6(1) route and an unknown listed use are read,
  so get_applicable_requirements serves it as settled where its envelope
  is under review; a client that passes the envelope, or the answer as
  classify_ai_system returned it, is not affected.
  Measured against 0818236 on the 23 table cases, 8,200 generated inputs and
  17 refused domains (8,240 in all, every exit reached), the envelope and the
  bare answer through get_applicable_requirements: no level changed and no status or
  confidence changed; 68 classifications (and their envelopes' requirements)
  gained the line of (1); 96 classifications lost the citations, lines and
  dates of (2) as first ruled; the extension to the whole case changed none
  of these 8,240 answers (none has profiling true beside a true condition
  on that exit), and on 600 inputs built for it, against the code before
  the extension, 279 classifications lost the citation of Article 6(3)
  third subparagraph, its date and the "rule article_6_3_profiling" line,
  with no other field and no requirement served changed; 208 Article 2(2) answers changed their message and note by
  (3), in both forms, and 57 bare ones gained the line of the causes (15 of
  them in place of the fallback line); 9 refused inputs changed their
  refusal by (5); nothing changed by (7). Of 450 malformed envelopes, 162
  raised and 288 were served at 0818236; 400 are now refused with words,
  and the 50 with source_nodes null are served as if it were absent.
  verify (the final fix wave): src/tere4ai/mcp_server/classify.py
  (ARTICLE_6_1_THIRD_PARTY_UNKNOWN_FACT, _annex_iii_candidacy's area_only,
  _schema_error_line, the wrapper's status); review_causes.py;
  requirements.py (SECTION_B_REVIEW_SENTENCE, SECTION_B_CAUSES_FACT,
  _malformed_classification); removed_facts.py (domain_value_shown);
  elicit_features/elicitor.py; schema/json_schemas/system_features.schema.json;
  prompts/elicit_features/v10.md; web/src/app/(demo)/assess/page.tsx and
  schemaFacts.ts; tests/unit/test_absent_facts_named.py, test_classify.py,
  test_candidate_field.py, test_requirements_area.py, test_review_causes.py,
  test_domain_values.py, test_elicit_prompt_v10.py and
  test_web_copy_honesty.py.

- DEC-34: the elicitation prompt reads the two facts of Article 50(1) and
  (2), interacts_with_natural_persons and generates_synthetic_content, as
  the Commission's guidelines on Article 50 read them, and elicit_features
  v11, which states that reading, is the default and the prompt of record
  (added 2026-12-01; thesis task B187, the plan
  sdd/2026-12-01-B187-article-50-reading/plan.md and its rulings R1 to R4
  in the private research repository; the owner's words, 2026-11-30: "just
  to be clear i agree with this commissions guidelines about article 50").
  grounded_by ADD-171 (OFF): Guidelines on the implementation of the
  transparency obligations for certain AI systems under Article 50 of
  Regulation (EU) 2024/1689, Communication from the Commission, C(2026)
  7702 final, non-binding by their own point 5.
  What v11 adds. v11 is v10 changed in two places: one passage in the
  section "### Article 50 transparency facts", after the paragraph that
  ends "each is answered with the exceptions its subparagraph states." and
  before the facts of Article 50(1), and the closing example, whose reply
  also answers generates_synthetic_content true for the bank chatbot, with
  a quote from the example's own description. The passage opens by saying
  that the cases the guidelines place outside a paragraph's scope, listed
  under False, are not the paragraph's exceptions and are answered false.
  For interacts_with_natural_persons
  it quotes the guidelines' definition of interaction, "a bidirectional
  exchange of information or actions between natural persons and the AI
  system with a genuine conversational or responsive character", says
  that the interaction does not have to be started by the person, that
  one exchange is enough and that the interaction is direct (a person
  who receives the output only through another person does not interact
  with the system), and gives the guidelines' examples on each side: true
  for voice assistants, chatbots and conversational agents, AI agents
  capable of directly interacting with natural persons and the others they
  list; false for recommender systems, spam filters, search and retrieval
  of information without generating or modifying content, single-turn
  route-planning tools and the others they list. It then gives the
  guidelines' own test: where the description shows a user who only sees
  the system's output, without the possibility of direct interaction with
  the system, the fact is false, and where the description does not say
  how a person uses the system, or does not show whether the person
  exchanges with it or only receives its output, the fact is omitted. For
  generates_synthetic_content it quotes the guidelines' sentence on
  content generation and says that the fact is true for a system that
  itself generates or manipulates audio, image, video or text content, and
  false for output that only reproduces, selects, ranks or arranges
  existing content (a playlist, a list of recommendations), for a system
  used in internal analytical processes that extracts and structures data
  without summarising it, for a short sequence of numbers, symbols or
  letters (a single word, an image caption, a data label), for
  source code and for output sent only from machine to machine; where the
  description does not say what the output is, the fact is omitted. The
  passage cites the document by the number its first page prints and no
  date (ruling R2). The schema
  descriptions of the two facts gain one sentence each, after the Act's
  words, naming the reading.
  What does not change. The guidelines are non-binding; they decide no
  rule of the classifier. The classifier's rules, the names and the number
  of the facts, and the rule of v10 that the facts of Article 50(1) and
  (2) are answered by what the system does, whatever exception of the
  paragraph applies, are unchanged. v10 stays byte for byte as the prompt
  of B185's record, its sha256 held by a test. The stored facts elicited
  with v10 (eval/gold/benchmark_features_full_v10.json,
  eval/gold/development_features.json) are kept, and scripts/run_ablations.py
  refuses them in a run that names them, as it refuses facts of any prompt
  other than the prompt of record (ruling R4), until a new elicitation with
  v11 is run, a paid run that is not part of this decision and needs the
  owner's word. Prompt v11 has not been run with a model.
  Defense: Article 3 of the Act defines neither interaction nor synthetic
  content (checked against the definitions of layer1.json), and the
  Commission's guidelines on Article 50, which Article 96(1)(d) of the
  Act requires of the Commission, give the reading the owner agrees with;
  stating it in the prompt makes the model answer the two facts by that
  reading, with its examples, where it was left to the model's own reading
  of the Act's words. Cost if wrong: one passage, two schema sentences and
  a prompt version; the classifier and the stored data are untouched.
  verify: prompts/elicit_features/v11.md;
  src/tere4ai/elicit_features/elicitor.py (DEFAULT_PROMPT_VERSION);
  schema/json_schemas/system_features.schema.json (the descriptions of
  interacts_with_natural_persons and generates_synthetic_content);
  tests/unit/test_elicit_prompt_v11.py (v11 is v10 with the passage word
  for word and the example's added flag, v10's sha256, the three kinds
  named under false, a recommender,
  a search tool and a single-turn route planner elicited with neither fact
  true and a chatbot with interaction true, on mock model answers),
  test_elicit_prompt_v10.py and test_run_ablations_stored_facts.py;
  CHANGELOG.md names the change.
  Added 2026-12-01 (B187, after the final review): ruling R1, by which the
  first version of the passage said, as this project's own reading where
  the guidelines leave the line open, that a person entering data and
  receiving a result is not by itself an interaction, was replaced the same
  day on the owner's word ("You decide") by the guidelines' own test, the
  user who only sees the output without the possibility of direct
  interaction, which the passage now gives; the dropped sentence is not in
  the prompt. On the same word the passage gained the sentence on the cases
  outside a paragraph's scope, the closing example now answers
  generates_synthetic_content true for the chatbot, and the schema sentence
  of interacts_with_natural_persons keeps "the capability of" and
  "genuine". Ruling R2 (the document cited by the number and date its
  first page prints) stands on the owner's "ok" of the same day.
  Amended 2026-12-01 (B191, DEC-35): the words above that make v11 the
  default and the prompt of record are of their day; elicit_features v12
  is the default and the prompt of record since DEC-35, and v11 stays the
  prompt of B187's record, pinned by its sha256. The reading of the two
  facts stated here stands in v12; v12 replaces the sentence "A person
  gives the system input (text, voice, an action) and the system responds
  to that person with output that fits the input" with the reading of
  "a genuine conversational or responsive character" that DEC-35 states.

- DEC-35: the elicitation prompt is checked fact by fact and then frozen:
  elicit_features v12, the default and the prompt of record, states for
  every flag of the schema when it is true, when it is false and when it
  is left out, with three readings the owner settled, and after v12 the
  prompt changes only for a defect against the table of facts (added
  2026-12-01; thesis task B191, the plan
  sdd/2026-12-01-B191-prompt-v12-fact-by-fact/plan.md, its two reader files
  and its rulings R1 to R6 in the private research repository; the owner's
  words, 2026-12-01, to the three questions of card B190: "1. a", "2. a",
  "3. yes", and to this card's proposal, the fact-by-fact check, the
  freeze rule and the guidelines' own examples as tests: "i agree with
  your reasoning, it makes sense, and lets do as you wish"). grounded_by
  ADD-148 (OFF): Commission Guidelines on prohibited artificial
  intelligence practices established by Regulation (EU) 2024/1689,
  C(2025) 5052 final, 29 July 2025, non-binding by their own paragraph 5;
  ADD-171 (OFF): the Commission's guidelines on Article 50, C(2026) 7702
  final, non-binding by their own point 5 (DEC-34).
  The table of facts. Two readers went through v11 fact by fact, one for
  the general rules and Article 5 (22 flags and the domain), one for
  Annex III, Article 6 and Article 50 (40 flags), together the schema's 56
  flags; for each fact they recorded its provision, the lines that make it
  true, false or left out, the gap and the source for the missing part,
  and wrote the edits v12 applies (reader 1 edits A to Q, reader 2 edits A
  to L). Where an edit of one reader named the other's lines, the text was
  made consistent in one sentence: the false case of
  profiling_of_natural_persons under Article 5(1)(d) holds where the
  Article 6 facts say the fact matters, and annex_i_covered_product is
  left out for an unnamed product unless rule 2 answers it false from the
  stated scope.
  The three readings. (1) "1. a": rule 2 answers false, quoting the words
  that state the scope, each Article 5 practice other than points (a) and
  (b) and each Annex III listed use when the practice or use needs
  persons, data or a decision that the description's account of what the
  system does leaves no room for, but not the listed uses of an Annex III
  area the description places the system in, which follow their point
  (ruling R9); annex_i_covered_product and medical_or_safety_component are
  false for a service that is no product of the kinds Annex I lists and no
  part of one, software offered as a service being no such product unless
  the description says it is a medical device or a component of a listed
  product (R12, R13); points (a) and (b) are false from the scope where
  the output is a forecast, a measurement, a calculation, a
  classification, a lookup or the like with no purpose of influencing what
  persons decide or do, and left out, whatever the output, where the
  system converses with persons, generates content for them or is meant to
  influence their choices, unless the text settles them, a figure, target
  or schedule computed from what the person entered being a calculation
  and not recommending (R10, provisional and put to the owner; ADD-148, p.
  12, paragraph 40, and p. 43, paragraph 133; ruling R1 for the closing
  example); a fact is left out where the description has no passage of at
  least three words to quote; the seven exculpating or qualifying facts of
  Article 5, named in rule 2, are never answered false only because the
  stated scope excludes their practice (left out when the practice is
  answered false from the scope, unless the text states them) and are
  answered true or false from what the text states, as each one's line
  says; a sentence that answers a fact true or false holds over a sentence
  that leaves it out because something else is not stated (rule 7, R7),
  the sentence on systems that converse holding over rule 7; and the
  passages that taught the model to leave every fact out are rewritten.
  (2) "2. a": a tool that takes values a person selects, fills in or
  uploads (a form) and returns one result does not interact in the sense
  of Article 50(1) unless the description shows a conversational exchange,
  while a system the description shows conversing with the person, a
  chatbot, a voice assistant or an agent replying to a question or request
  made in the person's own words, typed or spoken, interacts whatever the
  source of its reply, stored answers included, even once; the guidelines'
  case of search and retrieval without generating or modifying content is
  a tool that returns a list of documents, links or records for a query
  (R8); where a description fits a True case and a False case, the kind of
  tool the guidelines name as outside holds whatever the channel (a route
  planner a driver speaks to is false), and where the guidelines name
  neither side and the description does not say the system converses, the
  fact is left out (R18); this is the reading of "a genuine conversational
  or responsive character" used here (ADD-171, point (30)(ii)), with
  ADD-171's answer for recommender systems and single-turn route-planning
  tools (the list after point (31)). (3) "3. yes": the Article 5 facts
  follow ADD-148's reading of their scope: access control is not remote
  identification; retrospective use, online spaces and places open only to
  certain persons are not real-time use in a publicly accessible space;
  law_enforcement_purpose needs a purpose the definition names, for an
  authority too (ADD-148, paragraph 336: a search for a missing person
  that is no criminal matter), and a private party acting for its own ends
  does not act for law enforcement; the objectives of point (h); clothes,
  accessories, social media activity and preview filters are not biometric
  categorisation; the purposes of point (g), false only where neither of
  its exceptions is stated and never for the labelling or filtering of a
  dataset, which is left out where the text does not say the dataset was
  lawfully acquired (R19); the areas of point (f), use on employees at
  their workplace or on students by their institution being the area
  (R14), and its safety exception; the technique, the harm and the
  vulnerabilities of points (a) and (b); the score and the treatment of
  point (c); point (d) by place, for companies, for administrative
  offences, and, by ruling R2, for a private party assessing persons for
  its own business (a reading the owner is asked to confirm before the
  paid run); the definition of profiling as the guidelines quote it; and
  the sources and purpose of point (e). ADD-148 predates points (ba) and
  (bb), which rest on the Act's words and rule 2.
  The other facts. The Annex III listed uses are false where the
  description plainly states that a condition of the provision is not met;
  critical_infrastructure_safety and medical_or_safety_component are false
  for a system Article 6(1a) describes unless Article 6(1b) holds; the
  Article 6(3) facts matter only for a system with an Annex III listed use
  or area; annex_i_covered_product is false for legislation Annex I does
  not list; third_party_conformity_assessment_required,
  generates_synthetic_content (summaries, transcriptions and translations
  true (R20), template filling and selection from a stored set false,
  short lines left out), generates_deep_fake (text only and unrealistic
  subjects false) and generates_public_interest_text (text shown only to
  the person who asked or kept inside an organisation false) gain their
  false and left-out cases from the Act's words and ADD-171. The closing
  example's bank chatbot answers every practice but points (a) and (b),
  every listed use, annex_i_covered_product and
  medical_or_safety_component false from its scope, and its lead text
  names what the reply answers and leaves out.
  The freeze (ruling R5). After v12 the elicitation prompt changes only
  for a defect against the table of facts: a fact with no statement of
  when it is false or left out, a quote that is not in its source, or two
  lines that say different things; never because a benchmark scenario
  comes out differently. The benchmark is elicited once with the frozen
  prompt, and what still differs from the benchmark's labels is reported,
  not tuned away.
  The examples (ruling R4). eval/gold/guideline_examples.json holds the
  examples ADD-148 and ADD-171 give with their outcome, one record per
  system and fact (307 records: 181 of ADD-148, 126 of ADD-171), each with
  the printed page, the paragraph or point, the example's words, the fact,
  the expected answer, and a condition where the outcome depends on a
  qualifier (35 records, kept and not part of an unconditional check) or a
  note where the qualifier only explains. Each unconditional record was
  read against the held text (rulings R16 and R21): where the outcome
  rests on words the reader's quote left out, the words are quoted too. No
  script that calls a model reads the file in this decision.
  What does not change. The schema, its facts and their descriptions, and
  the classifier's rules are unchanged (ruling R3). v11 stays byte for
  byte as the prompt of B187's record, its sha256 held by a test. Stored
  facts elicited with v11 or earlier are refused by scripts/run_ablations.py
  in a run that names them, until a new elicitation with v12, a paid run
  that needs the owner's word. Prompt v12 has not been run with a model.
  The template is 50,857 characters (v11: 28,593).
  Defense: a fact whose prompt line says when it is true but not when it
  is false or left out is answered by the model's own reading, and three
  passages of v11 told the model to leave out facts rule 2 allowed it to
  answer from the scope; stating each case once, from the Act's text,
  ADD-148 and ADD-171, makes the instrument the same for every
  description, and freezing it keeps the benchmark a measurement rather
  than a target.
  Cost if wrong: a prompt version, a file of examples and one sentence on
  point (d) to remove before the paid run; the schema, the classifier and
  the stored data are untouched.
  verify: prompts/elicit_features/v12.md;
  src/tere4ai/elicit_features/elicitor.py (DEFAULT_PROMPT_VERSION);
  eval/gold/guideline_examples.json; tests/unit/test_elicit_prompt_v12.py
  (v11's sha256, the provision table unchanged, every schema flag named,
  the sentences of the three readings and of each Article 5 edit, the
  closing example kept whole by elicit, valid against the schema and
  limited_risk, the weather service answered as rule 2 directs kept whole
  and minimal_risk, the examples file's form, on mock model answers),
  test_elicit_prompt_v11.py and test_run_ablations_stored_facts.py;
  CHANGELOG.md names the change.

## 17. Implementation-traceability convention

- Every requirement or decision carries grounded_by (REF ids in references.md)
  and verify_in_code (a path plus a test).
- Every module or function that implements a decision carries in its header:
  `@implements: <decision-id>` and `@grounded_by: REF-xx, REF-yy`.
- `docs/traceability.md` is generated in CI from those tags, never hand-written,
  with columns decision_id, grounded_by, code_paths, test_ids, status
  (implemented, partial, not_started).
- CI fails the build if a Section 16 decision has no `@implements` anywhere, or
  if a `@grounded_by` cites a REF id not in references.md.
- No REF may be cited unless it exists in references.md with a source-type tag.
  Grounding bar (single definition, shared with @AGENTS.md and references.md): a
  MUST that makes a research or empirical claim needs at least one PEER, STD, or
  OFF grounding; PRE, PROJ, and PRAC may support but never be sole grounding. An
  engineering or non-functional MUST stands on engineering merit and needs no
  literature grounding. The CI tag-checker enforces this bar.
- To answer "is decision X built": grep `@implements`, open the cited test, run
  it, report code paths plus test result plus grounding. Report status honestly
  as implemented, partial, or not_started. Never report done on the basis of the
  spec alone.

## 18. Repository layout (target)

```
tere4ai2/
  AGENTS.md  USER.md
  docs/            architecture.md  references.md  DESIGN.md  traceability.md (generated)
  src/tere4ai/     ingest/ parse_legal_structure/ resolve_crossrefs/
                   extract_norms/ canonicalize/ align_hleg/ judge/
                   validate_graph/ graph_store/ mcp_server/ http_facade/ eval/
  web/             Next.js demo UI (thin, read-only; per docs/DESIGN.md)
  schema/          json_schemas/ cypher_constraints/ rdf_export/
  prompts/         extract_norms/ judge_norms/ align_hleg/ judge_alignment/ runtime_grounding/
  data/            sources/ snapshots/ graph_dumps/ review_queue/
  tests/           unit/ integration/ fixtures/ gold/ meta/
  docker-compose.yml  pyproject.toml
```
