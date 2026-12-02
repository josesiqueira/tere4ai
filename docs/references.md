# References

> The authoritative reference register for TERE4AI v2. Every design decision in
> @docs/architecture.md that rests on evidence cites entries here by ID. Code
> that implements a decision carries `@grounded_by: <ID>` tags that resolve
> against this file (see the traceability convention in @docs/architecture.md).
> Which of these we hold as local full text is tracked separately in
> ../thesis/refs/MANIFEST.md, not here.
>
> Formatting rule: never use em dashes, and never use en dashes as a sentence
> break. Use commas, colons, parentheses, or separate sentences.

## ID namespaces

- SELF-nn: the author's own prior work.
- REF-nn: sources carried from the original register (REF-14 splits into
  REF-14a, REF-14b, REF-14c).
- ADD-nn: literature added in the 2026-07 register consolidation.

## Source-type tags (read before citing)

- PEER: peer-reviewed. Safe to cite as evidence.
- PRE: preprint (arXiv). Cite as a preprint and check for a published version.
- STD: formal standard.
- OFF: official or government source.
- PROJ: project or tool.
- PRAC: practitioner, non-reviewed. Do NOT cite as evidence in the thesis; use
  only for intuition, and back any MUST-level claim with a PEER, PRE, STD, or
  OFF source.
- Status: VERIFIED (metadata confirmed) or NEEDS-CHECK (confirm before the
  thesis). Judgment: CORE, SUPPORTING, or DROP.
- [VERIFY]: confirm exact metrics, URLs, authors, venue, or identifiers against
  the primary before this enters the thesis.

Grounding bar (single definition, shared with @AGENTS.md and
@docs/architecture.md Section 17): a MUST that makes a research or empirical
claim needs at least one PEER, STD, or OFF grounding; PRE, PROJ, and PRAC may
support but never be sole grounding. A MUST that is an engineering or
non-functional decision (determinism, reproducibility, security, performance)
stands on engineering merit and needs no literature grounding.

## Author's own work

**[SELF-01]** PEER. "Trustworthy Requirements Generation for EU AI Act
Compliance: A Knowledge Graph Approach", Siqueira de Cerqueira et al., REFSQ 2026
Doctoral Symposium, CEUR-WS Vol. 4208 (doc-sym-short4). CORE.

**[SELF-02]** PEER. "Trustworthy LLMs for Ethically Aligned AI-based Systems: A
PhD Research Plan", Siqueira de Cerqueira et al., ICSOB 2024 Companion, CEUR-WS
Vol. 3921 (phd-paper1). CORE.

**[SELF-03]** PRE. "Mapping Trustworthiness in Large Language Models: A
Bibliometric Analysis Bridging Theory to Practice", Siqueira de Cerqueira et
al., arXiv:2503.04785 (2025), DOI 10.48550/arXiv.2503.04785. CORE. No published
venue found; treat as preprint.

**[SELF-04]** PEER. "TERE4AI: A Knowledge Graph-Based Tool for Generating EU AI
Act Compliant Requirements", Siqueira de Cerqueira et al., REFSQ 2026 Posters
and Tools, CEUR-WS Vol. 4208 (pt-short4). CORE.

Identifier added 2026-11-08 for the paper references check: URL
https://ceur-ws.org/Vol-4208/pt-short4.pdf, the paper's file as linked from
the table of contents of CEUR-WS Vol-4208 (entry pt-short4), looked up on
2026-11-08; the held text prints no DOI.

**[SELF-05]** PEER. "Can We Trust AI Agents? A Case Study of an LLM-Based
Multi-Agent System for Ethical AI", Siqueira de Cerqueira, Agbese, Rousi, Xi,
Hamari, Abrahamsson, 8th Conference on Technology Ethics (TETHICS 2025),
Vaasa, Finland, 11 to 12 November 2025, CEUR Workshop Proceedings Vol. 4237,
pp. 68 to 82, https://ceur-ws.org/Vol-4237/paper6.pdf (CC BY 4.0; volume,
pages and file read on the volume page 2026-11-18). SUPPORTING.
The author's first PhD paper: identifies four trustworthiness-enhancing
techniques for LLM-based systems from the literature (multi-agent
collaboration, specialised roles, structured communication, multiple rounds
of debate) and prototypes an LLM multi-agent system for ethical AI. Held as
../thesis/refs/SELF-05_CanWeTrustAIAgents.pdf. Lineage note: those four
techniques are the historical predecessors of this project's judge-gated,
mechanically-checked pipeline; the surviving idea (adversarial review of
generated claims) is realised here as the independent judge family (DEC-07).

**[SELF-06]** PEER. "The EU AI Act is a Good Start But Falls Short",
Veesommai Sillberg, Siqueira De Cerqueira, Sillberg, Kemell, Abrahamsson,
in E. Papatheocharous et al. (Eds.), Software Business (ICSOB 2024), LNBIP
539, Springer, 2025, pp. 114 to 130, DOI 10.1007/978-3-031-85849-9_10.
SUPPORTING. The author is second author. A multivocal literature review (56
of 130 sources) that names liability, discrimination and tool adequacy as
major obstacles for enterprises complying with the Act. Held as the
Springer version of record, ../thesis/refs/SELF-06_ICSOB-EUAIActGoodStart.pdf.
Registered 2026-10-13 on Jose's approval ("ok you can take that icosb paper
and do staging and approval i approved it lets go") for the motivation of
the SEIS 2027 paper; note ../thesis/refs/notes/SELF-06.md (two quotes,
ANCHOR_EXACT, printed pages).

## Legal source and structure

**[REF-01]** OFF. Regulation (EU) 2024/1689 of the European Parliament and of
the Council of 13 June 2024 laying down harmonised rules on artificial
intelligence (Artificial Intelligence Act), Official Journal of the EU, 2024.
CELEX 32024R1689, ELI http://data.europa.eu/eli/reg/2024/1689/oj. VERIFIED. CORE.
Grounds: authoritative legal source; Layer 0/1 primary input.

Title added 2026-11-08 for the paper references check, as printed in the
Official Journal header of the held text (../thesis/refs/REF-01_AIAct.txt,
made from the EUR-Lex snapshot of 2026-07-08; OJ L series, 2024/1689,
12.7.2024); the title above leaves out the list of amended acts: Regulation
(EU) 2024/1689 of the European Parliament and of the Council of 13 June 2024
laying down harmonised rules on artificial intelligence and amending
Regulations (EC) No 300/2008, (EU) No 167/2013, (EU) No 168/2013, (EU)
2018/858, (EU) 2018/1139 and (EU) 2019/2144 and Directives 2014/90/EU, (EU)
2016/797 and (EU) 2020/1828 (Artificial Intelligence Act).

**[REF-02]** OFF. Digital Omnibus on AI, Regulation (EU) 2026/1744 of the
European Parliament and of the Council of 8 July 2026, amending Regulations
(EU) 2024/1689, (EU) 2018/1139 and (EU) 2023/1230, OJ L, 2026/1744, 24.7.2026,
CELEX 32026R1744 (adopted from proposal COM(2025) 836 final, procedure
2025/0359(COD)). VERIFIED on EUR-Lex 2026-09-02. SUPPORTING. Grounds:
versioning and amending instrument (OVR-3). Note: it amends Regulation (EU)
2024/1689 (definitions, prohibitions, delayed high-risk application dates), so
any Act corpus extracted before 24.7.2026 predates these amendments.

Title added 2026-11-08 for the paper references check, as printed in the
Official Journal header of the held text
(../thesis/refs/REF-02_DigitalOmnibusAI.txt, made from the EUR-Lex snapshot
of 2026-09-02): Regulation (EU) 2026/1744 of the European Parliament and of
the Council of 8 July 2026 amending Regulations (EU) 2024/1689, (EU)
2018/1139 and (EU) 2023/1230 as regards the simplification of the
implementation of harmonised rules on artificial intelligence (Digital
Omnibus on AI).

**[REF-03]** STD. Akoma Ntoso Version 1.0 (LegalDocML), OASIS Standard, 2018.
VERIFIED. CORE. Grounds: legal document hierarchy; Layer 1 structure model.

**[REF-04]** OFF. European Legislation Identifier (ELI), Council Conclusions
2012/C 325/02, Council of the EU, 2012. VERIFIED. CORE. Grounds: stable
identifiers and versioning; KG node IDs (OVR-2).

**[REF-05]** OFF. AKN4EU and Formex (Formex Version 4), Publications Office of
the EU technical documentation, 2025. NEEDS-CHECK (Formex detail still
incomplete). SUPPORTING. Grounds: ingestion route; confirms Formex-native
(OVR-2).

## Legislative and legal knowledge graphs

**[REF-07]** STD. LegalRuleML Core Specification Version 1.0, OASIS Standard,
2021. VERIFIED. SUPPORTING. Grounds: norm and deontic conceptual model (Layer 2).

**[REF-08]** PRE. "Modelling Legislative Systems into Property Graphs to Enable
Advanced Pattern Detection", Colombo et al., arXiv:2406.14935 (2024), DOI
10.48550/arXiv.2406.14935. VERIFIED. CORE. Grounds: Neo4j property graph of
legislation; store choice (OVR-8) and Layer 1.

**[REF-09]** PEER. "Leveraging Knowledge Graphs and LLMs to Support and Monitor
Legislative Systems", Colombo et al., CIKM 2024, DOI 10.1145/3627673.3680268.
VERIFIED. CORE. Grounds: KG plus LLM over legislation.

## AI Act specific KG and requirements work

**[REF-10]** PEER. "An Open Knowledge Graph-Based Approach for Mapping Concepts
and Requirements between the EU AI Act and International Standards" (TAIR),
Hernandez et al., AI and Ethics (Springer), 2025, DOI
10.1007/s43681-025-00708-6 (preprint arXiv:2408.11925). VERIFIED. CORE. Grounds:
AI Act to standards mapping; Layer 3; standards mapping deferred (OPEN-6).

**[REF-11]** PEER. "Approaching the AI Act... with AI: LLMs and knowledge graphs to
extract and analyse obligations", Galli et al., Computer Law and Security Review,
2026, DOI 10.1016/j.clsr.2025.106230. VERIFIED. CORE. Grounds: 4-stage deontic
obligation-extraction pipeline; NormativeStatement as first-class; extraction
judge.

Corrected 2026-11-08 for the paper references check: the title above read
"Approaching the AI Act with AI"; the first page of the held text
(../thesis/refs/REF-11_ApproachingAIAct.txt) and the Crossref record of the DOI
(looked up 2026-11-08) print "Approaching the AI Act... with AI".

**[REF-12]** PEER. "Lost in EU Regulation? Don't Worry, AI Found the Obligation: Extracting and Representing Legal Obligations in the GDPR the DSA and the AI Act",
Raulino Dal Pont et al., ICAIL 2025 (ACM), DOI 10.1145/3769126.3769260.
VERIFIED. CORE. Grounds: deontic obligation KG; actor clustering; cross-reference
and conflict detection; Layer 2 and canonicalisation.

Corrected 2026-11-08 for the paper references check: the title above gave
the main title only (as the Crossref record of the DOI does, looked up
2026-11-08); the subtitle is added as the held text prints it in its ACM
Reference Format line (../thesis/refs/REF-12_LostInEURegulation.txt, page
129): "Lost in EU Regulation? Don't Worry, AI Found the Obligation":
Extracting and Representing Legal Obligations in the GDPR the DSA and the AI
Act. The first author is printed as Thiago Dal Pont.

**[REF-13]** PRE. "EURO-5K: When Does Domain Pretraining Matter? Benchmarking
Transformers for EU Reporting Obligation Extraction", Koniaris et al.,
arXiv:2606.02971 (2026), DOI 10.48550/arXiv.2606.02971. VERIFIED. SUPPORTING.
Grounds: Institutional Grammar (Attribute, Deontic, Aim) and deontic
classification; norm-schema grounding (OVR-9).

**[REF-14c]** PEER. "Deontic Sentence Classification", Liga and Palmirani,
IntelliSys 2022 (Springer), DOI 10.1007/978-3-031-16072-1_4. VERIFIED.
SUPPORTING. Grounds: machine classification of deontic sentences (obligation,
prohibition, permission); the deontic strand of the norm schema. Confirm the
exact printed title against the DOI landing page.
NOT PURSUED 2026-10-08 (Jose): no full text is available through TUNI (Andor); the chapter has 3 citations and passes the bar by peer review (Springer IntelliSys 2022, title as the landing page prints it: "Deontic Sentence Classification Using Tree Kernel Classifiers"); it is cited in no thesis record and stays NOT HELD. If a later chapter wants a deontic classification source, it is cited only after the PDF is obtained.

**[REF-15]** PRE. "AI Act Evaluation Benchmark: An Open, Transparent, and
Reproducible Evaluation Dataset for NLP and RAG Systems", Davvetas et al.,
arXiv:2603.09435 (2026), DOI 10.48550/arXiv.2603.09435. VERIFIED. CORE. Grounds:
risk-level classification, article retrieval, obligation generation, and QA
tasks. Primary reusable evaluation set (OVR-10, MILESTONE4).

**[REF-16]** PEER. "LLM-assisted Extraction of Regulatory Requirements: A Case
Study on the GDPR" (XTRAREG), Abualhaija et al., IEEE RE 2025, DOI
10.1109/RE63999.2025.00023. VERIFIED. CORE. Grounds: requirement generation
81.8% ACC and 85.7% PRT, legal-reference grounding 68.2% ACC and 50% PRT
(verbatim confirmed). The number the runtime judge must beat; closest sibling
(GDPR).

**[REF-17]** PRE. "Assessing High-Risk AI Systems under the EU AI Act: From
Legal Requirements to Technical Verification", Buscemi et al.,
arXiv:2512.13907 (2025), DOI 10.48550/arXiv.2512.13907. VERIFIED. CORE. Grounds:
maps Article 6 and Annex III obligations to verification activities; closest
requirement-to-evidence sibling.

**[REF-18]** PRE. "Bench-2-CoP: Can We Trust Benchmarking for EU AI Compliance?",
Prandi et al., arXiv:2508.05464 (2025), DOI 10.48550/arXiv.2508.05464. VERIFIED.
SUPPORTING. Grounds: existing compliance benchmarks are thin for systemic-risk
capabilities; caution for OVR-10.

## Extraction feasibility and failure modes

**[REF-26]** PEER. "Legal Requirements Translation from Law", Singhal and Breaux,
IEEE RE 2025, DOI 10.1109/RE63999.2025.00028 (confirmed via DBLP; preprint
arXiv:2507.02846). VERIFIED. CORE. Grounds: references and conditional clauses
show the highest error rates in legal extraction; supports deterministic
cross-reference resolution (OVR-2).

**[REF-27]** PRE. "RegReAct: Self-Correcting Multi-Agent Pipelines for
Structured Regulatory Information Extraction", Ali et al., arXiv:2604.12054
(2026), DOI 10.48550/arXiv.2604.12054. VERIFIED. SUPPORTING. Grounds: structural
hallucination (a single LLM call cannot maintain hierarchy); supports
deterministic Layer 1 and self-correction as the judge.

**[REF-29]** PRE. "Poly-Vector Retrieval: Reference and Content Embeddings for
Legal Documents", de Oliveira Lima, arXiv:2504.10508 (2025), DOI
10.48550/arXiv.2504.10508. VERIFIED. SUPPORTING. Grounds: legal texts referenced
by label or nickname; references as first-class edges and an optional hybrid
retrieval path.

## Evaluation assets and baselines

**[REF-24]** PRE. "Knowledge Graph Representations for LLM-Based Policy
Compliance Reasoning", Baldwin and Ghanavati, arXiv:2604.27713 (2026), DOI
10.48550/arXiv.2604.27713. VERIFIED. CORE. Grounds: LLM-as-judge in evaluation;
an open LLM-discovered ontology can match a formal schema; grounds the judges and
the independent-judge stance.

**[REF-25]** PEER. "AIRO: An Ontology for Representing AI Risk based on the
Proposed EU AI Act and ISO Risk Management Standards", Golpayegani et al.,
Studies on the Semantic Web (IOS Press), 2022, DOI 10.3233/SSW220008. VERIFIED.
CORE. Grounds: high-risk classification and AI-risk representation (OWL); RDF
export alignment target (OVR-8).

## Graph-vs-RAG and store tradeoffs

**[REF-21]** PEER. "Rethinking OWL Expressivity: Semantic Units for FAIR and
Cognitively Interoperable Knowledge Graphs", Vogt, Scientific Data 13, 936
(2026), DOI 10.1038/s41597-026-07588-3 (preprint arXiv:2407.10720). VERIFIED.
SUPPORTING. Grounds: property graphs relate information directly to edges; RDF or
OWL only via reification. Citable grounding for OVR-8.

**[REF-22]** PEER. "Knowledge Graphs", Hogan et al., ACM Computing Surveys
54(4), Article 71, 2021, DOI 10.1145/3447772 (open manifestation
arXiv:2003.02320). VERIFIED. SUPPORTING. Grounds: property-graph vs RDF or OWL
distinction; peer-reviewed anchor for the store choice (OVR-8).

**[REF-23]** PROJ. neosemantics (n10s), Neo4j RDF import and export plugin, Neo4j
Labs. VERIFIED. SUPPORTING. Grounds: the RDF or OWL export bridge in OVR-8.

## Delivery and plumbing

**[REF-30]** PRAC. FLI "EU AI Act Compliance Checker" (rule-based form logic;
high-risk determination; FRIA), Future of Life Institute,
artificialintelligenceact.eu. VERIFIED. SUPPORTING. Grounds: a baseline and a
classification-logic source for classify_ai_system. Not the European Commission.

**[REF-31]** STD. Model Context Protocol specification (revision 2026-07-28;
the spec versions by date and has no semantic version), modelcontextprotocol.io,
https://modelcontextprotocol.io/specification/2026-07-28 (URL added 2026-11-11,
when the overview page was fetched and held as ../thesis/refs/REF-31_MCPSpecification.txt).
VERIFIED (revision confirmed current 2026-09-01). SUPPORTING. Grounds: MCP
security and consent (SEC rules, ACC tools); the core security and trust
principles (user consent, data privacy, tool safety with tool descriptions
treated as untrusted); statelessness (no protocol sessions; cross-call state
only as explicit server-minted handles, which this server does not need);
deterministic tools/list ordering (spec SHOULD). Authorization is OPTIONAL in
the spec and OAuth 2.1 is a SHOULD for HTTP transports; the scoped t4a_ Bearer
keys are a documented deviation (architecture.md Section 8). The server serves
2026-07-28 and legacy clients (2025-11-25 and earlier) from one process since
fastmcp 4 (tested since 2026-10-02, C3).

**[REF-32]** PROJ. Graphify (Graphify-Labs),
github.com/Graphify-Labs/graphify. VERIFIED. SUPPORTING. Grounds: provenance and
confidence edge-tag pattern donor; deterministic-parse-before-semantic-extract.

**[REF-33]** OFF. Assessment List for Trustworthy AI (ALTAI) for self-assessment,
High-Level Expert Group on AI, European Commission, 2020. VERIFIED. CORE.
Grounds: the ethics layer (Layer 3). Redistribution needs a license check.

## Added literature (2026-07 consolidation)

**[ADD-01]** OFF. Ethics Guidelines for Trustworthy AI, High-Level Expert Group
on AI, European Commission, 2019. VERIFIED. CORE. Grounds: the seven
requirements and four ethical principles; ethics-layer source. Held in
data/snapshots/.

Identifier added 2026-11-08 for the paper references check: DOI
10.2759/346720, printed for the PDF edition (ISBN 978-92-76-11998-2) in the
imprint on PDF page 2 of the held text (../thesis/refs/ADD-01_HLEGEthicsGuidelines.txt,
made from data/snapshots/hleg_ethics_guidelines_2019_en.pdf); the same imprint
gives DOI 10.2759/177365 for the print edition.

**[ADD-02]** PEER. "Trust in Automation: Designing for Appropriate Reliance",
Lee and See, Human Factors 46(1), 2004, DOI 10.1518/hfes.46.1.50_30392.
VERIFIED. CORE. Grounds: appropriate reliance and calibrated trust, the framing
of the thesis claim.

**[ADD-03]** PEER. "Formalizing Trust in Artificial Intelligence: Prerequisites,
Causes and Goals of Human Trust in AI", Jacovi et al., FAccT 2021, DOI
10.1145/3442188.3445923 (open arXiv:2010.07487). VERIFIED. CORE. Grounds: a
formal account of warranted trust in AI.

**[ADD-04]** PEER. "Trust in Automation: Integrating Empirical Evidence on
Factors That Influence Trust", Hoff and Bashir, Human Factors 57(3), 2015, DOI
10.1177/0018720814547570. VERIFIED. CORE. Grounds: factors shaping trust in
automation.

**[ADD-05]** PEER. "Designing for Responsible Trust in AI Systems: A
Communication Perspective", Liao and Sundar, FAccT 2022, DOI
10.1145/3531146.3533182 (open arXiv:2204.13828). VERIFIED. CORE. Grounds:
trustworthiness cues and responsible trust.

**[ADD-06]** PEER. "Principles alone cannot guarantee ethical AI", Mittelstadt,
Nature Machine Intelligence 1, 2019, DOI 10.1038/s42256-019-0114-4 (open
arXiv:1906.06668). VERIFIED. CORE. Grounds: principles need operationalisation,
the motivation for engineering requirements.

**[ADD-07]** PEER. "From What to How: An Initial Review of Publicly Available AI
Ethics Tools, Methods and Research to Translate Principles into Practices",
Morley et al., Science and Engineering Ethics 26, 2020, DOI
10.1007/s11948-019-00165-5 (open arXiv:1905.06876). VERIFIED. CORE. Grounds:
translating principles into practices.

**[ADD-08]** PEER. "ECCOLA, a Method for Implementing Ethically Aligned AI
Systems", Vakkuri et al., Journal of Systems and Software 182, 2021, DOI
10.1016/j.jss.2021.111067 (open access, CC BY). VERIFIED. CORE. Grounds: a
method for operationalising AI ethics in development.

**[ADD-09]** PEER. "Closing the AI Accountability Gap: Defining an End-to-End
Framework for Internal Algorithmic Auditing", Raji et al., FAccT 2020, DOI
10.1145/3351095.3372873 (open arXiv:2001.00973). VERIFIED. CORE. Grounds:
auditing and accountability framing for evidence and traceability.

**[ADD-10]** PEER. "Towards Regulatory Compliance: Extracting Rights and
Obligations to Align Requirements with Regulations", Breaux et al., IEEE RE 2006.
NEEDS-CHECK (IEEE DOI to confirm). CORE. Grounds: extracting rights and
obligations from regulation, the RE lineage of this work.

**[ADD-11]** PEER. "Analyzing Regulatory Rules for Privacy and Security
Requirements", Breaux et al., IEEE TSE 34(1), 2008, DOI 10.1109/TSE.2007.70746.
VERIFIED. CORE. Grounds: regulatory rules to requirements.

**[ADD-12]** PEER. "GaiusT: Supporting the Extraction of Rights and Obligations
for Regulatory Compliance", Zeni et al., Requirements Engineering 20, 2015, DOI
10.1007/s00766-013-0181-8. VERIFIED. CORE. Grounds: tool-supported obligation
extraction.

**[ADD-13]** PEER. "Automated Extraction of Semantic Legal Metadata using
Natural Language Processing", Sleimi et al., IEEE RE 2018, DOI
10.1109/RE.2018.00022. VERIFIED. CORE. Grounds: semantic legal metadata
extraction.

**[ADD-14]** PEER. "An Analysis of the Requirements Traceability Problem", Gotel
and Finkelstein, IEEE ICRE 1994. VERIFIED. CORE. Grounds: the traceability
problem, foundational to the thesis position.

**[ADD-15]** PEER. "Software Traceability: Trends and Future Directions",
Cleland-Huang et al., FOSE 2014, DOI 10.1145/2593882.2593891. VERIFIED. CORE.
Grounds: modern traceability practice.

**[ADD-16]** PEER. "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena",
Zheng et al., NeurIPS 2023 (arXiv:2306.05685). VERIFIED. CORE. Grounds:
LLM-as-a-judge methodology; the judge design.

**[ADD-17]** PEER. "G-Eval: NLG Evaluation using GPT-4 with Better Human
Alignment", Liu et al., EMNLP 2023, DOI 10.18653/v1/2023.emnlp-main.153.
VERIFIED. SUPPORTING. Grounds: LLM-based evaluation with human alignment.

**[ADD-18]** PEER. "SelfCheckGPT: Zero-Resource Black-Box Hallucination
Detection for Generative LLMs", Manakul et al., EMNLP 2023, DOI
10.18653/v1/2023.emnlp-main.557. VERIFIED. SUPPORTING. Grounds: hallucination
detection; the hallucinated-citation metric.

**[ADD-19]** PEER. "RAGAs: Automated Evaluation of Retrieval Augmented
Generation", Es et al., EACL 2024 Demonstrations, DOI
10.18653/v1/2024.eacl-demo.16. VERIFIED. SUPPORTING. Grounds: RAG evaluation
metrics; grounding and faithfulness measures.

**[ADD-20]** STD. PROV-O: The PROV Ontology, W3C Recommendation, 2013. VERIFIED.
SUPPORTING. Grounds: provenance modelling vocabulary.

**[ADD-21]** STD. Shapes Constraint Language (SHACL), W3C Recommendation, 2017.
VERIFIED. SUPPORTING. Grounds: validation-gate (reject-not-infer) modelling.

**[ADD-22]** OFF. Official EU AI Act Compliance Checker, AI Act Service Desk,
European Commission. VERIFIED. SUPPORTING. Grounds: the official classification
tool as a comparison point.

**[ADD-23]** OFF. EUR-Lex and CELLAR data reuse documentation (API and SPARQL),
Publications Office of the EU. VERIFIED. SUPPORTING. Grounds: authoritative
ingestion and reuse terms (OVR-2).

**[ADD-24]** PEER. "To Be High-Risk, or Not To Be: Semantic Specifications and
Implications of the AI Act's High-Risk AI Applications and Harmonised Standards",
Golpayegani et al., FAccT 2023, DOI 10.1145/3593013.3594050. VERIFIED. CORE.
Grounds: semantic modelling of high-risk classification (OVR-1, DEC-10).

**[ADD-25]** PRE. "GraphCompliance" (knowledge-graph compliance reasoning), Chung
et al., arXiv:2510.26309 (2025), DOI 10.48550/arXiv.2510.26309. VERIFIED. CORE.
Grounds: graph-based compliance reasoning; a recent sibling.

**[ADD-26]** PEER. "RAGulating Compliance", Agarwal et al., arXiv:2508.09893
(2025), also CEUR-WS Vol. 4085. VERIFIED. SUPPORTING. Grounds: retrieval plus
regulation compliance pipeline.
(Tag corrected 2026-10-08, records question F7: refs/MANIFEST.md:25 lists the CEUR-WS Vol-4085 copy among the versions of record, so the entry reads PEER; the arXiv copy stays as history.)

**[ADD-27]** PRE. "PrivComp-KG" (privacy compliance knowledge graph),
arXiv:2404.19744 (2024), also IEEE. NEEDS-CHECK (authors and IEEE venue to
confirm). SUPPORTING. Grounds: privacy compliance KG; a cross-domain sibling.

**[ADD-28]** OFF. Commission guidelines on high-risk AI systems (draft),
European Commission, 2026. VERIFIED. SUPPORTING. Grounds: official high-risk
classification guidance (OVR-1).

**[ADD-29]** PEER. "Systematic mapping study on requirements engineering for
regulatory compliance of software systems", Kosenkov, Elahidoost, Gorschek,
Fischbach, Mendez, Unterkalmsteiner, Fucci, Mohanani, Information and Software
Technology 178 (2025) 107622, DOI 10.1016/j.infsof.2024.107622 (added 2026-11-11 from the held text). VERIFIED (read in full 2026-09-01). CORE.
Grounds: the field map (280 studies to 2023-12-31, so pre-LLM); abstractness
of regulations 96/255; tool support gap 28/249 vs methodology 173/249.

**[ADD-30]** PEER. "From Regulation to Requirements: An Automated Requirement
Derivation and Explanation Pipeline", Nair and Anish (TCS), arXiv:2607.04448v1
[cs.SE], 5 Jul 2026, no version of record yet. VERIFIED (read in full
2026-09-02). CORE. Grounds: closest overlap; GPT-5 pipeline deriving
system-agnostic requirements from the full GDPR and EU AI Act clause sets
(F1 0.82/0.78) with a traceability matrix; its outputs never reach a codebase.

Added 2026-11-05: ADD-30 is now PEER. Published as Nair and Anish, in the 2026
IEEE 34th International Requirements Engineering Conference (RE), IEEE, DOI
10.1109/RE68928.2026.00038, held as
../thesis/refs/ADD-30_RegulationToRequirements.pdf (11 PDF pages), supplied by
Jose on 2026-11-05. Its research questions and the passages the REFSQ 2027
work quotes are word for word those of the preprint above; the PRE label above
is kept as written on its date, and the published version is the one to cite.
Leading tag set to PEER 2026-11-08 (the published version is held; the check reads the leading tag).

**[ADD-31]** PEER. "Addressing Legal Requirements in Requirements Engineering",
Otto and Anton, 15th IEEE RE Conference (RE 2007), pp. 5-14, DOI
10.1109/RE.2007.65. VERIFIED (read in full 2026-09-02; author copy). CORE.
Grounds: the legal-requirements RE survey (38 papers, nine formalisms); "no
final product or working system ever resulted from the research".

**[ADD-32]** PRE. "From Obligation to Specification: A Survey on Validating EU
AI Act Requirements in RE", Lai, Giesselbach, Koch, Allende-Cid,
arXiv:2607.21608v1 [cs.SE], 18 May 2026, no version of record yet. VERIFIED
(read in full 2026-09-02; despite the title it is a 10-interview practitioner
study, not a survey). SUPPORTING. Grounds: practitioner demand side; its
minimum requirement (d) demands explicit uncertainty representation and
conservative recommendations, unimplemented.

**[ADD-33]** PEER. "Regulatory Requirements Compliance in Requirements
Engineering: A Systematic Classification and Analysis", M. Mahmudul Hasan
(NOT Akhigbe; a past error confused them), IJSSOE 6(4), 2016, pp. 22-35
[VERIFY], DOI 10.4018/IJSSOE.2016100102 [VERIFY]. NOT HELD (IGI Global
paywall, no preprint; see thesis refs/paywalled.md); every field [VERIFY]
until the PDF is obtained. SUPPORTING. Grounds: systematic classification of
regulatory-compliance approaches in RE.
DROPPED 2026-10-08 (Jose: a 2016 review of the field's approaches is out of date; "of course it has changed, so this is not good reference"); never obtained, cited nowhere in the thesis records; the current survey of the same ground is ADD-29 (Kosenkov et al., IST 2025). Do not cite, do not acquire.

**[ADD-34]** PEER. "Assessing the Accuracy of Legal Implementation Readiness
Decisions", Massey, Smith, Otto, Anton, IEEE RE 2011, pp. 207-216, DOI
10.1109/RE.2011.6051661 [VERIFY: DOI not printed in the author copy].
VERIFIED (read in full 2026-09-02). CORE. Grounds: humans measured at the
readiness judgment (32 students Fleiss kappa 0.0792, consensus specificity
0.20 vs experts); motivates tool support and defines "legally implementation
ready".

**[ADD-35]** PRE. "Learning When Not to Decide: A Framework for Overcoming
Factual Presumptuousness in AI Adjudication", Afane, Robitschek, Ouyang, Ho,
arXiv:2604.19895, 2026; forthcoming at ICAIL 2026 [VERIFY: ACM DOI and pages
once published]. VERIFIED. CORE. Grounds: direct threat to the
calibrated-abstention claim; an evaluated legal system (SPEC) that withholds
decisions and names missing operative facts; cede or distinguish.

**[ADD-36]** PRE. "LegalBench-RAG: A Benchmark for Retrieval-Augmented
Generation in the Legal Domain", Pipitone and Houir Alami, arXiv:2408.10343,
2024. VERIFIED. CORE. Grounds: exact character-span attribution as the
retrieval unit in legal RAG; bounds the span-provenance story.

**[ADD-37]** PEER. "A Machine Learning Approach for Tracing Regulatory Codes
to Product Specific Requirements", Cleland-Huang, Czauderna, Gibiec,
Emenecker, ICSE 2010, pp. 155-164, DOI 10.1145/1806799.1806825. VERIFIED
(Crossref; full text NOT HELD, ACM paywall, quote nothing until the PDF is in
hand). CORE. Grounds: the classic evaluated regulation-to-requirement
trace-recovery work the last-mile claim positions against.
Reading fixed 2026-10-08 (Jose, on downloading it): a motivating source for the problem (tracing regulatory codes to requirements is an established, evaluated problem since 2010), never a method source ("since it is from 2010 it cannot be used like 'so we used their methods' ... because today in 2026 they are different, but im including"). Jose supplies the version of record through TUNI.
VoR held since 2026-10-08 (ADD-37_RegulatoryCodesTracing.pdf, supplied by Jose through TUNI; the IEEE Xplore manifestation of the ACM/IEEE ICSE 2010 proceedings paper, printed pages 155 to 164, no DOI printed); quote from it (refs/notes/ADD-37.md).

**[ADD-38]** PRE. "R2Code: A Self-Reflective LLM Framework for
Requirements-to-Code Traceability", Wang, Keung, Ma, Mao, Chen, Li,
arXiv:2604.22432, 2026; accepted to IEEE COMPSAC 2026 [VERIFY: final IEEE DOI
once published]. VERIFIED. CORE. Grounds: generic requirement-to-code tracing
is occupied; the last-mile claim cedes it and keeps the legal-origin chain.

**[ADD-39]** PEER. "From Law to Gherkin: A Human-Centred Quasi-Experiment on
the Quality of LLM-Generated Behavioral Specifications from Food-Safety
Regulations", Hassani, Sabetzadeh, Amyot, Information and Software Technology
195 (2026) 108122, DOI 10.1016/j.infsof.2026.108122 (open access). VERIFIED.
CORE. Grounds: closest evaluated regulation-to-specification endpoint short
of code; bounds the last-mile claim from above.

Corrected 2026-11-08 for the paper references check: the title above read
"Behavioural"; the first page of the held text
(../thesis/refs/ADD-39_LawToGherkin.txt) prints "behavioral".

**[ADD-40]** PEER. "Classifier or Prompt: A Case Study on Legal Requirements
Traceability", Etezadi, Abualhaija, Arora, Briand, Empirical Software
Engineering 31(4):85, 2026, DOI 10.1007/s10664-026-10827-1 (VoR paywalled;
arXiv:2502.04916 held as preprint; quote only from the VoR once obtained).
VERIFIED (Crossref). CORE. Grounds: strongest recent empirical
legal-requirements trace-recovery comparison in the LLM era.
VoR held since 2026-10-08 (ADD-40_ClassifierOrPrompt.pdf, supplied by Jose through TUNI; Springer version of record, 47 pages, DOI printed on the first page, published online 2 March 2026); quote from it (refs/notes/ADD-40.md). The ADD-40_ClassifierOrPrompt_PREPRINT.pdf file stays as history and is never quoted.

**[ADD-41]** PEER. "Identification and Visual Representation of Explicit Legal
Definitions, Their Relations and Implicit Actors in Regulatory Documents",
Sai, Rossi, Damaratskaya, Winter, Rinderle-Ma, Computer Law and Security
Review 58 (2025) 106174, DOI 10.1016/j.clsr.2025.106174 (open access).
VERIFIED. CORE. Grounds: closest published basis for actor-aware scoping;
bears on regulator-bound filtering and the actor-resolution audit.

**[ADD-42]** PEER. "Compliance-as-Code for AI-Driven Identity Systems:
Clause-to-Control Traceability and Machine-Readable Evidence", Nweke and Yeng,
IEEE Access 14 (2026) 28258-28281, DOI 10.1109/ACCESS.2026.3665991 (open
access, CC BY 4.0). VERIFIED. CORE. Grounds: clause-to-control-to-evidence
prior art; its endpoint is controls and evidence, not source-code locations.

**[ADD-43]** PEER. "An Empirical Study on LLM-based Classification of
Requirements-related Provisions in Food-safety Regulations", Hassani,
Sabetzadeh, Amyot, Empirical Software Engineering 30(3):72, 2025, DOI
10.1007/s10664-025-10619-z (VoR paywalled; arXiv:2501.14683 held as preprint;
quote only from the VoR once obtained). VERIFIED (DBLP, Crossref). CORE.
Grounds: provision classification by requirements-related concepts, domain
classes rather than an engineering-response taxonomy. 2026-10-08: the VoR is
held since 2026-10-08 as ADD-43_FoodSafetyProvisions.pdf (supplied by Jose
through TUNI; Empirical Software Engineering (2025) 30:72, 40 pages, accepted
28 January 2025, published online 26 February 2025); quote from it
(refs/notes/ADD-43.md); the _PREPRINT file stays as history and is never
quoted.

**[ADD-44]** PRE. "Executable Governance for AI: Translating Policies into
Rules Using LLMs", Datla, Vurity, Dash, Ahmad, Adnan, Rafi, arXiv:2512.04408,
2025; accepted to the AAAI-26 AI Governance Workshop [VERIFY: proceedings
citation once available]. VERIFIED. SUPPORTING. Grounds: LLM extraction
coupled with deterministic checks; adjacent to the judge-gated
extraction-audit claim.

**[ADD-45]** PEER. "From Policy to Pipeline: A Governance Framework for AI
Development and Operations Pipelines", Butt, Iqbal, Arshad, IEEE Access 14
(2026) 1373-1397, DOI 10.1109/ACCESS.2025.3647479 (open access, CC BY 4.0;
the 2025 DOI prefix against volume 14 is explained on page 1: published 23
Dec 2025). VERIFIED. CORE. Grounds: GEAP's signed, content-addressed
governance artifacts; bears on the provenance and evidence story. Note: the
triage suspected this citation was fabricated; direct verification 2026-09-02
found it real.

**[ADD-46]** PEER. *Experimentation in Software Engineering*, Wohlin,
Runeson, Höst, Ohlsson, Regnell, Wesslén, Springer, 2012, ISBN
978-3-642-29043-5, DOI 10.1007/978-3-642-29044-2 (book; 3145 citations on
Crossref, 2026-09-26). VERIFIED. CORE. Grounds: the research-method words for
a judge run: "pilot study" and "main run" as a pair (pp. 177 and 195), "trial
run" as a pilot of a whole experiment with people (p. 116), and a study
protocol kept under version control (p. 60).

**[ADD-47]** STD. ACM SIGSOFT Empirical Standards, Registered Reports
supplement, Ralph et al., github.com/acmsigsoft/EmpiricalStandards,
docs/supplements/RegisteredReports.md, commit 554118c (2026-09-17). Community
standard of ACM SIGSOFT, not a formal standards body. VERIFIED. CORE.
Grounds: "study plan" for the record fixed before a study runs, "execute the
plan" for the run, and a pilot study as a source of preliminary data.

**[ADD-48]** STD. ACM SIGSOFT Empirical Standards, Experiments (with Human
Participants), Ralph et al., github.com/acmsigsoft/EmpiricalStandards,
docs/standards/Experiments.md, commit 554118c (2026-09-17). Community
standard of ACM SIGSOFT, not a formal standards body. VERIFIED. SUPPORTING.
Grounds: "pilot studies" for small preliminary studies (footnote 5).

**[ADD-49]** PEER. "Reporting Experiments in Software Engineering",
Jedlitschka, Ciolkowski, Pfahl, in Shull, Singer, Sjøberg (eds.), *Guide to
Advanced Empirical Software Engineering*, Springer, 2008, pp. 201-228, DOI
10.1007/978-1-84800-044-5_8 (book chapter; 206 citations on Crossref,
2026-09-26). Quote only the published chapter: the authors' preliminary
version has different wording. VERIFIED. CORE. Grounds: "the plan or
protocol that is used to perform the experiment" (p. 214) and reporting the
run against the plan (Section 3.8, p. 220).

**[ADD-50]** PEER. "Personal Opinion Surveys", Kitchenham, Pfleeger, in
Shull, Singer, Sjøberg (eds.), *Guide to Advanced Empirical Software
Engineering*, Springer, 2008, pp. 63-92, DOI 10.1007/978-1-84800-044-5_3
(book chapter; 339 citations on Crossref, 2026-09-26). VERIFIED. CORE.
Grounds: a pilot uses the same procedures on a smaller sample to find
problems with how the study will run (p. 78), and is paired with "the main
survey" (p. 89).

**[ADD-51]** PEER. "Guidelines for conducting and reporting case study
research in software engineering", Runeson, Höst, Empirical Software
Engineering 14(2):131-164, 2009, DOI 10.1007/s10664-008-9102-8 (open
access; 2896 citations on Crossref, 2026-09-26). VERIFIED. SUPPORTING.
Grounds: a study protocol kept under version control (p. 141), the original
of the sentence ADD-46 reuses.

**[ADD-52]** PEER. "Guidelines for Empirical Studies in Software Engineering
involving Large Language Models", Baltes, Angermeir, Arora, et al. (22
authors), arXiv:2508.15503, held as version 5 (2026-05-10); the arXiv record
says accepted in Empirical Software Engineering [VERIFY: journal DOI once
published; none found 2026-09-26]. VERIFIED. SUPPORTING. Grounds: a pilot
study to estimate the variability of repeated LLM runs before the study
proper (v5 p. 37).

Added 2026-11-05: ADD-52 is now PEER. Published as Baltes et al., Empirical
Software Engineering (2027) 32:64, DOI 10.1007/s10664-026-10922-3, accepted
29 June 2026, held as ../thesis/refs/ADD-52_LLMGuidelinesSE.pdf (71 pages),
supplied by Jose on 2026-11-05, who chose it for the REFSQ 2027 paper ("this is
good because has paul ralph inside, let suse this"). The published version is
the one to cite; the PRE label and the [VERIFY] above are kept as written on
their date, and this entry closes that [VERIFY].
Leading tag set to PEER 2026-11-08 (the published version is held; the check reads the leading tag).

**[ADD-53]** PEER. "Trust or Escalate: LLM Judges with Provable Guarantees
for Human Agreement", Jung, Brahman, Choi, ICLR 2025 (official proceedings
PDF). VERIFIED. SUPPORTING. Grounds: in LLM-as-a-judge work a "calibration
set" is a small set of human preferences on which a judge's threshold is
chosen (pp. 1 to 3), so "calibration" is not used as the name of a paid run.

**[ADD-54]** STD. ISO/IEC/IEEE 29148:2018, "Systems and software engineering,
Life cycle processes, Requirements engineering", DOI
10.1109/IEEESTD.2018.8559686. VERIFIED 2026-10-01, read in TUNI's licensed
copy. CORE. Grounds: the requirement type of B65 (functional, quality,
process): clause 5.2.8.3 lists six examples of the type attribute,
Functional/Performance, Interface, Process Requirements (including
compliance with national, state or local laws), Quality (Non-Functional)
Requirements, Usability/Quality-in-Use Requirements and Human Factors
Requirements (printed pp. 15 to 16), of which the project uses three
(DEC-19, which does not read the laws sentence as making every legal duty a
process requirement), and clause 3.1.7 defines a constraint as reaching the
process used to develop a system (p. 3).

**[ADD-55]** STD. ISO/IEC/IEEE 24765:2017, "Systems and software
engineering, Vocabulary", DOI 10.1109/IEEESTD.2017.8016712. VERIFIED
2026-10-01, read in TUNI's licensed copy. CORE. Grounds: the definitions of
"functional requirement" (3.1704, p. 195) and "quality requirement" (3.3287,
definition 1, p. 364). Supersedes the mention of 24765 marked "UNVERIFIED by
Claude, paywalled" in thesis/sdd/2026-09-29-B100-board/brief.md.

**[ADD-56]** PEER. "On Non-Functional Requirements", Glinz, 15th IEEE
International Requirements Engineering Conference (RE 2007), pp. 21-26, DOI
10.1109/RE.2007.45 (466 citations on Crossref, 2026-10-01). VERIFIED
2026-10-01, read in TUNI's licensed copy. CORE. Grounds: process requirements
are peers of functional and quality requirements, "distinguished at the root
level and not in a sub-category such as non-functional requirements"
(section 4.2, p. 24).

**[ADD-57]** STD. Guide to the Software Engineering Body of Knowledge
(SWEBOK Guide) V4.0a, IEEE Computer Society, 2024. IEEE Computer Society
guide; its V3.0 was adopted as ISO/IEC TR 19759:2015, V4.0 is not an ISO
document. VERIFIED 2026-10-01. SUPPORTING. Grounds: process (project)
requirements at the root beside product requirements: Software Requirements
KA 1.3 (p. 1-3) and Figure 1.2 (p. 1-4).

**[ADD-58]** OFF. European Commission, Commission Implementing Decision
C(2025) 3871 final, Annexes 1 to 2 (standardisation request on artificial
intelligence), 23.6.2025. VERIFIED 2026-10-01. SUPPORTING. Grounds: the AI
Act's standardisation request separates "requirements applicable to
high-risk AI systems" from "process requirements" (Annex II, section 1, p. 4).

**[ADD-59]** PEER. "Inter-Coder Agreement for Computational Linguistics",
Artstein, Poesio, Computational Linguistics 34(4):555-596, 2008, DOI
10.1162/coli.07-034-R2 (960 citations on Crossref, 2026-10-02). VERIFIED
2026-10-02. CORE. Grounds: observed agreement "on its own it does not yield
values that can be compared across studies" (p. 558), so the annotation
design's "agreed" is labelled raw agreement and never read against kappa
thresholds (spec G D-G40); unit identification as its own reliability
question (p. 582).

**[ADD-60]** PEER. "Inter-annotator Agreement for ERE annotation", Kulick,
Bies, Mott, Proceedings of the 2nd Workshop on EVENTS, ACL 2014, pp. 21-25,
DOI 10.3115/v1/W14-2904 (workshop paper describing a design, no results).
VERIFIED 2026-10-02. SUPPORTING. Grounds: a mapping between mentions "as the
basis for all further evaluation" (p. 22) and an all-components exact match
beside partial mismatch categories (p. 24), the pattern of D-G40.

**[ADD-61]** PEER. "The Unified and Holistic Method Gamma (γ) for
Inter-Annotator Agreement Measure and Alignment", Mathet, Widlöcher,
Métivier, Computational Linguistics 41(3):437-479, 2015, DOI
10.1162/COLI_a_00227. VERIFIED 2026-10-02. CORE. Grounds: the objection that
"measuring and aligning cannot constitute two successive stages" (p. 448,
p. 473), named in D-G40 with its scope (units on a continuum, p. 473) and
kept against by Jose's choice of 2026-09-28.

**[ADD-62]** PEER. "An automated framework for the extraction of semantic
legal metadata from legal texts", Sleimi, Sannier, Sabetzadeh, Briand, Ceci,
Dann, Empirical Software Engineering 26(3), article 43, 2021, DOI
10.1007/s10664-020-09933-5 (the journal extension of ADD-13). Cite the
published version only, never arXiv 2001.11245. VERIFIED 2026-10-02. CORE.
Grounds: inter-annotator agreement counted only "when both annotators
assigned the same metadata type to the same span of text" (p. 16), and a
second annotator on 10% of the statements (p. 30).

**[ADD-63]** PEER. "Learning from Disagreement: A Survey", Uma, Fornaciari,
Hovy, Paun, Plank, Poesio, Journal of Artificial Intelligence Research
72:1385-1470, 2021, DOI 10.1613/jair.1.12752 (open access; 102 citations on
Crossref, 2026-10-02). VERIFIED 2026-10-02. CORE. Grounds: training directly
with soft labels beat aggregated or gold labels on substantial datasets with
many high-quality judgments (p. 1385), the reason the full distribution of
Layer 3 verdicts is kept beside the adjudicated reference (spec G Section 6,
LAYER3_DECISION3).

**[ADD-64]** PEER. "Anchoring and Agreement in Syntactic Annotations",
Berzak, Huang, Barbu, Korhonen, Katz, Proceedings of EMNLP 2016, pp.
2215-2224, DOI 10.18653/v1/D16-1239. VERIFIED 2026-10-02. CORE. Grounds: a
"clear anchoring effect" when annotators edit parser output, with
"overestimation of parsing performance" (p. 2215), the reason for the blind
subset (spec G Section 6 step 3, LAYER3_DECISION4).

**[ADD-65]** PEER. "Influence of Pre-Annotation on POS-Tagged Corpus
Development", Fort, Sagot, Proceedings of the Fourth Linguistic Annotation
Workshop (LAW IV), ACL 2010, pp. 56-63, aclanthology.org/W10-1807 (no DOI).
VERIFIED 2026-10-02. CORE. Grounds: pre-annotation gives "a gain in quality"
with "biases that should be identified and notified to the annotators"
(p. 62), and contingency tables between annotation and reference (p. 61);
the blind subset and the correction-rate table of spec G Section 6.

**[ADD-66]** PEER. "TextEE: Benchmark, Reevaluation, Reflections, and Future
Challenges in Event Extraction", Huang, Hsu, Parekh, Xie, et al., Findings of
the Association for Computational Linguistics: ACL 2024, pp. 12804-12825, DOI
10.18653/v1/2024.findings-acl.760. Cite the published version, not arXiv
2311.09562. VERIFIED 2026-10-02. SUPPORTING. Grounds: trigger and argument
identification beside classification, each a strict score (p. 12807,
p. 12808), practice evidence for D-G40's strict figure beside per-slot
figures.

**[ADD-67]** STD. ACM SIGSOFT Empirical Standards, Inter-Rater Reliability
and Agreement supplement, Ralph et al., github.com/acmsigsoft/EmpiricalStandards,
docs/supplements/InterRaterReliabilityAndAgreement.md, commit 554118c
(2026-09-17). Community standard of ACM SIGSOFT, not a formal standards
body. VERIFIED 2026-10-02. CORE. Grounds: "IRR/IRA broken down by property
or wave of analysis" as a desirable attribute, and "Calculating multiple
IRR/IRA measures and reporting only the most favourable (p-hacking)" as an
antipattern (D-G40).

Identifier added 2026-11-08 for the paper references check (the file at the
commit above, checked to resolve on 2026-11-08), URL
https://github.com/acmsigsoft/EmpiricalStandards/blob/554118c/docs/supplements/InterRaterReliabilityAndAgreement.md

**[ADD-68]** STD. ACM SIGSOFT Empirical Standards, Questionnaire Surveys,
Ralph et al., github.com/acmsigsoft/EmpiricalStandards,
docs/standards/QuestionnaireSurveys.md, commit 554118c (2026-09-17).
Community standard of ACM SIGSOFT, not a formal standards body. VERIFIED
2026-10-02. SUPPORTING. Grounds: a survey "describes how responses were
managed/monitored, including contingency actions for non-responses and
drop-outs" and "analyzes response rates" (essential attributes), the
participation counts of spec G D-G53.

**[ADD-69]** STD. The American Association for Public Opinion Research,
"Standard Definitions: Final Dispositions of Case Codes and Outcome Rates for
Surveys", 10th edition, AAPOR, 2023,
aapor.org/wp-content/uploads/2023/05/Standards-Definitions-10th-edition.pdf.
Professional association standard, not a formal standards body. VERIFIED
2026-10-02. SUPPORTING. Grounds: the vocabulary only (spec G D-G53): a
partial interview (code 1.2) and a break-off (code 2.12) are both a
respondent who started and did not finish (p. 10); the project's "abandoned"
covers the two together.

**[ADD-70]** PROJ. nervaluate, MantisAI, github.com/MantisAI/nervaluate,
README.md at commit cde2d1b (2026-03-12). Software package, not a paper.
VERIFIED 2026-10-02. SUPPORTING. Grounds: the strict, exact, partial and type
evaluation schemes stated in its README, practice evidence that a strict
figure is reported beside lenient ones (D-G40); never sole grounding.

**[ADD-71]** PEER. "Deciphering disagreement in the annotation of EU
legislation", van Dijck, Aguilera, Chakravarthy, Artificial Intelligence and
Law 34:191-226, 2026 (published online 2024-11-12), DOI
10.1007/s10506-024-09423-9 (open access, CC BY 4.0). VERIFIED 2026-10-02.
SUPPORTING. Grounds: on EU legislative provisions, agreement levels "vary based
on the stage of measurement (before/after revisions), the nature of the task,
the method of assessment, and the annotator combination", and annotators
"identified multiple valid interpretations" (p. 191); spec G Section 6
reports agreement per task and stage and keeps the spread of verdicts.

**[ADD-72]** PEER. "Factorials Experiments, Covering Arrays, and
Combinatorial Testing", Kacker, Kuhn, Lei, Simos, Mathematics in Computer
Science 15(4):715-739, 2021, DOI 10.1007/s11786-021-00502-7 (6 citations on
Crossref, 11 on Semantic Scholar, 2026-10-02; passes the bar by peer
review). Held as Springer's typeset file posted on NIST's site (issue pages
not printed; pages cited by PDF page). VERIFIED 2026-10-03. CORE. Grounds:
a factor's effect is measured "while the values of the other factors are
fixed", and an interaction is "the difference in the conditional main
effects" (Section 2, PDF p. 3): each step of the ablation ladder is a
conditional effect (thesis sdd/2026-10-03-B104-ablation-design, R1), and the
sixth condition, the runtime judge without the build judge, reports each
judge's contribution on its own (B104 decision 4).

**[ADD-73]** PEER. "The Hitchhiker's Guide to Testing Statistical
Significance in Natural Language Processing", Dror, Baumer, Shlomov,
Reichart, Proceedings of the 56th Annual Meeting of the ACL (Volume 1),
2018, pp. 1383-1392, DOI 10.18653/v1/P18-1128 (557 citations on Semantic
Scholar, 173 on Crossref, 2026-10-02). VERIFIED 2026-10-03. CORE. Grounds:
McNemar's test is "designed for paired nominal observations (binary
labels)" (p. 1387), and testing several hypotheses raises "the probability
of making one or more false claims" (p. 1389): the ablation's analysis uses
McNemar on one paired set of correctness outcomes and a predeclared family
of primary contrasts with a multiplicity correction (B104 R7).

**[ADD-74]** PEER. "Approximate Statistical Tests for Comparing Supervised
Classification Learning Algorithms", Dietterich, Neural Computation
10(7):1895-1923, 1998, DOI 10.1162/089976698300017197 (4180 citations on
Semantic Scholar, 2907 on Crossref, 2026-10-02). VoR paywalled; the author
copy (manuscript of 1997-12-30) is held as _PREPRINT; quote only from the
VoR once obtained, its pages replacing the author copy's. VERIFIED
2026-10-03 (metadata; quotes read in the author copy). SUPPORTING. Grounds:
McNemar's test concerns only "whether an example is classified correctly or
incorrectly", whatever the number of classes (Section 2, author copy p. 6),
and "does not directly measure variability due to the choice of the
training set or the internal randomness" (Section 3.1, author copy p. 7):
the ablation's result is worded for the one frozen build (B104 R2, R7).
VoR held since 2026-10-08 (ADD-74_ApproximateStatisticalTests.pdf, supplied by Jose through TUNI; the MIT Press version of record, 29 pages, its first page printing "Neural Computation 10, 1895-1923 (1998)", neither the issue number nor the DOI printed; an image-only scan with no text layer, so the quotes were re-found by eye on the page images); the quotes are re-anchored with the VoR's pages (refs/notes/ADD-74.md): Section 2 is p. 1901, where the VoR reads "none of the results in this article depend on this assumption, since our only concern will be whether an example is classified correctly or incorrectly" (the author copy read "in this paper"), and Section 3.1 is p. 1903; these replace the author copy's pages 6 and 7 above. The ADD-74_ApproximateStatisticalTests_PREPRINT.pdf author copy stays as history and as the gate's searchable text surrogate only, never quoted.

**[ADD-75]** PEER. "LegalBench: A Collaboratively Built Benchmark for
Measuring Legal Reasoning in Large Language Models", Guha, Nyarko, Ho, Ré,
et al. (40 authors), Advances in Neural Information Processing Systems 36
(NeurIPS 2023), Datasets and Benchmarks Track, pp. 44123-44279, DOI
10.52202/075280-1915 (527 citations on Semantic Scholar, 2026-10-02; 83 on
Crossref, 2026-10-03). VERIFIED 2026-10-03. SUPPORTING. Grounds: a legal
benchmark built where "domain experts take an active and participatory role
in the crafting of evaluation tasks" (Section 1, p. 2): precedent for domain
experts building a legal answer key, here the ablation's hand-made test set,
labelled by two people on every case (B104 decision 2); not a rule on who or
how many.

**[ADD-76]** STD. ACM SIGSOFT Empirical Standards, Benchmarking (of Software
Systems), Ralph et al., github.com/acmsigsoft/EmpiricalStandards,
docs/standards/Benchmarking.md, commit 554118c (2026-09-17). Community
standard of ACM SIGSOFT, not a formal standards body. VERIFIED 2026-10-03.
CORE. Grounds: a benchmark study "discusses the construct validity of the
benchmark" (line 40), "Tailoring the benchmark for a specific method,
technique or tool, which is evaluated with the benchmark" is an antipattern
(line 80), and stability is assessed with "sufficient experiment
repetitions" (line 36): the published REF-15 benchmark is reported as
agreement with its own labels, its 88 disagreements are reported and not
relabelled, and the repetitions are fixed by a pilot (B104 decisions 1 and
3, R5). The closer fit for an automated tool evaluation than ADD-48, whose
scope is experiments with human participants.

**[ADD-77]** PEER. "Analyzing Dataset Annotation Quality Management in the
Wild", Klie, Eckart de Castilho, Gurevych, Computational Linguistics
50(3):817-866, 2024, DOI 10.1162/coli_a_00516 (open access; 99 citations on
Semantic Scholar, 41 on Crossref, 2026-10-03; passes the bar by peer
review). VERIFIED 2026-10-03. CORE. Grounds: the authors' own annotation was
"only annotated by a single author but inspected several times to guarantee
correctness and consistency" (Section 4.4, p. 838), the precedent for the
staffing design with no helpers (thesis sdd/2026-10-01-B107-resourcing,
decision brief revision 3), a literature annotation, not a legal one; and
"at least ≈ 500 instances" for plus or minus 0.05 at an agreement of 0.8,
with no confidence interval for agreement found in the papers analysed
(Section 5.9, p. 848): the reliability set of 100 is a resource-limited
audit reported with its interval.

**[ADD-78]** PEER. "Question Answering for Privacy Policies: Combining
Computational and Legal Perspectives" (PrivacyQA), Ravichander, Black,
Wilson, Norton, Sadeh, Proceedings of EMNLP-IJCNLP 2019, pp. 4947-4958, DOI
10.18653/v1/D19-1500 (Crossref gives pp. 4946-4957, off by one; 166
citations on Semantic Scholar, 65 on Crossref, 2026-10-03). VERIFIED
2026-10-03. SUPPORTING. Grounds: "seven experts with legal training"
answer questions that crowdworkers wrote (Section 3.2, p. 4950), "every
question in the test set is answered by at least two additional experts"
(Section 3.3, p. 4950), and the question writers were not shown the
policies "to avoid inadvertent biases" (Section 3.1, p. 4949): precedent
for separating who writes the hand-made test cases from who answers them
(B107 decision brief revision 3, two and three helpers); an adaptation.

**[ADD-79]** PEER. "Interrater Disagreement Resolution: A Systematic
Procedure to Reach Consensus in Annotation Tasks", Oortwijn, Ossenkoppele,
Betti, Proceedings of the Workshop on Human Evaluation of NLP Systems
(HumEval), 2021, pp. 131-141, aclanthology.org/2021.humeval-1.15 (no DOI;
25 citations on Semantic Scholar, 2026-10-03; peer-reviewed workshop).
VERIFIED 2026-10-03. CORE. Grounds: consensus "should be striven for,
through a systematic procedure for disagreement resolution" (abstract,
p. 131), with "explicit decisions from raters after deliberation" that make
"the conditions of dataset creation clear" (Section 2, p. 133), and a
pre-appointed person or "majority rule" for what stays unresolved
(Section 4.2, p. 136): the adjudication column of the B107 decision brief
revision 3, the initial labels kept and each adjudicated decision recorded
with its reason.

**[ADD-80]** PEER. "Don't Blame the Annotator: Bias Already Starts in the
Annotation Instructions", Parmar, Mishra, Geva, Baral, Proceedings of EACL
2023, pp. 1779-1789, DOI 10.18653/v1/2023.eacl-main.130 (76 citations on
Semantic Scholar, 21 on Crossref, 2026-10-03). VERIFIED 2026-10-03.
SUPPORTING. Grounds: "instruction bias widely exists in NLU benchmarks,
often leading to an overestimation of model performance" (Section 1,
p. 1780); for T5-base on QUOREF, F1 86.7 on the test questions that follow
the instruction patterns against 73.1 on those that do not, a 13.6 point
gap (Table 4, p. 1782, read from the rendered page; three random seeds):
a measured nearby effect in the B107 decision brief's paragraph on the
builder's bias, not a measure of a tool builder's bias.

**[ADD-81]** PEER. "Preregistering NLP research", van Miltenburg, van der
Lee, Krahmer, Proceedings of NAACL-HLT 2021, pp. 613-623, DOI
10.18653/v1/2021.naacl-main.51 (36 citations on Semantic Scholar, 9 on
Crossref, 2026-10-03). VERIFIED 2026-10-03. SUPPORTING. Grounds:
preregistration sites "provide a time stamp; evidence that you indeed made
all the relevant decisions before carrying out the study" (Section 2,
p. 614): the B107 decision brief's mitigation of preregistering the plan,
the staffing branches and the analysis; method support, not a measured
reduction of the builder's bias.

**[ADD-82]** PEER. "Adjudicating LLMs as PropBank Annotators" (title as
printed on p. 112; the Anthology metadata reads "Adjudicators"), Bonn,
Tayyar Madabushi, Hwang, Bonial, Proceedings of the Fifth International
Workshop on Designing Meaning Representations (DMR 2024) at LREC-COLING
2024, pp. 112-123, aclanthology.org/2024.dmr-1.12 (no DOI; 0 citations on
OpenAlex, 2026-10-03; peer-reviewed workshop). VERIFIED 2026-10-03.
SUPPORTING. Grounds: the paper tests models as annotators, not as
adjudicators: it evaluates "the ability of large language models (LLMs) to
provide PropBank semantic role label annotations" (abstract, p. 112), with
"a best result of 48.6% numbered-arg matches overall" on 35 sentences
(pp. 115 and 118) against "the reported PropBank human average of 88.3%"
(p. 113). The B107 decision brief cites it only for this; the rule that a
model never decides a reference label rests on the brief's reasoning and on
ADD-16, not on this paper.

**[ADD-83]** OFF. Council Regulation (EU) No 216/2013 of 7 March 2013 on the
electronic publication of the Official Journal of the European Union, OJ L 69,
13.3.2013, pp. 1 to 3. CELEX 32013R0216, ELI
http://data.europa.eu/eli/reg/2013/216/oj (the English PDF/A of the Official
Journal, from CELLAR). VERIFIED 2026-10-04. SUPPORTING. Grounds: only the
electronic edition of the Official Journal is authentic, so the consolidated
text of 27.7.2026, which is not an Official Journal publication, is not the
legal text and every Layer 1 unit is checked against the Official Journal
wording (B132, spec G D-G68, architecture.md DEC-23): "Without prejudice to
Article 3, only the Official Journal published in electronic form (hereinafter
'the electronic edition of the Official Journal') shall be authentic and shall
produce legal effects." (Article 1(2), printed page L 69/2).

**[ADD-84]** PEER. "LLM Evaluators Recognize and Favor Their Own
Generations", Panickssery, Bowman, Feng, Advances in Neural Information
Processing Systems 37 (NeurIPS 2024); the camera-ready PDF carries the
NeurIPS 2024 footer and no DOI (passes the bar by peer review).
NEEDS-CHECK 2026-10-08: the proceedings identifier (OpenReview id or
proceedings DOI) is to be confirmed before the thesis cites it. CORE.
Grounds: DEC-07's cross-family rule (OpenAI generator, independent
non-OpenAI judge) and spec F's judge selection: "By fine-tuning LLMs, we
discover a linear correlation between self-recognition capability and the
strength of self-preference bias; using controlled experiments, we show
that the causal explanation resists straightforward confounders" (abstract,
p. 1), and the authors' reading for model-judged benchmarks, "a model's
rating can be inflated simply because it is similar to the evaluator model"
(Section 5.1, p. 8); spec F HYPOTHESIS2 tests this on the project's data.
Identifier confirmed 2026-11-18 (the proceedings page, read that day): DOI
10.52202/079017-2197, URL
https://papers.nips.cc/paper_files/paper/2024/hash/7f1f0218e45f5414c79c0679633e47bc-Abstract-Conference.html
(title, the three authors and "Advances in Neural Information Processing
Systems 37 (NeurIPS 2024) Main Conference Track" as printed there); this
answers the NEEDS-CHECK of 2026-10-08.

**[ADD-85]** PEER. "Justice or Prejudice? Quantifying Biases in
LLM-as-a-Judge", Ye, Wang, Huang, Chen, Zhang, Moniz, Gao, Geyer, Huang,
Chen, Chawla, Zhang, The Thirteenth International Conference on Learning
Representations (ICLR 2025), proceedings PDF ("Published as a conference
paper at ICLR 2025"); ICLR issues no DOI; also arXiv 2410.02736 (passes the
bar by peer review). NEEDS-CHECK 2026-10-08: the OpenReview identifier is
to be confirmed; venue confirmed from the PDF. CORE. Grounds: the bias
taxonomy ("we identify 12 key potential biases", abstract, p. 1); the
capability-effect motivation of spec F HYPOTHESIS1, "weaker LLMs may exhibit greater
randomness in their judgments, which can undermine the reliability of
judging results" (Section 3, p. 7); and DEC-07, "a significant
self-enhancement bias among LLMs ... the importance of using separate
models for answer generation and evaluation" (Section 4.2, p. 9), with the
warning to "avoid assuming that the most advanced model will always be the
most reliable" (Section 4.2, p. 8), the reason spec F D-F1 selects the
judge by calibration.

**[ADD-86]** PEER. "A survey on LLM-as-a-judge", Gu, Jiang, Shi, Tan, Zhai,
Xu, Li, Shen, Ma, Liu, Wang, Zhang, Lin, Zhang, Ni, Gao, Wang, Guo, The
Innovation 7(6):101253, 2026 (published online 2026-01-09), DOI
10.1016/j.xinn.2025.101253 (open access, CC BY-NC-ND). VERIFIED
2026-10-08 (DOI and venue from the PDF). CORE. Grounds: the
calibrate-against-humans framing of spec F: "agreement with human judgments
... serves as the validation mechanism, quantifying whether LLM evaluations
align with expert annotations through metrics such as Cohen's κ, Spearman
correlation, and percentage agreement" (Results and Discussion, p. 14), and
"the best way to evaluate LLMs is human judgment" (Materials and Methods,
p. 7); and the coverage evidence behind the "to our knowledge" gap claim
(spec F Section 10): its legal-domain coverage lists specialised evaluators
and legal-reasoning benchmarks (Applications, "Law", pp. 21 and 22), no
calibration of a judge against domain specialists on requirements extracted
from a regulation.

**[ADD-87]** PEER. "LLM-as-a-Judge for Software Engineering: Literature
Review, Vision, and the Road Ahead", He, Shi, Zhuo, Treude, Sun, Du, Xing,
Lo, ACM Transactions on Software Engineering and Methodology 35(9), Article
266, September 2026, 30 pages, DOI 10.1145/3797276 (CC BY 4.0). VERIFIED
2026-10-08 (DOI and venue from the PDF). SUPPORTING. Grounds: the
related-work shelf and gap framing of spec F Section 10 from the software
engineering side: "LLM-as-a-Judge research in the SE community is still in
its early stages" (abstract, p. 266:1); the survey "covers four areas:
requirements engineering, coding assistance, software maintenance, and
quality assurance" (Section 4, p. 266:6), where the requirements
engineering studies judge requirements documents, user stories and system
specifications (Table 2, p. 266:6), a different task from grading
requirements extracted from a law against domain specialists.

**[ADD-88]** PEER. "A Coefficient of Agreement for Nominal Scales", Cohen,
Educational and Psychological Measurement 20(1):37-46, 1960, DOI
10.1177/001316446002000104 (SAGE version of record). VERIFIED 2026-10-08
(DOI and venue from the PDF's cover sheet). CORE. Grounds: the kappa
statistic for the categorical HLEG campaign (spec F D-F10's agreement
measures; ADD-86 names it among the validation metrics): "po = the
proportion of units in which the judges agreed", pc the proportion expected
by chance (p. 39), and kappa "is simply the proportion of chance-expected
disagreements which do not occur, or alternatively, it is the proportion of
agreement after chance agreement is removed from consideration" (p. 40),
with the upper limit 1 at perfect agreement (p. 41). The text layer is an
OCR; the Greek kappa reads "x" or "K" in the sidecar.

**[ADD-89]** PEER. "The Earth Mover's Distance as a Metric for Image
Retrieval", Rubner, Tomasi, Guibas, International Journal of Computer
Vision 40(2):99-121, 2000 (Kluwer; the publisher's typeset PDF prints no
DOI). NEEDS-CHECK 2026-10-08: the DOI is to be confirmed from the
publisher's page; venue, volume and pages confirmed from the PDF. CORE.
Grounds: the distribution metric of the rubric campaign (spec F D-F5, earth
mover's distance only for the ordinal rubric scores, with a permutation
null): "The transportation problem is to find the minimal cost that must be
paid to transform one distribution into the other" (Section 1, p. 100),
"the EMD measures the least amount of work needed to fill the holes with
earth" with "a unit of work" as "transporting a unit of earth by a unit of
ground distance" (Section 4, p. 104), and "When used to compare
distributions with the same overall mass, the EMD is a true metric"
(abstract, p. 99; proof in Appendix A, p. 120).

**[ADD-90]** STD. JCGM 100:2008, "Evaluation of measurement data: Guide to
the expression of uncertainty in measurement" (GUM 1995 with minor
corrections), Joint Committee for Guides in Metrology (BIPM, IEC, IFCC,
ILAC, ISO, IUPAC, IUPAP, OIML), first edition September 2008, published
free of charge on the BIPM website. A guide of the standards bodies'
joint committee, tagged STD as the closest tag (it is not a numbered ISO
standard; ISO/IEC Guide 98-3 is its ISO issue). VERIFIED 2026-10-08
(identifier and edition from the PDF). CORE. Grounds: the three-repeats
measurement protocol and the instrument framing of spec F (D-F4,
repeatability measured, never assumed): repeatability is the "closeness of
the agreement between the results of successive measurements of the same
measurand carried out under the same conditions of measurement" (B.2.15,
p. 35); random error is the "result of a measurement minus the mean that
would result from an infinite number of measurements of the same measurand
carried out under repeatability conditions" (B.2.21, p. 37) and systematic
error that mean "minus a true value of the measurand" (B.2.22, p. 37);
random effects "give rise to variations in repeated observations of the
measurand" (3.2.2, p. 5). The repeat spread of the judge is the
experimental standard deviation (4.2.2, p. 10, n minus 1).

**[ADD-91]** PRE. "Play Favorites: A Statistical Method to Measure
Self-Bias in LLM-as-a-Judge", Spiliopoulou, Fogliato, Burnsky, Soliman, Ma,
Horwood, Ballesteros (Amazon Web Services), arXiv 2508.06709v1 [cs.CL],
8 August 2025. VERIFIED 2026-10-08 as a preprint (arXiv identifier from
the PDF); no peer-reviewed version known. SUPPORTING; related work only,
never sole grounding (Jose's ruling 2026-09-16, refs/triage-judge-calibration/TRIAGE.md).
Grounds: the statistical measurement of self-bias and family bias with the
completions' quality held fixed by a third-party reference, related work
for DEC-07's cross-family rule and spec F HYPOTHESIS2: "These models also display
family-bias; systematically assigning higher ratings to outputs produced by
other models of the same family" (abstract, p. 1); family bias defined as
"a tendency to favor completions from models within the same family"
(Section 1, p. 2). The rule's grounding is ADD-84 and ADD-85.

**[ADD-92]** PEER. "Weighted Kappa: Nominal Scale Agreement with Provision for
Scaled Disagreement or Partial Credit", Cohen, Psychological Bulletin
70(4):213-220, October 1968 (the APA PsycNet PDF of the typeset article; no
DOI printed). NEEDS-CHECK 2026-10-08: the DOI 10.1037/h0026256 named by spec F
is to be confirmed from the publisher's page; author, title, venue, volume,
issue, pages and year confirmed from the PDF's first page. CORE. Grounds: the
quadratic-weighted kappa per rubric dimension, the paired ordinal agreement
measure between the instrument and the specialists, item by item (spec F
D-F10), and D-F21's note that it is kept as a supplementary analysis
conditional on equal spacing (the assumption Section 9 declares once for the
D-F10 measures): weighted kappa "provides for the incorporation of
ratio-scaled degrees of disagreement (or agreement) to each of the cells of
the k X k table of joint nominal scale assignments such that disagreements of
varying gravity (or agreements of varying degree) are weighted accordingly.
Although providing for partial credit, KW is fully chance corrected"
(abstract, p. 213); "The weights assigned are an integral part of how
agreement is defined" (p. 215); "K is the special case of KW where all
disagreements are given the same weight" (p. 218); and, with the
squared-distance weights and the categories scored by their index numbers
("the first category is scored 1, the second is scored 2, etc."), "r is found
identical to the KW above" (p. 218), the equal-step reading behind the
conditional. Fleiss and Cohen 1973 (refs/triage-judge-calibration/, verdict
pending) is the companion that relates the quadratic form to the intraclass
correlation. The text layer is an OCR; kappa reads "K" and weighted kappa "KW"
in the sidecar.

**[ADD-93]** PEER. "Answering the Call for a Standard Reliability Measure for
Coding Data", Hayes, Krippendorff, Communication Methods and Measures
1(1):77-89, 2007. The file is the authors' manuscript from the Annenberg
School ("Manuscript as submitted to and published in Communication Methods
and Measures 1,1: 77-89, 2007"), so quotes carry the manuscript's PDF pages;
no DOI printed. NEEDS-CHECK 2026-10-08: the DOI 10.1080/19312450709336664
named by the triage record is to be confirmed from the publisher's page;
authors, title, venue, volume, issue, pages and year from the manuscript's
first line. VERIFIED 2026-10-14 (B171 Task 6): DOI resolved on Crossref to
this article. CORE. Grounds: the alpha statistic of spec F D-F20 (the
between-instrument row) and D-F21 (one coefficient on one measurement level
for every agreement comparison) and of spec G Section 6 and D-G17 (the human
annotators): "we propose Krippendorff's alpha as the standard reliability
measure. It is general in that it can be used regardless of the number of
observers, levels of measurement, sample sizes, and presence or absence of
missing data" (abstract, manuscript p. 1); and the bootstrap reading D-G17
adopts, the share of draws below a reference value: "The probability, q, of
failing to achieve amin is displayed for five values of amin ... if this
research problem demands that reliability must not be below amin = 0.800,
our reliability data would suggest serious trouble" (manuscript p. 7).
PUBLISHED TEXT HELD 2026-11-08: Jose obtained the Taylor and Francis
version through the university; its cover page prints the DOI
10.1080/19312450709336664 and "Communication Methods and Measures, 1:1,
77-89". The thesis note now anchors to it (thesis refs/notes/ADD-93.md),
and the pages above are, in the journal, p. 77 (the abstract) and p. 87
(the bootstrap reading).

**[ADD-94]** PEER. "The Measurement of Observer Agreement for Categorical
Data", Landis, Koch, Biometrics 33(1):159-174, March 1977 (the JSTOR scan of
the journal pages; the cover sheet prints the stable URL
jstor.org/stable/2529310; no DOI printed). NEEDS-CHECK 2026-10-08: the DOI
10.2307/2529310 named by the triage record is to be confirmed from the
publisher's page; authors, title, venue, volume, issue, pages and year from
the cover sheet and the first page. VERIFIED 2026-10-14 (B171 Task 6): DOI
resolved on Crossref to this article. CORE. Grounds: the reading bands the
annotation code and the calibration report print with every kappa and alpha
(spec G Section 6 and D-G17, "the Landis and Koch band"; spec F D-F20 reads
the between-instrument alpha with no threshold): "the following labels will
be assigned to the corresponding ranges of kappa" (Section 3.2, p. 164),
Table 3 (p. 165: below 0.00 poor, 0.00 to 0.20 slight, 0.21 to 0.40 fair,
0.41 to 0.60 moderate, 0.61 to 0.80 substantial, 0.81 to 1.00 almost
perfect), and the authors' own standing for them: "Although these divisions
are clearly arbitrary, they do provide useful 'benchmarks' for the
discussion of the specific example in Table 1" (p. 165), the reason the
band is a label beside the interval and never a criterion. The text layer
is an OCR; Table 3's first rows are interleaved in the sidecar.

**[ADD-95]** PEER. "Reliability in Content Analysis: Some Common
Misconceptions and Recommendations", Krippendorff, Human Communication
Research 30(3):411-433, July 2004 (the publisher's typeset PDF; no DOI
printed). NEEDS-CHECK 2026-10-08: the DOI 10.1111/j.1468-2958.2004.tb00738.x
named by the triage record is to be confirmed from the publisher's page;
author, title, venue, volume, issue, pages and year from the first page.
CORE. Grounds: the two reference values in their peer-reviewed article
form, which spec F D-F20 reports beside the bootstrap interval as contextual
reference values, never acceptance criteria, and spec G Section 6 and D-G17
read kappa and alpha with (0.800 firm, 0.667 tentative): "it is customary to
require α ≥ .800. Where tentative conclusions are still acceptable, α ≥ .667
is the lowest conceivable limit" and "Except for perfect agreement, there
are no magical numbers, however ... one should consult confidence intervals"
(Recommendations, p. 429); and the measurement-level rule behind D-F20 and
D-F21's ordinal-primary ruling: "The coefficient chosen must not assume a
metric of an order higher than warranted by the data in hand (nominal <
ordinal < interval < ratio)" (Recommendations, p. 428).

**[ADD-96]** PEER. "The Equivalence of Weighted Kappa and the Intraclass
Correlation Coefficient as Measures of Reliability", Fleiss, Cohen,
Educational and Psychological Measurement 33(3):613-619, 1973, DOI
10.1177/001316447303300309 (SAGE version of record with its cover sheet).
VERIFIED 2026-10-08 (DOI, venue, volume, issue, pages and year from the
cover sheet and the first page). CORE. Grounds: the relation spec F D-F20
states for the quadratic-weighted kappa of D-F10, and the equal-spacing
assumption D-F20 and D-F21 declare once for the D-F10 measures: "This paper
establishes the equivalence of weighted kappa with the intraclass
correlation coefficient under general conditions" (p. 614); weighted kappa
"is interpretable (aside from a term which goes to zero as n becomes large)
as the intraclass correlation coefficient of reliability when systematic
variability between raters is included as a component of total variation"
(p. 617); "Thus the intraclass correlation coefficient is the special case
of weighted kappa when the categories are equally spaced points along one
dimension" (Comments, p. 618). The relation does not establish equal spacing
for the rubric, which is why the ordinal alpha is primary (D-F21) and the
D-F10 measures are supplementary. The text layer is an OCR; the weights and
formulas are garbled in the sidecar; the companion of ADD-92.

**[ADD-97]** PEER. "Commentary: A Dissenting View on So-Called Paradoxes of
Reliability Coefficients", Krippendorff, Communication Yearbook 36 (chapter
20):481-499, 2013, DOI 10.1080/23808985.2013.11679143 (the Taylor and
Francis PDF, whose cover page cites the yearbook under its later journal
name, Annals of the International Communication Association 36:1). VERIFIED
2026-10-08 (DOI, pages and year from the cover page; the running head prints
"COMMUNICATION YEARBOOK 36"). SUPPORTING. Grounds: the dissenting side of
the paradox debate, the rebuttal to ADD-101, cited when the thesis defends
alpha under the skewed alignment labels (spec F D-F20, D-F21): "I contend
that most of the authors' discoveries are the artifacts of being led astray
by strange, almost conspiratorial uses of language" (p. 481); the
resolution of the high-agreement-low-reliability paradox by the information
in the data, "inferences from high agreement coefficients to the
reliability of data or of measuring instruments is compromised by low
amounts of information in the data" (p. 485), the reason D-F20 prints the
label distributions and the cannot_decide rates beside every alpha; and on
AC1 (ADD-100): "Gwet's (2002) AC1, intended to overcome the paradox of 'high
agreement but low reliability,' has to be disqualified as well" (p. 490).

**[ADD-98]** PEER. "Can LLMs Replace Manual Annotation of Software
Engineering Artifacts?", Ahmed, Devanbu, Treude, Pradel, 2025 IEEE/ACM 22nd
International Conference on Mining Software Repositories (MSR 2025), pp.
526-538, DOI 10.1109/MSR66628.2025.00086 (the IEEE proceedings PDF).
VERIFIED 2026-10-08 (DOI, venue, pages and year from the first page). CORE.
Grounds: the empirical software engineering precedent for spec F D-F20's
between-instrument row, model-model Krippendorff's alpha beside human-model
and human-human: "we compute the inter-rater agreement metric
Krippendorff's α for each human-human, human-model, and model-model pair"
(Section III-A, p. 529); the training-corpus mechanism behind the first
pattern of D-F20 (models agree and miss the specialists), "Because of the
way models are trained, we can expect powerful models to tend to reflect
the 'majority opinion' they learn from the training corpus" (Section IV-A,
p. 530, where model-model alpha is 0.68 to 0.76 against human-model 0.24 to
0.40 and human-human 0.21 to 0.48); the predictor reading with its outlier,
"the mean model-model agreement of the top 3 models is positively
correlated with the mean human-model agreement, with a Spearman correlation
of 0.65 (p < 0.05) ... There is an outlier (high model-model agreement but
low human-model agreement) ... human-human agreement is also low (0.24)"
(Section IV-B, p. 532), which D-F20 adopts as a pattern that motivates
follow-up analyses and never as a mechanism; and the warning behind D-F20's
rule that the row selects nothing (D-F1): "replacing more than one human
can inflate inter-rater agreement because model-model agreements are much
higher" (Section V, p. 534).

**[ADD-99]** PEER. "Measuring Nominal Scale Agreement Among Many Raters",
Fleiss, Psychological Bulletin 76(5):378-382, 1971 (the APA PsycNet PDF of
the typeset article; no DOI printed). NEEDS-CHECK 2026-10-08: the DOI
10.1037/h0031619 named by the triage record is to be confirmed from the
publisher's page; author, title, venue, volume, issue, pages and year from
the journal header on the first page. SUPPORTING. Grounds: the many-raters
kappa, the alternative to alpha from Cohen's family that spec F D-F20 and
D-F21 do not take: "kappa is generalized to the case where each of a sample
of subjects is rated on a nominal scale by the same number of raters, but
where the raters rating one subject are not necessarily the same as those
rating another" (abstract, p. 378); a model that fails an item breaks "the
same number of raters", which alpha does not need; and the pairwise scope
of kappa and weighted kappa, "restricted to the case both where the number
of raters is two and where the same two raters rate each subject" (p. 378),
why ADD-88 and ADD-92 stay pairwise measures and the group values of D-F21
are alphas.

**[ADD-100]** PEER. "Computing inter-rater reliability and its variance in
the presence of high agreement", Gwet, British Journal of Mathematical and
Statistical Psychology 61:29-48, 2008, DOI 10.1348/000711006X126600 (the
Wiley version of record). VERIFIED 2026-10-08 (DOI, venue, volume, pages and
year from the first page). SUPPORTING. Grounds: the paradox-resistant
alternative the thesis names and gives its reason for not adopting (spec F
D-F20 and D-F21 keep Krippendorff's alpha; ADD-97 disqualifies AC1 as a
reliability coefficient): "these coefficients occasionally yield unexpected
results in situations known as the paradoxes of kappa. This paper explores
the origin of these limitations, and introduces an alternative and more
stable agreement coefficient referred to as the AC1 coefficient" (abstract,
p. 29); its scope is "inter-rater reliability estimation when the extent of
agreement between raters is high" (Concluding remarks, p. 47), the case the
alignment labels will present.

**[ADD-101]** PEER. "Assumptions behind Intercoder Reliability Indices",
Zhao, Liu, Deng, Communication Yearbook 36 (chapter 19):419-480, 2013, DOI
10.1080/23808985.2013.11679142 (the Taylor and Francis PDF, whose cover
page cites the yearbook under its later journal name, Annals of the
International Communication Association 36:1). VERIFIED 2026-10-08 (DOI,
pages and year from the cover page; the running head prints "COMMUNICATION
YEARBOOK 36"). SUPPORTING. Grounds: the published critique of alpha the
thesis answers when it defends the coefficient under skewed labels (spec F
D-F20, D-F21), with ADD-97 as the rebuttal: 22 indices analysed, "Most of
the assumptions are unexamined in the literature, and yet these assumptions
have implications for assessments of reliability that need to be
understood, and that result in paradoxes and abnormalities. This chapter
discusses 13 paradoxes and nine abnormalities to illustrate the 24
assumptions. To facilitate understanding, the analysis focuses on
categorical scales with two coders" (abstract, p. 419), 13 of the 24
attributed to alpha ("The 13 Krippendorff Assumptions", p. 451); and the
authors' claim of scope, "these boundaries also apply to more categories
and more coders" (p. 451), why the critique cannot be set aside for a
many-rater row. The Greek letters of the indices are dropped by the text
layer.

**[ADD-102]** PEER. "Measuring inter-rater reliability for nominal data:
which coefficients and confidence intervals are appropriate?", Zapf,
Castell, Morawietz, Karch, BMC Medical Research Methodology 16:93, pp. 1-10,
2016, DOI 10.1186/s12874-016-0200-9 (open access, CC BY; the printed title
joins its halves with a dash). VERIFIED 2026-10-08 (DOI, venue, article
number and year from the first page). SUPPORTING. Grounds: which
coefficient and which interval for nominal data, the bootstrap interval the
dashboard computes for alpha (spec G D-G17, spec F D-F20) and the choice of
alpha where ratings are missing or ordinal (D-F20, D-F21): "Fleiss' K and
Krippendorff's alpha with bootstrap confidence intervals are equally
suitable for the analysis of reliability of complete nominal data. The
asymptotic confidence interval for Fleiss' K should not be used. In the
case of missing data or data or higher than nominal order, Krippendorff's
alpha is recommended" (abstract, p. 1); the open question it addresses,
"there is a lack of evidence which reliability measure performs best under
different circumstances (with respect to missing data, prevalence
distribution and number of raters or categories)" (Background, p. 2). A
methods paper from a medical statistics venue, cited for the simulation
evidence on the coefficients, never for a clinical claim.
WITHDRAWN 2026-10-12 (Jose, asked whether to keep it as the statistics a field cites: "if this is clinical we dont use it"; thesis research/2026-10-12-records-questions.md and paper/design_decisions.md, the entry of 2026-10-12): BMC Medical Research Methodology is a medical-statistics venue, and sources come from empirical software engineering and LLM evaluation, never clinical literature (thesis CLAUDE.md, References). The entry's text is kept so the records that cite ADD-102 by id stay auditable. What still grounds each claim it supported is in thesis research/2026-10-08-evaluation-grounding.md, the entries of 2026-10-12 beside AGREEMENT-9, AGREEMENT-10 and CALIBRATION-16: ADD-93 (Hayes and Krippendorff 2007) for a bootstrap interval of alpha; no registered source for resampling whole units or for the 1,000 draws. Do not cite.

**[ADD-103]** PEER. "Likert scales, levels of measurement and the 'laws' of
statistics", Norman, Advances in Health Sciences Education 15:625-632,
2010, DOI 10.1007/s10459-010-9222-y (the Springer version of record,
"Methodologist's Corner"). VERIFIED 2026-10-08 (DOI, venue, volume, pages
and year from the first page). SUPPORTING. Grounds: one side of the Likert
level-of-measurement debate, the side spec F D-F20 and D-F21 do not take as
primary but keep as the supplementary analyses conditional on equal
spacing (ruling 2 of research/2026-09-24-between-model-agreement.md Section
6): "many studies, dating back to the 1930s consistently show that
parametric statistics are robust with respect to violations of these
assumptions" (abstract, p. 625); "Parametric statistics can be used with
Likert data, with small sample sizes, with unequal variances, and with
non-normal distributions" (Summary, p. 631). A methods column from a health
education venue, cited for the robustness argument, never for a clinical
claim.
WITHDRAWN 2026-10-12 (Jose, asked whether his ADD-102 answer, "if this is clinical we dont use it", puts this source out too: "Out, same rule (Recommended)"; thesis research/2026-10-12-records-questions.md): Advances in Health Sciences Education is a health-education venue, and sources come from empirical software engineering and LLM evaluation, never clinical literature (thesis CLAUDE.md, References). The entry's text is kept so the records that cite ADD-103 by id stay auditable. The supplementary analyses it was cited for (the mean score delta and the interval alpha, conditional on equal spacing) have no registered source for the robustness argument; they rest on spec F's declaration of the equal-spacing assumption (thesis research/2026-10-08-evaluation-grounding.md, the entry of 2026-10-12 beside CALIBRATION-11). Do not cite.

**[ADD-104]** PEER. "Likert scales: how to (ab)use them?", Jamieson, Medical
Education 38(12):1217-1218, 2004, DOI 10.1111/j.1365-2929.2004.02012.x. The
file is the AUTHOR COPY from the University of Glasgow Enlighten repository
(eprints.gla.ac.uk/59552; its cover sheet prints the citation and the DOI
and warns that the version may differ from the published one), so quotes
carry the manuscript's pages. VERIFIED 2026-10-08 as to the citation
(from the repository cover sheet); the journal's typeset pages are not
held, confirm any quote against them before the thesis cites it.
SUPPORTING. Grounds: the other side of the Likert debate, the side spec F
D-F20 and D-F21 take for the primary agreement claim (ordinal alpha
primary, the five rubric categories establish an order and not equal
spacing): "the response categories have a rank order, but the intervals
between values cannot be presumed equal" (manuscript p. 1); "the average
of 'fair' and 'good' is not 'fair-and-a-half', and this is true even when
one assigns integers to represent 'fair' and 'good'!" (manuscript p. 3,
after Kuzon, Urbanchek and McCabe 1996). A commentary from a medical
education venue, cited for the measurement-level argument, never for a
clinical claim.
WITHDRAWN 2026-10-12 (Jose, asked whether his ADD-102 answer, "if this is clinical we dont use it", puts this source out too: "Out, same rule (Recommended)"; thesis research/2026-10-12-records-questions.md): Medical Education is a medical-education venue, and sources come from empirical software engineering and LLM evaluation, never clinical literature (thesis CLAUDE.md, References). The entry's text is kept so the records that cite ADD-104 by id stay auditable. The ordinal choice of spec F D-F20 and D-F21 rests on ADD-95 (Krippendorff 2004, p. 428: the coefficient "must not assume a metric of an order higher than warranted by the data in hand"), with ADD-106 for the ordinal difference function and ADD-105 for alpha's ordinal variant in a software engineering venue (thesis research/2026-10-08-evaluation-grounding.md, the entry of 2026-10-12 beside CALIBRATION-11). Do not cite.

**[ADD-105]** PEER. "Reliability in software engineering qualitative
research through Inter-Coder Agreement", González-Prieto, Perez, Diaz,
López-Fernández, The Journal of Systems and Software 202 (2023) 111707, DOI
10.1016/j.jss.2023.111707 (the Elsevier version of record, pages 1 to 18
within the article; the author line prints "Perez" and "Diaz" without
accents). VERIFIED 2026-10-08 (DOI, venue, volume, article number and year
from the first page). SUPPORTING. Grounds: the software engineering guide to
alpha, the reference values and the standing of the bands in an empirical
software engineering venue (spec F D-F20, spec G Section 6): "A common
rule-of-thumb in the literature (Krippendorff, 2018) is that α ≥ 0.667 is
the minimal threshold required to draw conclusions from the data. For α ≥
0.80, we can consider that there exists statistical evidence of reliability
in the evaluations. Apart from these considerations, there are doubts in
the community that more partitioned interpretations, such as the one of
Landis & Koch of Table 4, are valid in this context" (Section 3.1, p. 7);
and the field's practice the calibration report improves on (D-F21's
reading order): "In most of the 49 primary studies analyzed, Krippendorff's
α or Cohen's κ coefficients were used, but in a very shallow way with a
mere mention to the final value of the statistics without any further
analysis of the underlying causes" (Section 1, p. 2).

**[ADD-106]** PRE. "Computing Krippendorff's Alpha-Reliability",
Krippendorff, University of Pennsylvania, Annenberg School for
Communication, departmental paper dated 2011.1.25 (literature updated
2013.9.13), 10 pages; no DOI. A University of Pennsylvania departmental
paper, not peer reviewed; supports the computation the dashboard's code
follows, never sole grounding; cite ADD-93 for the statistic. VERIFIED
2026-10-08 as a departmental paper (author, title and dates from the first
page). SUPPORTING. Grounds: the computation tere4ai-dashboard's
coefficients code follows and the two rules spec F D-F20 takes from it:
alpha "evaluates reliability one variable at a time" (p. 1), so alpha runs
per rubric dimension and never pooled across dimensions; and the
frequency-dependent ordinal difference function, "Values have the meaning
of ranks and differences between ranks depend on how many ranks they are
apart from each other" (Ordinal metric differences, p. 6), the primary
metric for the rubric scores, not a fixed step. The text layer renders the
alpha glyph as "D" and garbles the formulas.

**[ADD-107]** PEER. *Software Engineering*, Sommerville, 10th edition,
Pearson, 2016, ISBN 978-0-13-394303-0 (textbook; tagged as the register
tags books, ADD-46; its standing under the motivation-grade bar is the
textbook's citation count, not measured here: [VERIFY] before the thesis
cites it). Full text NOT HELD: no PDF, staged by edition and ISBN in
refs/triage-textbooks/TRIAGE.md, so no gate note exists; quote nothing
until a text copy is in hand. NEEDS-CHECK 2026-10-08 (edition, year and
ISBN from the staging record, not read from the book). SUPPORTING. Grounds:
the contrary reading paper/design_decisions.md (2026-10-01) names: the
textbook's three-way split of requirements into functional, non-functional
and organisational, organisational being a sub-type of non-functional,
which ISO/IEC/IEEE 29148:2018's requirement types (ADD-54: functional,
quality and process as peers; Glinz, ADD-56; SWEBOK, ADD-57) replaced in the
design. Cited for what the textbook says, never for the design's own
classification. Staged and approved by Jose on 2026-10-08 ("f6 yes").

**[ADD-108]** PEER. "The Probabilistic Relevance Framework: BM25 and
Beyond", Robertson, Zaragoza, Foundations and Trends in Information
Retrieval 3(4):333-389, 2009, DOI 10.1561/1500000019 (the publisher-typeset
text as posted on the first author's staff page at City, University of
London, staff.city.ac.uk/~sbrp622/papers/foundations_bm25_review.pdf; the
publisher's page is paywalled and was not used). VERIFIED 2026-10-08 (DOI,
venue, volume, issue, pages and year from the first page). CORE. Grounds:
the ranking function spec G D-G73 (3) names for the evidence step, Okapi
BM25 with its saturation parameter k1 and length normalisation b: "This is
the classic BM25 term-weighting and document-scoring function. As with all
term-document weights defined in this survey, the full document score is
obtained by summing these term-weights over the (original or expanded) set
of query terms" (Section 3.4, after Equation (3.15), p. 360); and the usual
ranges of k1 and b within which Lucene's defaults (ADD-110) sit, the reason
the thesis adopts the defaults without tuning them on the repository: "the
model provides no guidance on how these should be set ... A significant
number of such experiments have been done, and suggest that in general
values such as 0.5 < b < 0.8 and 1.2 < k1 < 2 are reasonably good in many
circumstances. However, there is also evidence that optimal values do
depend on other factors" (Section 3.5, pp. 360 to 361); "A common
combination would be b = 0.5 and k1 = 2. (However, many experiments suggest
a somewhat lower value of k1 and a somewhat higher value of b.)" (Section
3.5.1, p. 361). The survey's list of open-source implementations (Section
3.9, p. 369: "Lucene [29] does not implement BM25") predates Lucene's
BM25Similarity, so Lucene's defaults are cited to ADD-110, never to this
survey. The text layer garbles the formulas, so the notes quote prose only.
Staged and approved by Jose on 2026-10-08 ("f6 yes").

**[ADD-109]** PEER. "An algorithm for suffix stripping", Porter, Program
14(3):130-137, July 1980, DOI 10.1108/eb046814. The file is the author's
plain-text reprint from his own site (tartarus.org/martin/PorterStemmer/
def.txt, "A few typos have been corrected"), with no page numbers; the
journal's typeset pages are not held, so quotes carry section headings
only. VERIFIED 2026-10-08 as to venue, volume, issue, pages and year (from
the reprint's header); NEEDS-CHECK for the DOI, which the reprint does not
print and which is to be confirmed from the publisher's page. CORE.
Grounds: the stemmer of spec G D-G73 (3), applied to passages and queries
alike (ruling S8; plan R1 checked the porter-stemmer package against
Porter's own vocabulary with no mismatch): "Removing suffixes by automatic
means is an operation which is especially useful in the field of
information retrieval" (Section 1); the algorithm is specified in full,
"it is simple enough to be described in full as an algorithm in this
paper" (Section 1), which is why Lucene's PorterStemFilter (ADD-110) and
the dashboard's package compute the same stems; and the order of its
effect, "the suffix stripping process reduced the size of the vocabulary
by about one third" (Section 2, on a vocabulary of 10,000 words). Staged
and approved by Jose on 2026-10-08 ("f6 yes").

**[ADD-110]** PROJ. Apache Lucene 10.5.2 documentation: the class pages of
BM25Similarity (lucene.apache.org/core/10_5_2/core/org/apache/lucene/
search/similarities/BM25Similarity.html) and EnglishAnalyzer
(lucene.apache.org/core/10_5_2/analysis/common/org/apache/lucene/
analysis/en/EnglishAnalyzer.html), with EnglishAnalyzer.java at the
release tag releases/lucene/10.5.2 on github.com/apache/lucene for the
stop words the page names but does not list; fetched 2026-10-08 (the
current release that day; no plan or code of the dashboard names a
release, since the dashboard reimplements the defaults and does not run
Lucene), text copies in refs/ADD-110_LuceneDocs.txt. A project's
documentation, not a motivation-grade source: never sole grounding; it
fixes what Lucene's defaults are, not that they are good (BM25 is cited to
ADD-108, the stemmer to ADD-109). VERIFIED 2026-10-08 (release and URLs
from the pages). SUPPORTING. Grounds: the values spec G D-G73 (3) adopts as
"Lucene's defaults" (ruling S9): "BM25 with these default values: k1 = 1.2
b = 0.75 discountOverlaps = true" (BM25Similarity(), Constructor Summary);
the inverse document frequency form D-G73 writes as ln(1 + (N - n + 0.5) /
(n + 0.5)): "Implemented as log(1 + (docCount - docFreq + 0.5)/(docFreq +
0.5))" (idf, Method Summary); Lucene's own attribution, "BM25 Similarity.
Introduced in Stephen E. Robertson, Steve Walker, Susan Jones, Micheline
Hancock-Beaulieu, and Mike Gatford. Okapi at TREC-3" (class description);
the order of the English analysis the dashboard follows (ruling S8, plan
R2): "StandardTokenizer filtered with EnglishPossessiveFilter,
LowerCaseFilter, StopFilter, SetKeywordMarkerFilter if a stem exclusion set
is provided and PorterStemFilter" (createComponents, Returns); and the 33
words of the default English stop set, listed in the source's static
initialiser of ENGLISH_STOP_WORDS_SET ("a", "an", "and", "are", "as", "at",
"be", "but", "by", "for", "if", "in", "into", "is", "it", "no", "not", "of",
"on", "or", "such", "that", "the", "their", "then", "there", "these",
"they", "this", "to", "was", "will", "with"). Staged and approved by Jose
on 2026-10-08 ("f6 yes").

**[ADD-111]** PEER. "Passage Retrieval Revisited", Kaszkiel, Zobel, Proc.
20th Annual International ACM SIGIR Conference on Research and Development
in Information Retrieval (SIGIR 1997), Philadelphia, ACM, pp. 178-185, 1997,
DOI 10.1145/258525.258561 (the copy Jose downloaded on 2026-10-08, the ACM
Digital Library being paywalled; a scan of the printed pages with an OCR
text layer, refs/ADD-111_PassageRetrievalRevisited.pdf). VERIFIED
2026-10-08 (title, authors, venue and year from the first page; the paper
does not print the DOI, which Crossref's record matches to the title,
authors, proceedings and pages 178-185). CORE. Grounds: the fixed-length
passages of spec G D-G73 (2) and their size (ruling S5): a passage as "a
contiguous block of text in the original document" (Section 1, p. 178);
"For fixed-length passages, having around 150 to 350 words per passage
provided the best overall performance" (Section 4, p. 181), the range whose
upper end the 500 estimated tokens of S5 hold; "That is, semantic
information does not appear to add value to ranking via passages" (Section
5, p. 181); "fixed-length arbitrary passages have proved robust, working at
least reasonably well in every experiment" (Section 5, p. 182); and
"Starting a passage at every sentence has not worked well, probably because
of variation in sentence length" (Section 6, p. 183). The sizes were
measured on TREC's English news and government text with a cosine measure,
not on repositories, and the paper's best passages overlap heavily (Table 4,
p. 184) where D-G73 (2) ranks disjoint ones; the thesis states both. The
OCR text layer misreads many words ("beet" for "best", "freed-length" for
"fixed-length"), so the anchored quotes are the stretches it renders as
printed; the quotes above are as printed. Staged and approved by Jose on
2026-10-08 ("f6 yes").

**[ADD-112]** PEER. "On the Foundations of Noise-free Selective
Classification", El-Yaniv, Wiener, Journal of Machine Learning Research 11
(2010) 1605-1641, https://jmlr.org/papers/v11/el-yaniv10a.html (no DOI
printed; the ACM Digital Library record is 10.5555/1756006.1859904; 162
citations on OpenAlex, 2026-10-11, the count split over two records; passes
the bar by peer review). The published PDF from the journal's site,
refs/ADD-112_SelectiveClassification.pdf. VERIFIED 2026-10-11 (title,
authors, journal, volume, year and pages from the first page). SUPPORTING.
Grounds, for two of the four runtime judge shares of spec G D-G84 (4): a
selective classifier either outputs "reject" or its classifier's label
(Section 2, equation (1), p. 1606); "The coverage of a selective classifier
( f , g) is the mean value of the selection function g(X) taken over the
underlying distribution P" (Definition 1, p. 1606), read as the share
delivered; and the risk of a selective classifier is "the average loss on
the accepted samples" (Definition 2, p. 1607), read as one minus the
accuracy among delivered answers under the 0-1 loss. An answer the judge
withholds is read as the paper's "reject"; that reading is the thesis's.
The other two shares, wrong answers caught and right answers blocked, are
not defined by the paper and are the thesis's own. The paper defines
population quantities for a noise-free classifier with a reject option and
says nothing about language model answers or a judge. Staged in thesis
refs/triage-b150-statistics/ and approved by Jose on 2026-10-11 ("Register
the three held (Recommended)", B150 Q7).

**[ADD-113]** PEER. "Enabling Large Language Models to Generate Text with
Citations", Gao, Yen, Yu, Chen, Proceedings of the 2023 Conference on
Empirical Methods in Natural Language Processing (EMNLP 2023), pp.
6465-6488, DOI 10.18653/v1/2023.emnlp-main.398 (164 citations on Crossref,
190 on OpenAlex, 2026-10-11; passes the bar by peer review). The published
PDF from the ACL Anthology, refs/ADD-113_ALCE.pdf. VERIFIED 2026-10-11
(title, authors, proceedings and pages from the first page; the DOI is the
ACL Anthology's record, since the PDF does not print it). SUPPORTING.
Grounds, in part: judging a question or retrieval case by its citations
(spec G D-G84 (1)): "We evaluate citation qualities using two metrics: (1)
citation recall, which determines if the output is entirely supported by
cited passages, and (2) citation precision, which identifies any
irrelevant citations." (Section 3.3, p. 6468). ALCE checks with a natural
language inference model that the cited passages entail the answer, and
reports correctness separately; it does not match citations to reference
passages a person wrote, so the thesis's match of cited node ids to the
answer key is its own step. Staged in thesis refs/triage-b150-statistics/
and approved by Jose on 2026-10-11 ("Register the three held
(Recommended)", B150 Q7).

**[ADD-114]** PEER. "Accounting for Variance in Machine Learning
Benchmarks", Bouthillier, Delaunay, Bronzi, Trofimov, Nichyporuk, Szeto,
Sepah, Raff, Madan, Voleti, Ebrahimi Kahou, Michalski, Serdyuk, Arbel, Pal,
Varoquaux, Vincent, Proceedings of Machine Learning and Systems 3 (MLSys
2021),
https://proceedings.mlsys.org/paper_files/paper/2021/hash/0184b0cd3cfb185989f858a1d9f5c1eb-Abstract.html
(no DOI exists for the proceedings record; arXiv 2103.03098 is the
preprint, never cited; 40 citations on OpenAlex for the arXiv record,
2026-10-11, the published record's count not found; passes the bar by peer
review). The published PDF from the MLSys proceedings,
refs/ADD-114_VarianceBenchmarks.pdf, which prints no page numbers (pages
cited by PDF page). VERIFIED 2026-10-11 (title, authors and "Proceedings of
the 4th MLSys Conference, San Jose, CA, USA, 2021" from the first page).
SUPPORTING. Grounds, in part: the pilot run's rule of spec G D-G84 (5): the
uncertainty of an average over k runs "is represented by the standard
error" σ over the square root of k (Section 3.1, PDF p. 5), and
randomizing sources of variation "helps decreasing the standard error of
the average performance estimation, enhancing precision of benchmarks"
(Section 1, PDF p. 2). The rule that picks the number of repetitions from
the pilot run's standard deviation for a half-width of 2 percentage points,
at most 11, is the thesis's. Staged in thesis refs/triage-b150-statistics/
and approved by Jose on 2026-10-11 ("Register the three held
(Recommended)", B150 Q7).

**[ADD-115]** PEER. "Equivalence Testing for Psychological Research: A
Tutorial", Lakens, Scheel, Isager, Advances in Methods and Practices in
Psychological Science 1(2):259-269, 2018, DOI 10.1177/2515245918770963 (1302
citations on Crossref, 1577 on OpenAlex, 2026-10-12; passes the bar by peer
review and by citations). The SAGE version of record,
refs/ADD-115_LakensEquivalenceTutorial.pdf. VERIFIED 2026-10-12 (title,
authors, journal, volume, pages and DOI from the first page). SUPPORTING.
Grounds, in part: the three outcomes card B153 Q1 weighs for reading a
hypothesis from an interval: a result neither different from zero nor
statistically equivalent means "there is insufficient data to draw
conclusions" (p. 260), read as undecided; and "Relying on a benchmark is the
weakest possible justification of a SESOI and should be avoided." (p. 262),
which bears on Q1's alternative of a margin per measure. The paper's tests
are two one-sided tests on effect sizes in psychology; reading one bootstrap
interval of a difference between instruments' figures this way is the
thesis's step, and which reading is used is Jose's decision, not decided.
Staged in thesis refs/triage-b153-hypotheses/ and approved by Jose on
2026-10-12 ("Register all sixteen (Recommended)", card B153).

**[ADD-116]** PEER. "Using Bayes to get the most out of non-significant
results", Dienes, Frontiers in Psychology 5:781, 2014, DOI
10.3389/fpsyg.2014.00781 (1555 citations on Crossref, 2042 on OpenAlex,
2026-10-12; passes the bar by peer review and by citations). The Frontiers
version of record, refs/ADD-116_DienesBayesNonsignificant.pdf. VERIFIED
2026-10-12 (title, author, journal, article number and DOI from the first
page). SUPPORTING. Grounds, in part: the "against" side of the interval
reading card B153 Q1 weighs: if the upper limit of the interval is below the
minimal interesting value, "decide against a theory postulating a positive
difference (reject a directional theory);" (Figure 2 caption, item (iii), p.
3). Taking zero as the minimal interesting value for a contrast between
instruments is the thesis's step. Staged in thesis
refs/triage-b153-hypotheses/ and approved by Jose on 2026-10-12 ("Register
all sixteen (Recommended)", card B153).

**[ADD-117]** PEER. "When to adjust alpha during multiple testing: a
consideration of disjunction, conjunction, and individual testing", Rubin,
Synthese 199:10969-11000, 2021, DOI 10.1007/s11229-021-03276-4 (328
citations on Crossref, 375 on OpenAlex, 2026-10-12; passes the bar by peer
review). The file is the AUTHOR MANUSCRIPT on arXiv (2107.02947),
refs/ADD-117_RubinAlphaAdjustment_authorcopy.pdf, whose first page prints
the Synthese citation and DOI; the version of record is not open and not
held, so quotes carry the manuscript's pages, and the abstract's quotes were
also checked on the publisher's page, where the abstract sits on the
article's first page, Synthese p. 10969. VERIFIED 2026-10-12 as to the
citation (from the manuscript's first page); confirm a full-text passage
against the Synthese pages before the thesis cites it by page. SUPPORTING.
Grounds: the distinction card B153 Q1, Q3, Q5 and Q7 rest on: "Alpha
adjustment is also inappropriate in the case of individual testing", "Alpha
adjustment is inappropriate in the case of conjunction testing" and "alpha
adjustment is only appropriate in the case of disjunction testing"
(abstract, manuscript p. 1, Synthese p. 10969), with the reasoning at
manuscript pp. 6 to 8, 16 and 17 ("To summarize, researchers only need to
adjust their alpha level when they undertake disjunction testing of a joint
null hypothesis.", manuscript p. 17). Reading HYPOTHESIS1 to HYPOTHESIS3 as
individual tests and a joined reading as a conjunction is the thesis's step,
and whether to correct is Jose's decision, not decided. The paper's examples
include clinical science; it is cited for the logic of the tests only.
Staged in thesis refs/triage-b153-hypotheses/ and approved by Jose on
2026-10-12 ("Register all sixteen (Recommended)", card B153).

**[ADD-118]** PEER. "Statistical Comparisons of Classifiers over Multiple
Data Sets", Demšar, Journal of Machine Learning Research 7 (2006) 1-30,
https://www.jmlr.org/papers/v7/demsar06a.html (no DOI; 11099 citations on
OpenAlex for the main record, 2026-10-12, a second record holding 1071;
passes the bar by peer review and by citations). The published PDF from the
journal's site, refs/ADD-118_DemsarStatisticalComparisons.pdf. VERIFIED
2026-10-12 (title, author, journal, volume, year and pages from the first
page). SUPPORTING. Grounds, in part: card B153 Q5, comparing one instrument
named before the data with each other instrument as with a control: "the
power of the post-hoc test is much greater when all classifiers are compared
only to a control" (Section 3.2.2, p. 12); and Q7, not averaging results
across variables or campaigns: "it is debatable whether error rates in
different domains are commensurable" (Section 3.1.1, p. 5, quoting Webb
2000). The paper's rank tests over data sets are not proposed; the control
design is borrowed for contrasts of agreement figures. Staged in thesis
refs/triage-b153-hypotheses/ and approved by Jose on 2026-10-12 ("Register
all sixteen (Recommended)", card B153).

**[ADD-119]** PEER. "Replicability Analysis for Natural Language Processing:
Testing Significance with Multiple Datasets", Dror, Baumer, Bogomolov,
Reichart, Transactions of the Association for Computational Linguistics
5:471-486, 2017, https://aclanthology.org/Q17-1033, DOI 10.1162/tacl_a_00074
(23 citations on Crossref, 64 on OpenAlex, 2026-10-12; passes the bar by
peer review). Not the same paper as ADD-73 (Dror, Baumer, Shlomov, Reichart
2018). The version of record from the ACL Anthology,
refs/ADD-119_DrorReplicabilityNLP.pdf. VERIFIED 2026-10-12 (title, authors,
journal, volume, pages and year from the first page). SUPPORTING. Grounds,
in part: card B153 Q7, how readings on several variables or campaigns
combine: "This demonstrates that the naive method of counting the datasets
for which significance was reached at the nominal level is error-prone."
(Section 3, p. 475), and the paper reports the set where the effect holds
("the rejection list returned by the Holm procedure", p. 478). Printing E3
and E5 side by side rather than pooled is the thesis's step; the Holm
procedure is not proposed. Staged in thesis refs/triage-b153-hypotheses/ and
approved by Jose on 2026-10-12 ("Register all sixteen (Recommended)", card
B153).

**[ADD-120]** PEER. "Using the bootstrap to quantify the authority of an
empirical ranking", Hall, Miller, The Annals of Statistics 37(6B):3929-3959,
2009, DOI 10.1214/09-AOS699 (30 citations on Crossref, 32 on OpenAlex,
2026-10-12; passes the bar by peer review). The file is the IMS ELECTRONIC
REPRINT (arXiv 0911.3749),
refs/ADD-120_HallMillerBootstrapRanking_reprint.pdf, which states that it
"differs from the original in pagination and typographic detail"; quotes
carry the reprint's pages, and only the abstract's page is a journal page
(p. 3929). VERIFIED 2026-10-12 (title, authors, journal, volume, pages and
DOI from the reprint's first page). SUPPORTING. Grounds, in part: card B153
Q5 drops the option of reading the share of resamples in which one
instrument ranks first, since the standard n-out-of-n bootstrap "estimator
of the distribution of an empirical rank may not converge in the usual
sense" (abstract, journal p. 3929, reprint p. 1). The m-out-of-n bootstrap
the paper shows consistent under its conditions (Section 3.3, reprint p. 10)
is not proposed. Staged in thesis refs/triage-b153-hypotheses/ and approved
by Jose on 2026-10-12 ("Register all sixteen (Recommended)", card B153).

**[ADD-121]** PEER. "Inference for Ranks with Applications to Mobility
across Neighbourhoods and Academic Achievement across Countries", Mogstad,
Romano, Shaikh, Wilhelm, Review of Economic Studies 91(1):476-518, 2024, DOI
10.1093/restud/rdad006 (36 citations on Crossref, 58 on OpenAlex,
2026-10-12; passes the bar by peer review). The file is the ACCEPTED
MANUSCRIPT from UCL Discovery (eprint 10142590),
refs/ADD-121_MogstadInferenceRanks_authorcopy.pdf; the Oxford University
Press version of record is not open and not held, so quotes carry the
manuscript's pages. VERIFIED 2026-10-12 as to the citation (from the UCL
Discovery record, as staged; the manuscript prints title and authors only);
confirm a passage against the journal's pages before the thesis cites it by
page. SUPPORTING. Grounds: an alternative card B153 Q5 lists, not decided: a
"confidence set for the τ -best populations" (manuscript p. 2), built by
methods "that do not break down when some (or even all) measures θj are
(close to) equal" (p. 9), with "no requirement that the estimators" are
independent (p. 11). Applying it to instruments' agreement figures would be
the thesis's step; the report does not have the procedure. Staged in thesis
refs/triage-b153-hypotheses/ and approved by Jose on 2026-10-12 ("Register
all sixteen (Recommended)", card B153).

**[ADD-122]** PEER. "JuStRank: Benchmarking LLM Judges for System Ranking",
Gera, Boni, Perlitz, Bar-Haim, Eden, Yehudai, Proceedings of the 63rd Annual
Meeting of the ACL (Volume 1: Long Papers), 2025, pp. 682-712, DOI
10.18653/v1/2025.acl-long.34 (2 citations on Crossref and on OpenAlex,
2026-10-12; passes the bar by peer review). The version of record from the
ACL Anthology, refs/ADD-122_JuStRank.pdf. VERIFIED 2026-10-12 (title,
authors, proceedings and pages from the first page). SUPPORTING. Grounds, in
part: card B153 Q3, how "improves with capability tier" is read: "JuStRank
demonstrates that judge ranking abilities are not directly tied to LLM size
or overall quality" (Conclusion, p. 690), and the unit compared is the model
with its setting: "For every judge model, only the best-performing
realization and aggregation method is shown." (Table 1 caption, p. 685). The
size statement is read from a leaderboard, not from a test of a trend.
Staged in thesis refs/triage-b153-hypotheses/ and approved by Jose on
2026-10-12 ("Register all sixteen (Recommended)", card B153).

**[ADD-123]** PEER. "Judging the Judges: Evaluating Alignment and
Vulnerabilities in LLMs-as-Judges", Thakur, Choudhary, Ramayapally,
Vaidyanathan, Hupkes, Proceedings of the Fourth Workshop on Generation,
Evaluation and Metrics (GEM 2025), pp. 404-430,
https://aclanthology.org/2025.gem-1.33 (a peer reviewed workshop paper; no
DOI found for the published version; 7 citations on OpenAlex for the arXiv
record 2406.12624, 2026-10-12; passes the bar by peer review). The version
of record from the ACL Anthology, refs/ADD-123_JudgingTheJudges.pdf.
VERIFIED 2026-10-12 (title, authors, proceedings and pages from the first
page). SUPPORTING. Grounds, in part: card B153 Q3: judge studies read the
size order from a ranking of point values, "We find that only the best (and
largest) models show reasonable alignment with humans, though they still
differ" (abstract, p. 404), not from a test; and "We find that smaller
models are more likely to judge positively when in doubt" (Conclusion, p.
411). The rule for testing a trend across tiers is Jose's decision, not
decided. Staged in thesis refs/triage-b153-hypotheses/ and approved by Jose
on 2026-10-12 ("Register all sixteen (Recommended)", card B153).

**[ADD-124]** PEER. "On the Effectiveness of LLM-as-a-judge for Code
Generation and Summarization", Crupi, Tufano, Velasco, Mastropaolo,
Poshyvanyk, Bavota, IEEE Transactions on Software Engineering
51(8):2329-2345, 2025, DOI 10.1109/TSE.2025.3586082 (34 citations on
Crossref, 25 on OpenAlex, 2026-10-12; passes the bar by peer review). The
file is the AUTHOR MANUSCRIPT from NSF PAR (par.nsf.gov/biblio/10647934),
refs/ADD-124_CrupiLLMJudgeCode_authorcopy.pdf, in the IEEE template with the
arXiv stamp 2507.16587v1; the IEEE version of record is not open and not
held, so quotes carry the manuscript's pages. VERIFIED 2026-10-12 as to the
citation (DOI from Crossref and the NSF PAR record; the manuscript does not
print it); confirm a passage against the TSE pages before the thesis cites
it by page. SUPPORTING. Grounds, in part: card B153 Q4, a family leniency
across generators: "In general, all LLMs tend to overestimate the
correctness of the code generated by all other LLMs" (Section 3.1.1,
manuscript p. 10) and "Models from the GPT family tend to overestimate the
content adequacy of summaries" (manuscript p. 13). The paper uses several
generators; comparing two families' excesses on one generator's output is
the thesis's step. Staged in thesis refs/triage-b153-hypotheses/ and
approved by Jose on 2026-10-12 ("Register all sixteen (Recommended)", card
B153).

**[ADD-125]** PEER. "Are Large Language Model-based Evaluators the Solution
to Scaling Up Multilingual Evaluation?", Hada, Gumma, de Wynter, Diddee,
Ahmed, Choudhury, Bali, Sitaram, Findings of the ACL: EACL 2024, pp.
1051-1070, DOI 10.18653/v1/2024.findings-eacl.71 (10 citations on Crossref,
6 on OpenAlex, 2026-10-12; passes the bar by peer review). The version of
record from the ACL Anthology, refs/ADD-125_HadaMultilingualEvaluators.pdf.
VERIFIED 2026-10-12 (title, authors, volume and pages from the first page).
SUPPORTING. Grounds, in part: card B153 Q4, the design closest to B153's,
GPT-4 judging the output of a GPT-4-powered application against human
annotators: "Our analysis reveals a bias in GPT4-based evaluators towards
higher scores" (abstract, p. 1051; the note anchors the stretch "evaluators
towards higher scores", the text layer joining "GPT4-based" over a line
break). The paper has one judge family and does not test self-preference.
Staged in thesis refs/triage-b153-hypotheses/ and approved by Jose on
2026-10-12 ("Register all sixteen (Recommended)", card B153).

**[ADD-126]** PEER. "Great Models Think Alike and this Undermines AI
Oversight", Goel, Strüber, Auzina, Chandra, Kumaraguru, Kiela, Prabhu,
Bethge, Geiping, Proceedings of the 42nd International Conference on Machine
Learning (ICML 2025), PMLR 267, pp. 19621-19678,
https://proceedings.mlr.press/v267/goel25b.html (no DOI; 2 citations on
OpenAlex for the arXiv record 2502.04313, 2026-10-12; passes the bar by peer
review). The PMLR version of record,
refs/ADD-126_GoelGreatModelsThinkAlike.pdf, whose pages are numbered from 1
(volume page = printed page + 19620). VERIFIED 2026-10-12 (title, authors
and "PMLR 267, 2025" from the first page). SUPPORTING. Grounds, in part:
card B153 Q4, why a judge from the other family is a comparison and not a
neutral control: "This would indicate that it is not sufficient to just use
a held-out LM as the judge; one must account for the confounder of
similarity." (Section 3, p. 4, volume p. 19624). The paper studies many
generators; B74 has one. Staged in thesis refs/triage-b153-hypotheses/ and
approved by Jose on 2026-10-12 ("Register all sixteen (Recommended)", card
B153).

**[ADD-127]** PEER. "Testing the Difference of Correlated Agreement
Coefficients for Statistical Significance", Gwet, Educational and
Psychological Measurement 76(4):609-637, 2016, DOI 10.1177/0013164415596420
(125 citations on Crossref, 138 on OpenAlex, 2026-10-12; passes the bar by
peer review). The SAGE version of record from PubMed Central (PMC5965565),
refs/ADD-127_GwetCorrelatedAgreement.pdf. VERIFIED 2026-10-12 (title,
author, journal, volume, pages and DOI from the first page). SUPPORTING.
Grounds, in part: card B153 Q1 and Q2, why two agreement coefficients from
the same items are compared on paired resamples: "the variance of the
difference is always smaller that the sum of the variances" (p. 620, "that"
as printed). Its scope is nominal coefficients ("We will confine ourselves
to chance-corrected coefficients of agreement for nominal scales", p. 610),
and its method is linearization; the bootstrap and any ordinal or weighted
figure are outside it. Staged in thesis refs/triage-b153-hypotheses/ and
approved by Jose on 2026-10-12 ("Register all sixteen (Recommended)", card
B153).

**[ADD-128]** PEER. "The LLM Effect: Are Humans Truly Using LLMs, or Are
They Being Influenced By Them Instead?", Choi, Akter, Singh, Anastasopoulos,
Proceedings of the 2024 Conference on Empirical Methods in Natural Language
Processing (EMNLP 2024), pp. 22032-22054, DOI
10.18653/v1/2024.emnlp-main.1230 (6 citations on Crossref, 7 on OpenAlex,
2026-10-12; passes the bar by peer review). The version of record from the
ACL Anthology, refs/ADD-128_ChoiLLMEffect.pdf. VERIFIED 2026-10-12 (title,
authors, proceedings and pages from the first page). SUPPORTING. Grounds, in
part: card B153 Q6, why a human-model figure on pre-annotated units is read
beside one without suggestions: Cohen's kappa between each expert and the
model is 43.9% without the model's suggestions and "rises to 71.5%,
indicating the annotators and LLM aligned heavily." with them (p. 22038).
The paper's task is topic annotation of policy documents. Staged in thesis
refs/triage-b153-hypotheses/ and approved by Jose on 2026-10-12 ("Register
all sixteen (Recommended)", card B153).

**[ADD-129]** PEER. "Just Put a Human in the Loop? Investigating
LLM-Assisted Annotation for Subjective Tasks", Schroeder, Roy, Kabbara,
Findings of the ACL: ACL 2025, pp. 25771-25795, DOI
10.18653/v1/2025.findings-acl.1323 (17 citations on Crossref, 13 on
OpenAlex, 2026-10-12; passes the bar by peer review). The version of record
from the ACL Anthology, refs/ADD-129_SchroederHumanInTheLoop.pdf. VERIFIED
2026-10-12 (title, authors, volume and pages from the first page).
SUPPORTING. Grounds, in part: card B153 Q6: "using LLM assistance to
construct ground truth labels inflates perceptions of model performance on
that task" (Discussion, p. 25779), even when people review the labels. The
paper's task is subjective labelling by crowd workers. Staged in thesis
refs/triage-b153-hypotheses/ and approved by Jose on 2026-10-12 ("Register
all sixteen (Recommended)", card B153).

**[ADD-130]** PEER. "Can GPT Alleviate the Burden of Annotation?", Gray,
Savelka, Oliver, Ashley, Legal Knowledge and Information Systems (JURIX
2023), Frontiers in Artificial Intelligence and Applications 379, pp.
157-166, IOS Press, DOI 10.3233/FAIA230961 (12 citations on Crossref, 13 on
OpenAlex, 2026-10-12; passes the bar by peer review). The IOS Press open
access version of record (CC BY-NC 4.0), refs/ADD-130_GrayGPTAnnotation.pdf.
VERIFIED 2026-10-12 (title, authors, volume, DOI and first page from the
first page). SUPPORTING. Grounds, in part: card B153 Q6, annotator-model
agreement reported with percent agreement, Cohen's kappa and Gwet's AC1
beside model-reference agreement (Table 7, p. 164: "the agreement between
GPT pre-annotations and human annotators is not much higher" than the
agreement between pre-annotations and the gold standard), the reference
built "without the assistance of GPT pre-annotation" (p. 162). The paper
computes annotator-model agreement on pre-annotated cases only. Staged in
thesis refs/triage-b153-hypotheses/ and approved by Jose on 2026-10-12
("Register all sixteen (Recommended)", card B153).

**[ADD-131]** PEER. "Design Science in Information Systems Research", Hevner,
March, Park, Ram, MIS Quarterly 28(1):75-105, March 2004, DOI
10.2307/25148625 (9197 citations on Crossref, 2026-10-14; Crossref prints
the pages as 75-106, the article's footer as 75-105). The publisher's
typeset article, supplied by Jose, ../thesis/refs/ADD-131_HevnerDesignScience.pdf
(32 PDF pages; printed page = PDF page + 74). VERIFIED 2026-10-14 (title,
authors, journal, volume, issue, pages and year from the first page and
the footer). CORE. Grounds: the research frame of the SEIS 2027 paper and
of the PhD, which SELF-01 and SELF-04 already cite it for (thesis
SEIS_2027.md section 3; Jose, 2026-10-14: "we are using HEVNER for DESIGN
SCIENCE RESEARCH ... adapt accordingly ANYWHERE NEEDED"): the principle
that "knowledge and understanding of a design problem and its solution are
acquired in the building and application of an artifact" (p. 82); the
seven guidelines of Table 1 (p. 83), of which the paper names guideline 1,
"Design-science research must produce a viable artifact in the form of a
construct, a model, a method, or an instantiation" (the build is an
instantiation), guideline 3, "The utility, quality, and efficacy of a
design artifact must be rigorously demonstrated via well-executed
evaluation methods" (p. 85), with accuracy among the attributes an artifact
is evaluated on (p. 85) and the case study among the observational methods
of Table 2 (p. 86), and guideline 6, the design as a search process
(p. 88), described after Markus et al. as "iteratively identifying
deficiencies in constructed prototype software systems and creatively
developing solutions to address them" (p. 90), the form RQ1 takes (each
design element with the failure that required it); and the authors'
caution that they "advise against mandatory or rote use of the
guidelines" (p. 82). Staged in thesis refs/triage-seis/ and approved by
Jose on 2026-10-14 (the words above). Wieringa (2014), which framed the
research questions until that day, is dropped; Peffers et al. (2007) stays
in the paper's bib uncited.

**[ADD-132]** PEER. "Identifying Civilians Killed by Police with Distantly
Supervised Entity-Event Extraction", Keith, Handler, Pinkham, Magliozzi,
McDuffie, O'Connor, Proceedings of the 2017 Conference on Empirical Methods
in Natural Language Processing (EMNLP 2017), pp. 1547-1557, DOI
10.18653/v1/D17-1163 (9 citations on Crossref, 2026-10-14; passes the bar by
peer review). The version of record from the ACL Anthology,
../thesis/refs/ADD-132_KeithResampleDocuments.pdf (11 PDF pages, printed
page = PDF page + 1546). VERIFIED 2026-10-14 (title, authors, proceedings
and pages from the first page). SUPPORTING. Grounds: the NLP precedent for
resampling the unit the items come from rather than the items, the interval
the SEIS 2027 evaluation prints for every share (thesis SEIS_2027.md 3g, the
decision of 2026-10-14): "It is not clear what the appropriate unit of
resampling should be ... parsing and machine translation research in NLP
often resamples sentences, which is inappropriate for our setting. We elect
to resample documents in the test set" (Section 6.2, p. 1554). Staged in
thesis refs/triage-seis/ from the checked deep research answer of
2026-10-14 and approved by Jose the same day ("Ok go on").

**[ADD-133]** PEER. "Obligation and Prohibition Extraction Using
Hierarchical RNNs", Chalkidis, Androutsopoulos, Michos, Proceedings of the
56th Annual Meeting of the Association for Computational Linguistics
(Volume 2: Short Papers), ACL 2018, pp. 254-259, DOI 10.18653/v1/P18-2041
(31 citations on Crossref, 2026-10-14; passes the bar by peer review). The
version of record from the ACL Anthology,
../thesis/refs/ADD-133_ChalkidisObligationLists.pdf (6 PDF pages, printed
page = PDF page + 253). VERIFIED 2026-10-14 (title, authors, proceedings and
pages from the first page). SUPPORTING. Grounds: contracts, not EU
legislation; cited for the annotation distinction between the sentence
that opens a list and the items under it, which the SEIS participants'
instruction on list points follows (thesis SEIS_2027.md 3g, the decision of
2026-10-14): the gold classes "Oblig./Prohib. List Intro", "Obligation List
Item" and "Prohibition List Item" (Table 1, p. 255) and the preprocessing
that "treats the introductory clause and each nested clause as separate
sentences, since each nested clause may belong in a different class"
(Section 3, p. 255). Clause classification, not six-part norm extraction.
Staged in thesis refs/triage-seis/ from the checked deep research answer of
2026-10-14 and approved by Jose the same day ("Ok go on").

**[ADD-134]** PEER. "Comparing Bayesian Models of Annotation", Paun,
Carpenter, Chamberlain, Hovy, Kruschwitz, Poesio, Transactions of the
Association for Computational Linguistics 6:571-585, 2018, DOI
10.1162/tacl_a_00040 (120 citations on Semantic Scholar, 2026-10-14; passes
the bar by peer review). The version of record from the ACL Anthology,
../thesis/refs/ADD-134_PaunBayesianAnnotation.pdf (15 PDF pages, printed
page = PDF page + 570). VERIFIED 2026-10-14 (title, authors, journal, volume
and pages from the first page). SUPPORTING. Grounds: what the majority
reference of the SEIS evaluation assumes, stated beside the headline share
(thesis SEIS_2027.md 3g, the decision of 2026-10-14): "The standard
methodology for analyzing crowdsourced data in NLP is based on majority
voting (selecting the label chosen by the majority of coders) and
inter-annotator coefficients of agreement ... However, aggregation by
majority vote implicitly assumes equal expertise among the annotators"
(Section 1, p. 571). The Bayesian models it compares are the alternative
not taken for a group of seven participants with no validated estimate of
each one's accuracy. Staged in thesis refs/triage-seis/ (named in the SEIS
paper's orange notes since B171) and approved by Jose on 2026-10-14 ("Ok go
on").

**[ADD-135]** PEER. "Bootstrapping Clustered Data", Field, Welsh, Journal of
the Royal Statistical Society Series B 69(3):369-390, 2007, DOI
10.1111/j.1467-9868.2007.00593.x (360 citations on Crossref, 2026-10-14;
passes the bar by peer review). The publisher's typeset article, journal
layout, held as ../thesis/refs/ADD-135_FieldWelshClusterBootstrap.pdf (22
PDF pages, printed page = PDF page + 368), obtained from a copy hosted at
bemlar.ism.ac.jp (the Wiley page is paywalled). VERIFIED 2026-10-15 (title,
authors, journal, volume, part and pages from the first page). SUPPORTING.
Grounds: the statistics source for the interval the SEIS 2027 evaluation
prints for every share and every alpha, a percentile bootstrap that
resamples whole units of the Act (thesis SEIS_2027.md 3g, the decision of
2026-10-14): the cluster bootstrap is the "version of the randomized
cluster bootstrap in which clusters are selected by simple random sampling
with replacement and there is no subsequent permutation" (Section 1, p.
370), and "the cluster bootstrap gives consistent estimates under both the
transformation and the random-effect model" (Summary, p. 369). The paper
proves consistency of variance estimates for one-way arrays; the
percentile interval of a share is the thesis's use of the same resampling,
not a result the paper states. Staged in thesis refs/triage-seis/ on
2026-10-14 and approved by Jose on 2026-10-15 ("ok i have to register this
field and welsh apparently it is really good").

**[ADD-136]** PEER. "Requirements engineering for artificial intelligence
systems: A systematic mapping study", Ahmad, Abdelrazek, Arora, Bano, Grundy,
Information and Software Technology 158, article 107176, 2023, DOI
10.1016/j.infsof.2023.107176 (123 citations on Crossref, 2026-11-03; passes
the bar by peer review). The publisher's typeset article, held as
../thesis/refs/ADD-136_AhmadRE4AIMapping.pdf (21 PDF pages, printed page =
PDF page), from Jose's Zotero library (collection RE4AI, added 2026-09-09).
VERIFIED 2026-11-03 (title, authors, journal, volume, article number and DOI
from the first page). SUPPORTING. Grounds: the motivation of the REFSQ 2027
paper and the thesis for an empirical evaluation of a trustworthy-AI RE
artifact: a 43-study mapping of RE for AI systems (search to mid-2021) that
found "no or little empirical studies on ethics and trust aspects of RE4AI"
(p. 2), "limited empirical work on explainability and none for ethics and
trust" (p. 17), and asked for "more empirical research on RE for explainable,
trustworthy and ethical AI software" (p. 17); the HLEG guidelines read as
lawful, ethical and robust, where "Lawful means that developers should comply
with all legal regulations" (p. 17); the recommendation that "researchers
should construct a reference map to document requirements for AI systems"
(p. 16), which the graph of the Act's units and norms is one answer to; and
the quality checklist the mapping applied to empirical RE4AI papers (Table 4,
p. 5: sample size justified, participants described, raw data presented, a
chain of evidence) with the count that 9 of 30 empirical studies "did not
report negative results or address validity issues" (p. 15), which the paper's
method and threats answer. Limits: the search closed mid-2021, before the AI
Act and LLM-based RE, so the gap claim is paired with 2023 to 2026 work; AI is
taken as one field; one coder, a quarter checked by a second. Staged in
thesis refs/triage-re4ai-mapping/ on 2026-11-03 and approved by Jose the
same day ("i approve").

**[ADD-137]** PEER. "From issue titles to requirements: an empirical study of
large language models and prompt engineering strategies", Paiva, Canedo, Rocha
Filho, Requirements Engineering 31:7, 2026, DOI 10.1007/s00766-026-00462-z
(1 citations on Crossref, 2026-11-05; passes the bar by peer review). The
publisher's typeset article, held as
../thesis/refs/ADD-137_PaivaIssueTitlesLLMJudge.pdf (23 PDF pages, printed page
= PDF page), supplied by Jose on 2026-11-05. VERIFIED 2026-11-05 (title,
authors, journal, article number and DOI from the first page). SUPPORTING.
Grounds: the precedent in RE for comparing conditions with an LLM judge checked
against people, for a possible ablation in the REFSQ 2027 paper: two models and
three prompt styles scored by one evaluator LLM, with "A targeted human
validation study with five evaluators on a stratified sample of 50 requirements
assesses the reliability of the automated judge" (abstract, p. 1); and a reading
of low agreement among people, "requirement quality assessment is inherently
subjective" (p. 19). Limits: it judges language quality only, and states that
"evaluating domain adequacy or contextual appropriateness would require human
experts or domain tuned evaluators" (p. 20), so it does not cover a judge
scoring correctness against the Act; it compares models and prompts and removes
no stage, so it is not an ablation. Canedo is a co-author of the owner on the
REFSQ 2027 draft. Staged in thesis refs/triage-llm-judge-comparison/ and
approved by Jose on 2026-11-05 ("approve this paper as source").

**[ADD-138]** PEER. "Z-Inspection: A Process to Assess Trustworthy AI", Zicari
et al., IEEE Transactions on Technology and Society 2(2), 2021, pp. 83-97, DOI
10.1109/TTS.2021.3066209 (passes the bar by peer review). The publisher's
typeset article, held as ../thesis/refs/ADD-138_ZicariZInspection.pdf (15 PDF
pages, printed page = PDF page + 82). VERIFIED 2026-11-05 (title, authors,
journal, volume, issue and pages from the first page). SUPPORTING. Grounds:
related work for the REFSQ 2027 paper, approved by Jose on 2026-11-05 ("i want
z-inspection to be cited as related work"): "We then ask the experts to map the ethical issues and flags to the seven requirements established by the EU High-Level Experts Guidelines for Trustworthy AI (HLEG)" (p. 88). Limits: it starts
from an assessment by people, not from the Act, and generates no requirements.
Moved 2026-11-08 out of the Dropped heading, where it had been appended by mistake; Jose: "we keep z-inspiection".

**[ADD-139]** PEER. "Simplifying software compliance: AI technologies in drafting
technical documentation for the AI Act", Sovrano, Hine, Anzolut, Bacchelli,
Empirical Software Engineering 30(4), article 91, 2025, DOI
10.1007/s10664-025-10645-x (20 citations on Crossref and 26 on OpenAlex,
2026-11-08; passes the bar by peer review). The publisher's typeset article
(open access, Springer, accepted 21 March 2025, published online 2 April
2025), held as ../thesis/refs/ADD-139_SovranoTechDocAIAct.pdf (36 PDF pages,
printed page = PDF page), fetched 2026-11-08 from the PubMed Central open
access copy of the published article (PMC11965209), not the submitted
versions. VERIFIED 2026-11-08 (title, authors, journal, volume, article number,
DOI, acceptance and publication dates from the first page). SUPPORTING.
Grounds: related work for the REFSQ 2027 paper, cited in its Background and
Study Design; AI Act outputs evaluated against legal experts. Jose, 2026-11-08:
"sovrano is cited in REFSQ and has no register entry, so I need to give you
the paper right?" (the SEIS paper had not added it, 2026-10-15; this paper
cites it twice). Note written 2026-11-08 (../thesis/refs/notes/ADD-139.md);
the sentence "Note not yet written" that stood here was true until then.
Issue added 2026-11-08: the first page prints "Empirical Software Engineering
(2025) 30:91", without the issue; the issue (4) is from the Crossref record
(volume 30, issue 4, article number 91, issue published in print July 2025)
and the OpenAlex record W4409169101 (volume 30, issue 4), both looked up
2026-11-08.

**[ADD-140]** PEER. "Rethinking Legal Compliance Automation: Opportunities with
Large Language Models", Hassani, Sabetzadeh, Amyot, 2024 IEEE 32nd International
Requirements Engineering Conference (RE), pp. 432 to 440, 2024, DOI
10.1109/RE59067.2024.00051 (venue, authors and DOI from the first page of the held
PDF; pages from the Zotero record). Held as
../thesis/refs/ADD-140_RethinkingLegalComplianceAutomation.pdf (9 PDF pages),
supplied by Jose on 2026-11-11 from his Zotero. SUPPORTING. Grounds: background
for the REFSQ 2027 paper, compliance analysis with language models over a broader
context than sentences, with explanation and justification. Jose, 2026-11-11: "my hassani has no gherkin ... i just put the file here", then "drop the gherkin paper. register hassani 2024".
Note written 2026-11-11 (../thesis/refs/notes/ADD-140.md).

**[ADD-141]** PEER. "On the Need to Rethink Trust in AI Assistants for Software
Development: A Critical Review", Baltes, Speith, Chiteri, Mohsenimofidi,
Chakraborty, Buschek, IEEE Transactions on Software Engineering, vol. 52, no. 4,
pp. 1265 to 1281, April 2026, DOI 10.1109/TSE.2026.3659804 (journal, volume,
issue, first page, authors and DOI from the first page of the held PDF; last page
from the PDF's 17 pages). Held as
../thesis/refs/ADD-141_RethinkTrustAIAssistants.pdf, the published IEEE version,
supplied by Jose on 2026-11-24. SUPPORTING. Grounds: no paper yet; held for the
thesis front on trust and trustworthiness (SE research rarely defines trust or
embeds it in an established trust model; trust is an attitude, not the acceptance
of generated content; the distinction between trust and trustworthiness;
calibrated, justified and plausible trust). Jose, 2026-11-24: "take it and put it
in the thesis papers and register it, take some notes if you want however we are
not exactly using this now in any paper". Note written 2026-11-24
(../thesis/refs/notes/ADD-141.md).

**[ADD-142]** PEER. "End-to-End Regulatory Compliance Evolution Pipeline: From
Legal Requirements to Developer Tests" (the workflow RELAI), Brandt and
Abualhaija, Proceedings of the 41st IEEE/ACM International Conference on
Automated Software Engineering (ASE '26), Munich, pp. 4532 to 4537, 2026, DOI
10.1145/3832783.3834541 (title, authors, venue and DOI from the held PDF's ACM
Reference Format and Crossref, checked 2026-11-25; pages printed in the PDF).
A vision paper: no implementation and no evaluation. Held as
../thesis/refs/ADD-142_RELAI.pdf, the published ACM version under CC BY 4.0.
SUPPORTING. Grounds: no paper yet; held as related work closest in design to
TERE4AI (requirements derived from the AI Act for a specific organisation and
system, refined with legal experts, traced to tests), found by the tool
landscape check of 2026-11-25 (../thesis/research/2026-11-25-tool-landscape/).
Jose, 2026-11-25: "take that paper and admit in our thesis, doesnt necessarily
mean we will use it". Note written 2026-11-25
(../thesis/refs/notes/ADD-142.md).

**[ADD-143]** PEER. "Lessons Learned from Assessing Trustworthy AI in
Practice", Vetter, Amann, Bruneault, Coffee, Düdder, Gallucci, Gilbert,
Hagendorff, van Halem, Hickman, Hildt, Holm, Kararigas, Kringen, Madai,
Wiinblad Mathez, Tithi, Westerlund, Wurth, Zicari and the Z-Inspection
initiative, Digital Society 2(3), article 35, 2023, 25 pages, DOI
10.1007/s44206-023-00063-1 (title and DOI from the held PDF's first page;
authors, volume and issue from Crossref, checked 2026-11-25). A reflection on
the Z-Inspection process (ADD-138) by its developers and users, with no
measurement of agreement. Held as ../thesis/refs/ADD-143_ZInspectionLessons.pdf,
the published Springer version under CC BY 4.0. SUPPORTING. Grounds: no paper
yet; held for the reason the developers give for assigning issues to the seven
HLEG requirements and not to the sub-requirements (page 15), which answers the
question of ../thesis/paper/threats_limitations_and_future_work.md row 2.12;
found by the tool landscape check of 2026-11-25
(../thesis/research/2026-11-25-tool-landscape/one-by-one/07-z-inspection.md).
Jose, 2026-11-25: "cool, take note of this", then "you can do it now". Note
written 2026-11-25 (../thesis/refs/notes/ADD-143.md).

**[ADD-144]** PRAC. "Risk Classification Database. A comprehensive list of practical
examples of high risk and non-high risk use cases on AI systems", appliedAI Institute
for Europe gGmbH, Version 1.0 (September 2024), a presentation of 24 September 2024,
Munich,
https://www.appliedai-institute.de/media/downloads/Risk-Classification-Database-appliedAI-Institute-for-Europe-gGmbH.pdf
(title, publisher, version and date as printed in the held PDF). Held as
../thesis/refs/ADD-144_AppliedAIRiskDatabase.pdf: the publisher's PDF under CC BY 4.0,
17 pages; the database table itself was not read. Practitioner source, not peer
reviewed. SUPPORTING. Grounds: no paper yet; held for 641 descriptions of AI systems
with a risk level assigned by hand, made before Article 6(3) existed, found by the
search for labelled data and precedents
(../thesis/research/2026-11-27-elicitation-testing/labelled-data-and-precedents.md).
Jose, 2026-11-27: "Approval of the 31 staged sources on testing elicitation. Also
approved". Note written 2026-11-27 (../thesis/refs/notes/ADD-144.md).

**[ADD-145]** PRAC. "AI Act: Risk Classification of AI Systems from a Practical
Perspective. A study to identify uncertainties of AI users based on the risk
classification of more than 100 AI systems in enterprise functions", Liebl and Klein,
appliedAI Initiative GmbH with the Bavarian State Ministry for Digital Affairs, March
2023,
https://www.appliedai.de/uploads/files/Whitepapers/appliedAI-Whitepaper-Risk-Classification-of-AI-Systems-from-a-Practical-Perspective-2023-EN.pdf
(title, date and publisher as printed; the authors from page 55). Held as
../thesis/refs/ADD-145_AppliedAIWhitepaper.pdf: the publisher's PDF, licence not stated,
read in part. Practitioner source, not peer reviewed. SUPPORTING. Grounds: no paper yet;
held for the share of AI systems whose risk level its authors could not decide, and the
reason they give, found by the search for labelled data and precedents
(../thesis/research/2026-11-27-elicitation-testing/labelled-data-and-precedents.md).
Jose, 2026-11-27: "Approval of the 31 staged sources on testing elicitation. Also
approved". Note written 2026-11-27 (../thesis/refs/notes/ADD-145.md).

**[ADD-146]** PRE. "Quantitative study about the estimated impact of the AI Act", Hauer,
Krafft, Sesing-Wagenpfeil and Zweig, arXiv:2304.06503v1 [cs.CY], 29 March 2023,
https://arxiv.org/abs/2304.06503 (fields as printed in the held PDF; no published
version found in one search on 2026-11-27). Held as
../thesis/refs/ADD-146_HauerImpactAIAct_PREPRINT.pdf: the arXiv preprint, read in full.
A preprint: it may support and is never the sole grounding. SUPPORTING. Grounds: no
paper yet; held for three people assigning a risk level to 514 system descriptions, with
their agreement and the cases they could not decide, found by the search for labelled
data and precedents
(../thesis/research/2026-11-27-elicitation-testing/labelled-data-and-precedents.md).
Jose, 2026-11-27: "Approval of the 31 staged sources on testing elicitation. Also
approved". Note written 2026-11-27 (../thesis/refs/notes/ADD-146.md).

**[ADD-147]** PEER. "The landscape of facial processing applications in the context of
the European AI Act and the development of trustworthy systems", Hupont, Tolan, Gunes
and Gómez, Scientific Reports 12, article 10688, 2022, DOI 10.1038/s41598-022-14981-6
(fields as printed in the held PDF). Held as
../thesis/refs/ADD-147_HupontFacialProcessing.pdf: the published version, open access
under CC BY 4.0, read in part. SUPPORTING. Grounds: no paper yet; held for 60 facial
processing applications with a risk level assigned by the authors on their own reading
of the Act, found by the search for labelled data and precedents
(../thesis/research/2026-11-27-elicitation-testing/labelled-data-and-precedents.md).
Jose, 2026-11-27: "Approval of the 31 staged sources on testing elicitation. Also
approved". Note written 2026-11-27 (../thesis/refs/notes/ADD-147.md).

**[ADD-148]** OFF. "Commission Guidelines on prohibited artificial intelligence
practices established by Regulation (EU) 2024/1689 (AI Act)", Communication from the
Commission, C(2025) 5052 final, Brussels, 29 July 2025,
https://ec.europa.eu/newsroom/dae/redirection/document/112367 (number, date and title as
printed in the held PDF). Held as
../thesis/refs/ADD-148_ECGuidelinesProhibitedPractices.pdf: the Commission's English
PDF, read in part. Official and, by its own paragraph 5, non-binding. SUPPORTING.
Grounds: no paper yet; held for the Commission's examples of systems inside and outside
the prohibitions of Article 5, found by the search for labelled data and precedents
(../thesis/research/2026-11-27-elicitation-testing/labelled-data-and-precedents.md).
Jose, 2026-11-27: "Approval of the 31 staged sources on testing elicitation. Also
approved". Note written 2026-11-27 (../thesis/refs/notes/ADD-148.md).

Added 2026-12-01 (B191): as of 2026-12-01 elicit_features v12 (prompts/elicit_features/v12.md)
and DEC-35 (docs/architecture.md) cite it, so the words above "Grounds: no paper yet" are of
their day: the Article 5 facts of the prompt follow its reading of each prohibition, and its
examples are records of eval/gold/guideline_examples.json, with their printed pages.

**[ADD-149]** OFF. "Results Report. First Pilot of the Spanish Artificial Intelligence
Sandbox", Directorate-General for Artificial Intelligence (Secretariat of State for
Digitalisation and Artificial Intelligence), version 1, September 2026, NIPO 230260497,
https://digital.gob.es/content/dam/portal-mtdfp/avance-digital/telecomunicacion-e-infraestructuras-digitales/estadisticas-e-informes/sandbox-ia-informes/Informe-de-resultados-ENG.pdf
(fields as printed in the held PDF). Held as
../thesis/refs/ADD-149_SpanishSandboxResults.pdf: the English PDF under CC BY 4.0, 111
pages, read in part. An official report. SUPPORTING. Grounds: no paper yet; held for
twelve systems an authority selected as high-risk, each described, found by the search
for labelled data and precedents
(../thesis/research/2026-11-27-elicitation-testing/labelled-data-and-precedents.md).
Jose, 2026-11-27: "Approval of the 31 staged sources on testing elicitation. Also
approved". Note written 2026-11-27 (../thesis/refs/notes/ADD-149.md).

**[ADD-150]** PEER. "The Creation and Analysis of a Website Privacy Policy Corpus" (the
corpus OPP-115), Wilson, Schaub, Dara, Liu, Cherivirala, Leon, Andersen, Zimmeck,
Sathyendra, Russell, Norton, Hovy, Reidenberg and Sadeh, Proceedings of the 54th Annual
Meeting of the Association for Computational Linguistics, pp. 1330 to 1340, Berlin,
2016, https://aclanthology.org/P16-1126.pdf (fields as printed in the held PDF). Held as
../thesis/refs/ADD-150_WilsonOPP115.pdf: the published ACL Anthology version, read in
part. SUPPORTING. Grounds: no paper yet; held for a precedent for labelling legal text
with a value for absent information and three annotators per document, found by the
search for labelled data and precedents
(../thesis/research/2026-11-27-elicitation-testing/labelled-data-and-precedents.md).
Jose, 2026-11-27: "Approval of the 31 staged sources on testing elicitation. Also
approved". Note written 2026-11-27 (../thesis/refs/notes/ADD-150.md).

**[ADD-151]** PEER. "ExploreGen: Large Language Models for Envisioning the Uses and
Risks of AI Technologies", Herdel, Šćepanović, Bogucka and Quercia, Proceedings of the
AAAI/ACM Conference on AI, Ethics, and Society 7, pp. 584 to 596, 2024, DOI
10.1609/aies.v7i1.31660 (title and authors from the held PDF; venue, volume, pages and
DOI from Crossref, checked 2026-11-27). Held as
../thesis/refs/ADD-151_ExploreGen_PREPRINT.pdf: the arXiv preprint arXiv:2407.12454v1
(17 July 2024); the publisher's site refused the automated download, so the published
version is still to be obtained through a browser and the quotes re-read against it
before a paper cites them. SUPPORTING. Grounds: no paper yet; held for a language
model's risk levels for 138 uses checked against three compliance experts, with the
experts' own agreement, found by the search for labelled data and precedents
(../thesis/research/2026-11-27-elicitation-testing/labelled-data-and-precedents.md).
Jose, 2026-11-27: "Approval of the 31 staged sources on testing elicitation. Also
approved". Note written 2026-11-27 (../thesis/refs/notes/ADD-151.md).

**[ADD-152]** PEER. "A taxonomy for mining and classifying privacy requirements in issue
reports", Sangaroonsilp, Dam, Choetkiertikul, Ragkhitwetsagul and Ghose, Information and
Software Technology 157, article 107162, 2023, DOI 10.1016/j.infsof.2023.107162 (title
and authors from the held PDF; journal, volume, article number and DOI from Crossref,
checked 2026-11-27). Held as ../thesis/refs/ADD-152_PrivacyIssueTaxonomy_PREPRINT.pdf:
the arXiv preprint arXiv:2101.01298v2 (6 February 2023); the published Elsevier version
is not held and needs institutional access, and the quotes are re-read against it before
a paper cites them. SUPPORTING. Grounds: no paper yet; held for an empirical software
engineering precedent for low agreement between coders caused by thin descriptions,
found by the search for labelled data and precedents
(../thesis/research/2026-11-27-elicitation-testing/labelled-data-and-precedents.md).
Jose, 2026-11-27: "Approval of the 31 staged sources on testing elicitation. Also
approved". Note written 2026-11-27 (../thesis/refs/notes/ADD-152.md).

**[ADD-153]** OFF. "Provvedimento del 14 maggio 2026" [doc. web 10255494], Garante per
la protezione dei dati personali, addressed to Myndoor S.r.l., on garanteprivacy.it (the
address of each page is in ../thesis/refs/MANIFEST.md), with the
press release of 28 May 2026 [doc. web 10255522] (fields as printed on the two pages,
fetched 2026-11-27). Held as ../thesis/refs/ADD-153_GaranteMyndoor.txt: the text of the
two web pages, tags stripped by a script, in Italian. An official decision of a data
protection authority. SUPPORTING. Grounds: no paper yet; held for an authority naming
the prohibition of Article 5(1)(f) of the AI Act for a product, without ruling that the
product is a prohibited practice, found by the search for labelled data and precedents
(../thesis/research/2026-11-27-elicitation-testing/labelled-data-and-precedents.md).
Jose, 2026-11-27: "Approval of the 31 staged sources on testing elicitation. Also
approved". Note written 2026-11-27 (../thesis/refs/notes/ADD-153.md).

**[ADD-154]** PRE. "Are LLM Assistants Regulatory Ready? Answers from regenold's 2026 EU
AI Act Q&A Challenge", Virgolin, Haszprunar and Regenold, arXiv:2611.04546v1 [cs.AI], 3
November 2026, https://arxiv.org/abs/2611.04546; code and data at
https://github.com/regenold-GmbH/eu-ai-act-benchmark-2026 under Apache-2.0 (fields as
printed in the held PDF). Held as
../thesis/refs/ADD-154_RegenoldQABenchmark_PREPRINT.pdf: the arXiv preprint. A preprint:
it may support and is never the sole grounding. SUPPORTING. Grounds: no paper yet; held
for 110 questions on the AI Act with exemplary answers written by experts, found by the
search for labelled data and precedents
(../thesis/research/2026-11-27-elicitation-testing/labelled-data-and-precedents.md).
Jose, 2026-11-27: "Approval of the 31 staged sources on testing elicitation. Also
approved". Note written 2026-11-27 (../thesis/refs/notes/ADD-154.md).

**[ADD-155]** PRE. "Self-Service or Not? How to Guide Practitioners in Classifying AI
Systems Under the EU AI Act", Schnitzer, Hoeving and Zillner, arXiv:2603.00065v1
[cs.CY], 10 February 2026, https://arxiv.org/abs/2603.00065 (fields as printed in the
held PDF). Held as ../thesis/refs/ADD-155_SelfServiceClassification_PREPRINT.pdf: the
arXiv preprint. A preprint: it may support and is never the sole grounding. SUPPORTING.
Grounds: no paper yet; held for 78 practitioners assigning a risk level to their own
systems with a tool, a study built on Design Science Research, found by the search for
labelled data and precedents
(../thesis/research/2026-11-27-elicitation-testing/labelled-data-and-precedents.md).
Jose, 2026-11-27: "Approval of the 31 staged sources on testing elicitation. Also
approved". Note written 2026-11-27 (../thesis/refs/notes/ADD-155.md).

**[ADD-156]** PEER. "The Oracle Problem in Software Testing: A Survey", Barr, Harman,
McMinn, Shahbaz and Yoo, IEEE Transactions on Software Engineering 41(5), pp. 507 to
525, 2015, DOI 10.1109/TSE.2014.2372785 (fields from Crossref, looked up 2026-11-27).
Held as ../thesis/refs/ADD-156_OracleProblem_PREPRINT.pdf: a copy from a course reading
page (https://web.eecs.umich.edu/~weimerw/2018-481/readings/testoracles.pdf) that prints
no journal header, so its version is not stated; the published IEEE version needs
institutional access, and the quotes are re-read against it before a paper cites them.
SUPPORTING. Grounds: no paper yet; held for the definition of the test oracle problem,
pseudo-oracles and metamorphic relations, found by the report on testing without an
answer key
(../thesis/research/2026-11-27-elicitation-testing/testing-without-an-answer-key.md).
Jose, 2026-11-27: "Approval of the 31 staged sources on testing elicitation. Also
approved". Note written 2026-11-27 (../thesis/refs/notes/ADD-156.md).

**[ADD-157]** PEER. "A Survey on Metamorphic Testing", Segura, Fraser, Sanchez and
Ruiz-Cortés, IEEE Transactions on Software Engineering 42(9), pp. 805 to 824, 2016, DOI
10.1109/TSE.2016.2532875 (fields from the repository cover page of the held PDF and
Crossref, looked up 2026-11-27). Held as
../thesis/refs/ADD-157_MetamorphicTestingSurvey_PREPRINT.pdf: the accepted version from
the White Rose repository (https://eprints.whiterose.ac.uk/110335/1/segura16-tse.pdf,
cover page "Version: Accepted Version"); the published IEEE version needs institutional
access. SUPPORTING. Grounds: no paper yet; held for how many metamorphic relations a
test needs and how their fault detection is measured, found by the report on testing
without an answer key
(../thesis/research/2026-11-27-elicitation-testing/testing-without-an-answer-key.md).
Jose, 2026-11-27: "Approval of the 31 staged sources on testing elicitation. Also
approved". Note written 2026-11-27 (../thesis/refs/notes/ADD-157.md).

**[ADD-158]** PEER. "Metamorphic Testing of Large Language Models for Natural Language
Processing", Cho, Ruberto and Terragni, 2025 IEEE International Conference on Software
Maintenance and Evolution (ICSME), pp. 174 to 186, 2025, DOI
10.1109/ICSME64153.2025.00025 (title and authors from the held PDF; venue, pages and DOI
from Crossref, looked up 2026-11-27). Held as
../thesis/refs/ADD-158_MetamorphicTestingLLM_PREPRINT.pdf: the arXiv preprint
arXiv:2511.02108v1 (3 November 2025); the published IEEE version needs institutional
access, and the quotes are re-read against it before a paper cites them. SUPPORTING.
Grounds: no paper yet; held for metamorphic testing applied to language models, with the
share of its violations that were real failures, found by the report on testing without
an answer key
(../thesis/research/2026-11-27-elicitation-testing/testing-without-an-answer-key.md).
Jose, 2026-11-27: "Approval of the 31 staged sources on testing elicitation. Also
approved". Note written 2026-11-27 (../thesis/refs/notes/ADD-158.md).

**[ADD-159]** PEER. "Beyond Accuracy: Behavioral Testing of NLP Models with CheckList",
Ribeiro, Wu, Guestrin and Singh, Proceedings of the 58th Annual Meeting of the
Association for Computational Linguistics, pp. 4902 to 4912, 2020, DOI
10.18653/v1/2020.acl-main.442 (fields as printed in the held PDF). Held as
../thesis/refs/ADD-159_CheckList.pdf: the published ACL Anthology version. SUPPORTING.
Grounds: no paper yet; held for the three test types of CheckList, two of which need no
labelled answer, found by the report on testing without an answer key
(../thesis/research/2026-11-27-elicitation-testing/testing-without-an-answer-key.md).
Jose, 2026-11-27: "Approval of the 31 staged sources on testing elicitation. Also
approved". Note written 2026-11-27 (../thesis/refs/notes/ADD-159.md).

**[ADD-160]** PEER. "Measuring Attribution in Natural Language Generation Models",
Rashkin, Nikolaev, Lamm, Aroyo, Collins, Das, Petrov, Tomar, Turc and Reitter,
Computational Linguistics 49(4), pp. 777 to 840, 2023, DOI 10.1162/coli_a_00486 (title,
authors, volume, issue and DOI as printed in the held PDF; pages from Crossref, looked
up 2026-11-27). Held as ../thesis/refs/ADD-160_MeasuringAttribution.pdf: the published
ACL Anthology version under CC BY-NC-ND 4.0; printed page = PDF page + 776. SUPPORTING.
Grounds: no paper yet; held for the definition of a statement attributable to a source
(AIS) and how people judge it, found by the report on testing without an answer key
(../thesis/research/2026-11-27-elicitation-testing/testing-without-an-answer-key.md).
Jose, 2026-11-27: "Approval of the 31 staged sources on testing elicitation. Also
approved". Note written 2026-11-27 (../thesis/refs/notes/ADD-160.md).

**[ADD-161]** PEER. "Automatic Evaluation of Attribution by Large Language Models", Yue,
Wang, Chen, Zhang, Su and Sun, Findings of the Association for Computational
Linguistics: EMNLP 2023, pp. 4615 to 4635, 2023, DOI 10.18653/v1/2023.findings-emnlp.307
(fields as printed in the held PDF). Held as
../thesis/refs/ADD-161_AutomaticAttribution.pdf: the published ACL Anthology version.
SUPPORTING. Grounds: no paper yet; held for three classes for whether a reference
supports a statement, judged by a language model, found by the report on testing without
an answer key
(../thesis/research/2026-11-27-elicitation-testing/testing-without-an-answer-key.md).
Jose, 2026-11-27: "Approval of the 31 staged sources on testing elicitation. Also
approved". Note written 2026-11-27 (../thesis/refs/notes/ADD-161.md).

**[ADD-162]** PEER. "Selective Question Answering under Domain Shift", Kamath, Jia and
Liang, Proceedings of the 58th Annual Meeting of the Association for Computational
Linguistics, pp. 5684 to 5696, 2020, DOI 10.18653/v1/2020.acl-main.503 (fields as
printed in the held PDF). Held as ../thesis/refs/ADD-162_SelectiveQA.pdf: the published
ACL Anthology version. SUPPORTING. Grounds: no paper yet; held for the risk-coverage
curve for a system that may decline to answer, found by the report on testing without an
answer key
(../thesis/research/2026-11-27-elicitation-testing/testing-without-an-answer-key.md).
Jose, 2026-11-27: "Approval of the 31 staged sources on testing elicitation. Also
approved". Note written 2026-11-27 (../thesis/refs/notes/ADD-162.md).

**[ADD-163]** PEER. "Know Your Limits: A Survey of Abstention in Large Language Models",
Wen, Yao, Feng, Xu, Tsvetkov, Howe and Wang, Transactions of the Association for
Computational Linguistics 13, pp. 529 to 556, 2025, DOI 10.1162/tacl_a_00754 (fields as
printed in the held PDF). Held as ../thesis/refs/ADD-163_AbstentionSurvey.pdf: the
published ACL Anthology version. SUPPORTING. Grounds: no paper yet; held for the
measures for a model that abstains, found by the report on testing without an answer key
(../thesis/research/2026-11-27-elicitation-testing/testing-without-an-answer-key.md).
Jose, 2026-11-27: "Approval of the 31 staged sources on testing elicitation. Also
approved". Note written 2026-11-27 (../thesis/refs/notes/ADD-163.md).

**[ADD-164]** PEER. "Reliable Visual Question Answering: Abstain Rather Than Answer
Incorrectly", Whitehead, Petryk, Shakib, Gonzalez, Darrell, Rohrbach and Rohrbach,
Computer Vision, ECCV 2022, Lecture Notes in Computer Science, pp. 148 to 166, 2022, DOI
10.1007/978-3-031-20059-5_9 (title and authors from the held PDF; series, pages and DOI
from Crossref, looked up 2026-11-27). Held as
../thesis/refs/ADD-164_ReliableVQA_PREPRINT.pdf: the arXiv preprint arXiv:2204.13631v3
(20 October 2022); the published Springer version needs institutional access. A computer
vision venue, held for its scoring rule only. SUPPORTING. Grounds: no paper yet; held
for a score that rewards a correct answer, penalises a wrong one and gives zero for
abstaining, found by the report on testing without an answer key
(../thesis/research/2026-11-27-elicitation-testing/testing-without-an-answer-key.md).
Jose, 2026-11-27: "Approval of the 31 staged sources on testing elicitation. Also
approved". Note written 2026-11-27 (../thesis/refs/notes/ADD-164.md).

**[ADD-165]** PEER. "Empirical evaluation of tools for hairy requirements engineering
tasks", Berry, Empirical Software Engineering 26(6), 2021, DOI
10.1007/s10664-021-09986-0 (fields from Crossref, looked up 2026-11-27; the article
itself was not read, the publisher refusing automated access). Held as
../thesis/refs/ADD-165_HairyTasks_PREPRINT.pdf: the author's technical report
"Evaluation of Tools for Hairy Requirements Engineering and Software Engineering Tasks"
(https://cs.uwaterloo.ca/~dberry/FTP_SITE/tech.reports/HTpaperII.pdf), whose title
differs from the article's, so that it corresponds to the article is not established;
the report is not peer reviewed, and no paper cites the article before the published
version is held and read. SUPPORTING. Grounds: no paper yet; held for how a tool for a
task that needs near-total recall is evaluated against a person working without it,
found by the report on testing without an answer key
(../thesis/research/2026-11-27-elicitation-testing/testing-without-an-answer-key.md).
Jose, 2026-11-27: "Approval of the 31 staged sources on testing elicitation. Also
approved". Note written 2026-11-27 (../thesis/refs/notes/ADD-165.md).

**[ADD-166]** PEER. "How software engineering research aligns with design science: a
review", Engström, Storey, Runeson, Höst and Baldassarre, Empirical Software Engineering
25, pp. 2630 to 2660, 2020, DOI 10.1007/s10664-020-09818-7 (fields as printed in the
held PDF). Held as ../thesis/refs/ADD-166_DesignScienceSE.pdf: the published Springer
version, open access. SUPPORTING. Grounds: no paper yet; held for the technological rule
and what rigor of validation means in Design Science Research, found by the report on
testing without an answer key
(../thesis/research/2026-11-27-elicitation-testing/testing-without-an-answer-key.md).
Jose, 2026-11-27: "Approval of the 31 staged sources on testing elicitation. Also
approved". Note written 2026-11-27 (../thesis/refs/notes/ADD-166.md).

**[ADD-167]** PEER. "ContractNLI: A Dataset for Document-level Natural Language
Inference for Contracts", Koreeda and Manning, Findings of the Association for
Computational Linguistics: EMNLP 2021, pp. 1907 to 1919, 2021, DOI
10.18653/v1/2021.findings-emnlp.164 (fields as printed in the held PDF). Held as
../thesis/refs/ADD-167_ContractNLI.pdf: the published ACL Anthology version. SUPPORTING.
Grounds: no paper yet; held for a legal text task with the three answers entailed,
contradicted and not mentioned, each with its evidence spans, found by the report on
testing without an answer key
(../thesis/research/2026-11-27-elicitation-testing/testing-without-an-answer-key.md).
Jose, 2026-11-27: "Approval of the 31 staged sources on testing elicitation. Also
approved". Note written 2026-11-27 (../thesis/refs/notes/ADD-167.md).

**[ADD-168]** PEER. "The 'Problem' of Human Label Variation: On Ground Truth in Data,
Modeling and Evaluation", Plank, Proceedings of the 2022 Conference on Empirical Methods
in Natural Language Processing, pp. 10671 to 10682, 2022, DOI
10.18653/v1/2022.emnlp-main.731 (fields as printed in the held PDF, whose title prints
Problem in double quotation marks). Held as
../thesis/refs/ADD-168_HumanLabelVariation.pdf: the published ACL Anthology version. A
position paper. SUPPORTING. Grounds: no paper yet; held for the argument that people's
labels vary for real reasons and that evaluation against one hard label neglects it,
found by the report on testing without an answer key
(../thesis/research/2026-11-27-elicitation-testing/testing-without-an-answer-key.md).
Jose, 2026-11-27: "Approval of the 31 staged sources on testing elicitation. Also
approved". Note written 2026-11-27 (../thesis/refs/notes/ADD-168.md).

**[ADD-169]** PEER. "Lost in the Middle: How Language Models Use Long Contexts", Liu,
Lin, Hewitt, Paranjape, Bevilacqua, Petroni and Liang, Transactions of the Association
for Computational Linguistics 12, pp. 157 to 173, 2024, DOI 10.1162/tacl_a_00638 (fields
as printed in the held PDF). Held as ../thesis/refs/ADD-169_LostInTheMiddle.pdf: the
published ACL Anthology version. SUPPORTING. Grounds: no paper yet; held for the
position of a fact in a long input changing whether a model uses it, found by the report
on testing without an answer key
(../thesis/research/2026-11-27-elicitation-testing/testing-without-an-answer-key.md).
Jose, 2026-11-27: "Approval of the 31 staged sources on testing elicitation. Also
approved". Note written 2026-11-27 (../thesis/refs/notes/ADD-169.md).

**[ADD-170]** PEER. "Same Task, More Tokens: the Impact of Input Length on the Reasoning
Performance of Large Language Models", Levy, Jacoby and Goldberg, Proceedings of the
62nd Annual Meeting of the Association for Computational Linguistics (Volume 1: Long
Papers), pp. 15339 to 15353, 2024, DOI 10.18653/v1/2024.acl-long.818 (fields as printed
in the held PDF). Held as ../thesis/refs/ADD-170_SameTaskMoreTokens.pdf: the published
ACL Anthology version. SUPPORTING. Grounds: no paper yet; held for the same task
answered worse when the input is padded to a longer length, found by the report on
testing without an answer key
(../thesis/research/2026-11-27-elicitation-testing/testing-without-an-answer-key.md).
Jose, 2026-11-27: "Approval of the 31 staged sources on testing elicitation. Also
approved". Note written 2026-11-27 (../thesis/refs/notes/ADD-170.md).

**[ADD-171]** OFF. "Guidelines on the implementation of the transparency obligations
for certain AI systems under Article 50 of Regulation (EU) 2024/1689 (the 'AI Act')",
Communication from the Commission, C(2026) 7702 final, Brussels, 5.11.2026,
https://ec.europa.eu/newsroom/dae/redirection/document/131215 (number, date and title as
printed on the first page of the held PDF; the Commission's library page that links the
document prints "Publication 20 July 2026", and which date is cited is to be settled
before a paper cites it). Held as ../thesis/refs/ADD-171_ECGuidelinesArticle50.pdf: the
Commission's English PDF, 51 pages, read in part (point 5, section 3.1.1 with its two
lists of examples, section 4.1.3). Official and, by its own point 5, non-binding; the
guidelines Article 96(1)(d) of the Act requires of the Commission. SUPPORTING. Grounds:
the reading of two facts of the elicitation, interacts_with_natural_persons (Article
50(1): interaction as a bidirectional exchange with a genuine conversational or
responsive character; recommender systems, search and retrieval, and single-turn
route-planning tools named as outside) and generates_synthetic_content (Article 50(2):
output that only reproduces or arranges existing content is not covered). No prompt or
decision cites it yet. Found on 2026-11-30 after the pilot of a judge over the elicited
facts (../thesis/research/2026-11-30-fact-judge-pilot/), staged in
../thesis/refs/triage-article-50-guidelines/. Jose, 2026-11-30: "just to be clear i
agree with this commissions guidelines about article 50". Note written 2026-11-30
(../thesis/refs/notes/ADD-171.md).
Added 2026-12-01 (B187): as of 2026-12-01 elicit_features v11 (prompts/elicit_features/v11.md)
and DEC-34 (docs/architecture.md) cite it, so the sentence above "No prompt or decision
cites it yet" is of its day; sections 4.1.1 (point (58), the content generation sentence the
prompt quotes) and 4.1.3 (points (65) and (68), the cases outside generates_synthetic_content)
were also read for the prompt's passage (the note's quotes q7 and q14 to q18).
Added 2026-12-01 (B191): elicit_features v12 and DEC-35 cite it too, for the Article 50(1),
50(2) and 50(4) facts, and its examples are records of eval/gold/guideline_examples.json.

**[ADD-172]** PEER. "Large Language Models' Trustworthiness in the Light of the EU AI
Act: A Systematic Mapping Study", Billah, Hamjaya, Shiralizade, Singh, Inam, Applied
Sciences, vol. 15, article 7640, 2025, published 8 July 2025, DOI 10.3390/app15147640
(journal, volume, article number, date, authors and DOI from the first page of the held
PDF). Held as ../thesis/refs/ADD-172_LLMTrustworthinessEUAIAct.pdf, the published MDPI
version, open access, CC BY 4.0, 39 pages, read in full on 2026-12-01. SUPPORTING.
Grounds: no paper yet; held as the closest neighbour of the Mapping Trustworthiness
paper (12,277 records from IEEE Xplore, the ACM Digital Library, Scopus and Web of
Science, 2019 to June 2024; 2735 studies classified from title, abstract and keywords by
model, by the Act's trustworthiness aspects, by application domain, by research type and
by affiliation; no technique or evaluation method of the primary studies is named, and
there is no citation analysis). Jose, 2026-12-01: "Get billah register it and read it in
full". Note written 2026-12-01 (../thesis/refs/notes/ADD-172.md).

**[ADD-173]** PEER. "The Landscape of Generative AI in Information Systems: A Synthesis
of Secondary Reviews and Research Agendas", Jarzębowicz, Przybyłek, Estima, Ng, Swacha,
Zielosko, Madeyski, Carroll, Kemell, Marcinkowski, Rodrigues da Silva, Stray, Iivari,
Nguyen-Duc, Melegati, Delibašić, Insfran, e-Informatica Software Engineering Journal,
vol. 21, issue 1, pp. 1 to 72, 2027, DOI 10.37190/e-inf270101, available online 24 August
2026 (all fields from the first page of the held PDF). Held as
../thesis/refs/ADD-173_GenAIInformationSystemsLandscape.pdf, the published version, open
access, CC BY-SA 4.0, 72 pages, read in part (first page, Introduction, Method, end
matter, the passages on trust). SUPPORTING. Grounds: no paper yet; held as the closest
precedent in the target journal for the design of the Mapping Trustworthiness paper (a
tertiary study of 28 secondary studies and research agendas that pairs "bibliometric
analysis and thematic synthesis", analyses in two streams, cites SEGRESS, and draws its
corpus from outside software engineering). Jose, 2026-12-01: "You can register it". Note
written 2026-12-01 (../thesis/refs/notes/ADD-173.md).

**[ADD-174]** PEER. "Measuring the quality of generative AI systems: Mapping metrics to
quality characteristics. Snowballing literature review", Yu, Alégroth, Chatzipetrou,
Gorschek, Information and Software Technology, vol. 186, article 107802, 2025, DOI
10.1016/j.infsof.2025.107802 (all fields from the first page of the held PDF; the printed
title separates "characteristics" and "Snowballing" with a dash). Held as
../thesis/refs/ADD-174_MeasuringQualityGenAISystems.pdf, the published version, open
access, CC BY 4.0, 21 pages, read in part (abstract, research questions, pages 1 to 4);
to be read in full. SUPPORTING. Grounds: no paper yet; held as the closest neighbour found
for the question of the Mapping Trustworthiness paper on how LLM trustworthiness is
evaluated (43 papers, 28 metrics set against four quality characteristics of ISO/IEC
25023, three types of evaluation method). Jose, 2026-12-01: "take that yu and register
it we need to investigate it more too". Note written 2026-12-01
(../thesis/refs/notes/ADD-174.md).

**[ADD-175]** PEER. "The Gap Between Trustworthy AI Research and Trustworthy Software
Research: A Tertiary Study", Liu, Li, Zhang, Jin, Wang, Shao, ACM Computing Surveys,
vol. 57, no. 3, article 52, November 2024, 40 pages, DOI 10.1145/3694964 (all fields from
the first page of the held PDF). Held as
../thesis/refs/ADD-175_GapTrustworthyAITrustworthySoftware.pdf, the published ACM version,
from Jose's Zotero library, read in part (abstract, research questions, the finding on
the research questions of secondary studies, the research directions). SUPPORTING.
Grounds: no paper yet; held for the motivation of the Mapping Trustworthiness paper (141
secondary studies; most pose what-type questions; the authors call for research on when,
where and how practices are applied, to help practitioners). Jose, 2026-12-01: "Yes".
Note written 2026-12-01 (../thesis/refs/notes/ADD-175.md).

**[ADD-176]** PEER. "Mapping the Trust Terrain: LLMs in Software Engineering - Insights
and Perspectives", Khati, Liu, Palacio, Zhang, Poshyvanyk, ACM Transactions on Software
Engineering and Methodology, vol. 35, no. 11, pp. 1 to 37, 2026, DOI 10.1145/3771282
(title, authors and DOI from the first page of the held PDF; volume, issue, pages and
year from the Crossref record of the DOI, looked up on 2026-12-01). Held as
../thesis/refs/ADD-176_MappingTrustTerrain.pdf, the version ACM published online before
the issue, from Jose's Zotero library, read in part (abstract, research questions,
conclusion); its arXiv version 2 was read in full on 2026-11-27. SUPPORTING. Grounds: no
paper yet; held as a neighbour of the Mapping Trustworthiness paper (88 articles, 18 on
LLMs in software engineering; definitions, antecedents and metrics of trust; the authors
state that trustworthiness has to be evaluated with defined metrics). Jose, 2026-12-01:
"And yes for Kathi". Note written 2026-12-01 (../thesis/refs/notes/ADD-176.md).

**[ADD-177]** PEER. "Robust Statistical Methods for Empirical Software Engineering",
Kitchenham, Madeyski, Budgen, Keung, Brereton, Charters, Gibbs, Pohthong, Empirical
Software Engineering, vol. 22, issue 2, pp. 579 to 630, 2017, DOI
10.1007/s10664-016-9437-5, published online 16 June 2016 (title, authors, journal,
volume, pages, year and DOI from the first page of the held PDF; the issue from the
Crossref record of the DOI, looked up on 2026-12-02; 219 citations on Crossref,
2026-12-02). Held as ../thesis/refs/ADD-177_RobustStatisticalMethodsESE.pdf, the
published Springer version, open access, CC BY 4.0, 52 pages, from Jose's Zotero library,
read in part (abstract, Introduction, Sections 2, 3.3, 3.4 and 5, the Conclusions, the
design of the worked example). SUPPORTING. Grounds: no paper yet; held for the analysis of
the planned study with legal experts, where an LLM judge's ratings are compared with the
experts' ratings (ordinal scores, small samples): for ordinal data the authors recommend
Cliff's delta or Brunner et al.'s rank-based method, with Cliff's delta or the probability
of superiority as effect sizes (Section 6, p. 615), both adaptable to repeated measures
(Section 3.3, p. 599), and give magnitude labels for Cliff's delta (Table 5, p. 600). The
test and effect size the study reports remain Jose's decision. Jose, 2026-12-02: "yes it
was this robust statistical mtehods for empirical software engineering you can download it
register it". Note written 2026-12-02 (../thesis/refs/notes/ADD-177.md).

## Dropped in the 2026-07 consolidation (do not cite, do not re-add)

These were removed from the register. They are recorded here in plain text (not
as defined IDs) so the decision is auditable and they are not silently
reintroduced.

- REF-06 (was PRAC, CELLAR API developer blog): superseded by ADD-23 (official
  EUR-Lex and CELLAR reuse docs).
- REF-14a (Crawford and Ostrom, "A Grammar of Institutions", APSR 1995, DOI
  10.2307/2082975) and REF-14b (Ostrom, "Understanding Institutional Diversity",
  Princeton University Press, 2005): the Institutional Grammar primaries, dropped
  as out of scope; the deontic strand is retained as REF-14c.
- REF-19 (was PRAC, Quantamix EU AI Act vendor blog): non-citable, replaced by
  running our own baseline.
- REF-20 (was PRAC, Neo4j vs RDF/SHACL developer blog): superseded by the
  peer-reviewed REF-21 and REF-22 for the store choice (OVR-8).
- REF-28 (LexRel, Chinese civil-case legal relation extraction,
  arXiv:2512.12643): out of scope for actor and object canonicalisation; DEC-04
  now grounds on REF-11 and REF-12.

- ADD-33 (Hasan 2016, IJSSOE systematic classification of regulatory-compliance approaches): dropped 2026-10-08 by Jose as out of date and never obtained; ADD-29 (Kosenkov et al. 2025) covers the ground.
- ADD-102 (Zapf, Castell, Morawietz and Karch 2016, BMC Medical Research Methodology 16:93, which coefficient and which interval for nominal data): withdrawn 2026-10-12 by Jose as clinical literature ("if this is clinical we dont use it"); its entry stays above, marked WITHDRAWN; ADD-93 (Hayes and Krippendorff 2007) remains the registered source for a bootstrap interval of alpha.
- ADD-103 (Norman 2010, Advances in Health Sciences Education 15, the robustness of parametric statistics on Likert data) and ADD-104 (Jamieson 2004, Medical Education 38(12), Likert categories as ordinal): withdrawn 2026-10-12 by Jose under the same rule as ADD-102 ("Out, same rule (Recommended)"); their entries stay above, marked WITHDRAWN; the ordinal choice of spec F D-F20 and D-F21 rests on ADD-95 (Krippendorff 2004), with ADD-106 and ADD-105.
