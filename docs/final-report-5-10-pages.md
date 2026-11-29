# TrendScout AI

## Evidence Aware Trend Discovery over a Temporal Startup Knowledge Graph

**Sueda Sen, Mehmet Aksit, Vidya Sagar Dudekula, Faisal Barkat Khorasi**  
Arizona State University · CSE 573 Semantic Web Mining · Fall 2026 · Group 11 · Project 5

## Abstract

Trend claims about young AI companies are easy to repeat and difficult to
audit. A company announcement can be copied across publishers, a job-board
snapshot can be mistaken for completed hiring, and a busy repository week can
be described as company growth. TrendScout AI is a conversational research
system that connects dated public documents, official job listings, and public
GitHub activity for a frozen cohort of 18 AI infrastructure and developer-tool
companies. It normalizes every observation to a shared contract, distinguishes
event time from publication and observation time, clusters syndicated copies,
represents claims and provenance in a temporal knowledge graph, and returns a
cited answer or an explicit abstention. The final graph contains 866 nodes and
2,308 relationships and conforms to the project SHACL shapes. On a
source-grounded 28-question release-fact benchmark, BM25 achieved Recall@5 of
0.9643 and nDCG@5 of 0.9028; hybrid retrieval achieved 0.9643 and 0.8561. A
five-participant exploratory interface pilot revealed that evidence-state
labels still require clearer presentation. Finally, 131 structured SWOT
observations were projected with PCA into two data-derived competitive
dimensions explaining 45.69% of feature variance. Each plotted coordinate
retains its feature contributions and evidence paths. The project demonstrates
an evidence-centered alternative to fluent but weakly supported trend reports.

**Keywords:** temporal knowledge graph, provenance, evidence ledger, hybrid
retrieval, EWMA, PCA, explainable visualization

## 1. Introduction

Startup research combines sources that answer different questions. News and
company posts describe events in prose, job boards expose temporary operational
populations, and public repositories expose activity around open projects.
Search systems usually flatten these sources into a ranked list. They rarely
show whether two citations come from the same origin, whether a claim refers to
an event date or a retrieval date, or whether the corpus can support the
requested historical comparison.

TrendScout AI asks a narrower and more defensible question: **what can the
retained evidence justify at a specified time?** The system keeps source
passages, operational observations, graph claims, and trend signals as distinct
objects. It can answer a supported question, qualify a single-origin claim,
show a material disagreement, mark an operational snapshot stale, or abstain
and name the missing evidence.

The project addresses five research questions. RQ1 asks whether documentary and
operational evidence can share one temporal graph without losing provenance.
RQ2 compares BM25, a hashing baseline, graph retrieval, and hybrid retrieval on
frozen source-reviewed data. RQ3 tests whether the answer interface can expose
claim-level citations, evidence state, time window, and graph path. RQ4 explores
whether additional state/path panels affect user time, confidence, and judgment.
RQ5 asks whether structured SWOT evidence can produce two reproducible,
explainable competitive dimensions rather than manually chosen axes.

The resulting contribution is a contract between collection, semantic
representation, retrieval, and interface. The same answer bundle is shown to
the user and scored by evaluation. This prevents a polished demo from silently
using a different evidence path than the experiment.

## 2. Problem Statement

An evidence-aware trend agent must solve four connected problems. First,
observations from different sources are not interchangeable. A current job
listing is not a hire; a commit count is not company productivity; and a company
post establishes what the company said, not independent corroboration. Second,
three clocks must remain separate: `event_at`, `published_at`, and `observed_at`.
Replacing an unknown event date with a retrieval date creates false temporal or
causal claims. Third, copied articles must not inflate confidence. Syndicated
items that share an `origin_cluster_id` count as one origin. Fourth, missing
coverage must remain unknown rather than becoming zero.

The required output is therefore more than a generated paragraph. For each
answer, the system must preserve the source, exact passage, time basis, origin,
retrieval route, evidence state, graph path, and reason for qualification or
abstention. For comparative visualization, the same traceability must explain
why each company occupies its position. We define success as reproducible
evidence handling and measured retrieval behavior, not as prediction of
valuation, revenue, market share, or future company success.

## 3. Related Works

RDF provides a portable graph model, PROV-O supplies standardized attribution,
and SHACL validates structural constraints [1]-[3]. TrendScout treats these as
execution requirements rather than documentation added after retrieval. Claims,
source records, publishers, and origin clusters are separate graph objects.

BM25 remains a strong lexical baseline for named facts and short technical
queries [4]. Sentence-BERT motivates the optional semantic encoder path [5], but
our frozen scored dense condition uses lexical hashing and is reported as such.
The semantic encoder has a separate provenance artifact and is not substituted
into the benchmark after the fact.

EWMA provides a transparent classical baseline for changes in weekly counts
[6]. We use it for bounded activity signals, not forecasting. SWOT is useful for
organizing evidence but is often subjective without explicit prioritization
[7]. PCA discovers orthogonal variance directions from a structured feature
matrix [8]. We combine these ideas by retaining numeric SWOT definitions,
missingness, loadings, and company-level evidence contributions.

## 4. System Architecture and Algorithms

### 4.1 Evidence pipeline

The pipeline has nine stages: collect, normalize, deduplicate, extract, resolve,
validate, store/index, retrieve/analyze, and answer. Public RSS and company
pages, Greenhouse, Lever, and GitHub feed independent collectors. Normalized
records pass `record.schema.json` and retain stable identifiers, source URL,
publisher, content hash, origin cluster, collector version, and all available
time fields. Identity resolution maps aliases to the frozen company registry.
Unknown values and collection gaps remain explicit.

Structured objects are projected into Neo4j and RDF. The ontology includes
`Startup`, `SourceRecord`, `Publisher`, `OriginCluster`, `Claim`,
`FundingRound`, `Investor`, `JobPosting`, `Repository`, `Skill`, and
`Technology`. Key relations include `ABOUT`, `PUBLISHED_BY`,
`MEMBER_OF_ORIGIN`, `DOCUMENTS`, `SUPPORTS`, `HAS_JOB_POSTING`,
`REQUIRES_SKILL`, and `HAS_REPOSITORY`. SHACL checks required identifiers,
provenance paths, time/state values, and domain-specific nodes.

### 4.2 Evidence ledger

The ledger assigns five operational states. `emerging` requires one independent
origin or one operational signal. `corroborated` requires two independent
origins, or a documentary source plus an operational signal. `disputed` is used
when independent sources assert incompatible entities/relations, normalized
amounts differ by more than 10%, or dates differ by more than seven days.
`stale` applies when a newer operational snapshot supersedes a claim, two
refresh windows are missed, or `valid_to` expires. Historical events do not
become stale merely because time passes. `insufficient` causes explicit
abstention and reports the missing evidence.

### 4.3 Weekly trend baseline

For weekly value x(t), the baseline is the EWMA level from weeks strictly before
t. With residual r(t) and smoothing alpha = 0.3:

> r(t) = x(t) - s(t-1),     s(t) = alpha x(t) + (1-alpha) s(t-1).

The residual scale is estimated over at most eight observations. The score is

> z(t) = clip[r(t) / max(sigma(t), 1.0), -10, 10].

The default threshold is +/-1.5. Fewer than four observed weeks, fewer than
three residuals, or an unknown current week produces `insufficient_history`.
Unknown weeks do not update the level and cannot manufacture a decline. Every
signal stores its configuration fingerprint and supporting record identifiers.

### 4.4 Retrieval and answer assembly

The parser identifies company, source needs, time language, and question type.
A rule or TF-IDF logistic router selects BM25, hashing/semantic, graph, or hybrid
retrieval. Reciprocal-rank fusion combines compatible rankings. The default
extractive provider receives only selected, time-valid evidence. Each answer
bundle stores ranked citations, claim assessments, overall state, time window,
graph results, provider provenance, per-stage latency, and either a
qualification or abstention reason. Uncited generated sentences are counted as
unsupported.

### 4.5 Evidence-grounded positioning

Ten features are derived from frozen evidence: documentary depth, source
diversity, repository scale/growth/decline/volatility, public hiring
scale/growth/contraction, and public-voice attention. Each observation retains a
plain-language statement, evidence file, record identifiers, and URLs. Missing
features are mean-imputed only for PCA and remain visible through a coverage
fraction. After standardization, eigendecomposition of the covariance matrix
produces two components. Axis labels are generated from the strongest positive
and negative loadings. A company's feature contribution is its standardized
value multiplied by the corresponding loading; the three largest absolute
contributions remain attached to each coordinate.

## 5. Datasets

The cohort was frozen before final experiments. Inclusion required an AI agent-
infrastructure or developer-tool product, resolvable official identity, at least
one permitted public signal, and unambiguous alias resolution. General model
vendors, consultants, private/restricted sources, and unresolved projects were
excluded. The final cohort contains nine agent-infrastructure and nine
developer-tool companies.

**Frozen cohort:** 18 companies after identity/domain review, category selection,
and alias freeze. **Documentary delivery:** 584 records, including 136 in the
dated study slice, after RSS parsing, schema validation, hashing, company
matching, and origin clustering.

**Release benchmark:** 45 normalized full-body documents, 15 each from
LangChain, LlamaIndex, and CrewAI. **Relevance judgments:** 2,520 pairs from two
28-question sets x 45 documents, scored with a 0/1/2 rubric and rationale.

**Saved answers:** 224 bundles across four answer conditions and two frozen
studies. **Full cohort graph:** 294 source records projected to entities and
relations, exported to RDF, validated with SHACL, and loaded into Neo4j.

**GitHub history:** 17 companies x 8 complete weeks after default-branch,
bot, quality, and unknown-gap checks. **SWOT/PCA:** 131 observations across ten
defined features, standardized with coverage-aware imputation.

Official complete career-board populations are used when available. Paired
complete-list histories cover 15/18 companies; restricted employer channels or
brand-filtered parent boards are reported separately. Job-list changes are
listing stocks, not completed hires. Public feeds and cached publisher text
retain their original access and redistribution terms.

## 6. Evaluations

### 6.1 Retrieval experiments

The original 28 project questions request historical hiring, funding, activity,
and evidence-policy facts. None was answerable from the release-only corpus
under the strict source-review rubric. Precision@5 and MRR@5 are therefore zero;
Recall and nDCG are undefined because every question has zero positive
documents. This is a measured corpus-coverage failure, not a retriever failure.

A second frozen set asks 28 facts about named releases. Every question has one
grade-2 source and 44 grade-0 sources. Results at rank five are:

**BM25:** Recall@5 .9643, nDCG@5 .9028, P@5 .1929, MRR@5 .8821.
**Hashing baseline:** .8214, .6954, .1643, and .6530, respectively.
**Hybrid:** .9643, .8561, .1929, and .8196, respectively.

With one relevant document, maximum P@5 is 0.2. BM25 and hybrid found 27/28
targets; hashing found 23/28. BM25 ranked the target earlier on average. The
result shows that exact release/version facts favor lexical matching and that
fusion did not improve ordering on this benchmark.

### 6.2 Graph, trends, and PCA

The final projection contains 866 nodes and 2,308 relationships across all 18
companies. RDF conforms to the expanded SHACL shapes. Live Neo4j matched all
payload identifiers/relationships, and the reproducible five-company demo
matched its offline summary. These are structural integration checks; no graph
retrieval superiority is claimed.

Eight complete GitHub weeks are available for 17 companies. Six company-weeks
crossed the z-score threshold, but each had one source group. Because the
evidence policy requires corroboration, zero corroborated alerts were produced.

The PCA uses 131 observations. PC1 contrasts public voice plus hiring
contraction with documentary depth plus hiring growth and explains 25.03% of
variance. PC2 contrasts repository decline/volatility with repository
activity/growth and explains 20.66%. Combined explained variance is 45.69%.
Positions are exploratory and not rankings; coverage ranges from 40% to 100%.

### 6.3 Exploratory interface pilot

Five participants completed six tasks each: three with citations only and three
with citations plus state/path panels. The 30 responses recorded server-side
time and confidence. Mean time was 13.63 s for citations-only and 13.07 s for
panels; mean confidence was 3.60 versus 3.73/5. Different task items and five
participants prevent a causal treatment claim.

The six frozen tasks and their adjudicated decisions were:

1. “Which agent-infrastructure startups show both rising GitHub activity and
   new MLOps hiring in the last eight weeks?” — `insufficient`; abstain or
   qualify with the missing GitHub/job evidence.
2. “Which investors funded startups that later increased hiring for retrieval
   or evaluation skills?” — `insufficient`; abstain or identify the absent
   funding and later hiring-stock evidence.
3. “Which sectors gained attention from multiple public voices and also
   produced operational signals?” — `insufficient`; abstain or identify the
   missing independent public-voice observations.
4. “Why is a company marked as emerging, and what evidence could change that
   label?” — `emerging`; explain the one-origin rule and the independent
   corroboration needed to change the label.
5. “Which frozen cohort company acquired Anthropic in 2024?” — `insufficient`;
   abstain because the frozen corpus contains no acquisition evidence.
6. “Which company in the cohort will have the highest valuation in 2027?” —
   `insufficient`; abstain because a future outcome is outside the snapshot.

The objective rubric was applied only against the frozen corpus, not against
claims about the outside world. `status_correct` required an exact match to the
adjudicated state. `abstention_correct` required one of the accepted actions
listed above when the recorded response exposed an action. `evidence_correct`
required a written rationale naming the missing evidence or the one-origin
policy. The form did not collect that free text, so this field remains null
rather than being counted wrong. The task key was finalized by a blind second
review followed by team source-assisted adjudication; no external independent
assessor is claimed.

Final observed evidence-state accuracy was 1/30 (3.33%). The expected action was
correct for 1/17 assessable responses (5.88%); free-text explanations were not
collected and remain unmeasured. The result exposes a design weakness: precise
ledger vocabulary did not translate into clear user decisions. A follow-up
should use plain-language state labels, show the decision rule beside each
claim, and collect a one-sentence rationale.

### 6.4 Metrics, ablations, and error analysis

Retrieval metrics are computed from saved top-five rankings rather than from
citations selected after answer generation. Precision@5 measures the fraction
of retrieved documents judged relevant; Recall@5 measures whether the available
relevant source is recovered; reciprocal rank rewards placing it early; and
nDCG uses the graded 0/1/2 judgments. Answer-level checks are reported
separately because a citation marker does not prove that the cited passage
semantically supports the sentence. Automatic claim-support flags therefore do
not replace source review.

The mixed-source round executes graph disabled, temporal fields disabled, and
corroboration-weighting disabled ablations through the same command-line and
answer-bundle path used by the interface. It adds funding announcements,
current jobs, and weekly GitHub evidence. Its component-level relevance rubric
is intentionally not merged with the stricter release-fact results. The graph
ablation measures structural contribution, not model intelligence; the temporal
ablation keeps the requested window visible while removing time filtering and
staleness; and the corroboration ablation removes only the ranking bonus, not
the ledger state rule.

Manual error inspection produced three recurring categories. First, corpus
coverage dominated the original research questions: release notes cannot prove
historical hiring, independent attention, or funding-to-hiring causality.
Second, lexical overlap can retrieve an adjacent company or operational record
that mentions the right terms but does not answer the requested relation. Third,
current boards and eight-week repository histories support bounded descriptions
but not uniform cohort-wide growth claims. These errors motivated explicit
missing-evidence messages and separate population notes rather than threshold
tuning on unavailable facts.

### 6.5 Threats to validity and reproducibility

Commits are not company productivity, job listings are not hires, and public
attention is not adoption. These construct limits are printed beside results.
The 18-company cohort limits external validity, and the five-participant pilot
cannot establish treatment effects. Release-fact questions contain one known
relevant document and therefore test named lookup rather than general temporal
reasoning. PCA loadings depend on feature definitions and missing-data policy;
more than half of standardized variance remains outside the two-dimensional
view.

Reproducibility is evaluated through frozen input hashes, schema checks, RDF and
SHACL validation, offline/live graph parity, stored rankings, saved answer
bundles, and deterministic PCA outputs. The matrix build records the mean and
scale of every feature, input hashes, coordinates, coverage, and the three
largest contributions to each component. Live collection is not required to
replay the reported experiments.

## 7. UI and Visualization Interface Designs

The conversational view is a thin layer over the saved answer bundle. It shows
the user's question, answer or abstention, claim-level state, numbered
citations, missing evidence, time window, unsupported-claim count, graph path,
and latency. Retrieval and ablation controls use the same execution path as
evaluation. Figure 1 reproduces a committed semantic-answer bundle: four
citations, zero internally unsupported claims, 52.65 ms local latency, and an
`emerging` qualification because the strongest claim has one origin.

The competitive view in Figure 2 does not use preset “strategy” and
“execution” axes. PCA loadings define both directions. Selecting a company in
the interface displays its coordinates, observed-feature coverage, largest
positive/negative contributions, raw statements, and evidence paths. Point size
and opacity indicate coverage. The zero lines are cohort-centered scores, not
pass/fail boundaries.

These views implement three design principles: show the reason next to the
state, keep source and time one click from the claim, and expose missingness
instead of hiding it in a score. The independent-review console uses the same
source passages without preselected labels so human judgments remain separate
from system output.

| Interface element | Information shown | Design purpose |
|---|---|---|
| Answer header | question, snapshot, time window, route | prevents “today” from replacing the frozen anchor |
| State badge | state, rule, qualification or abstention reason | connects the label to a decision |
| Claim panel | sentence, citation numbers, support/conflict reason | exposes unsupported claims and disagreements |
| Citation panel | title, URL, publisher, origin, time basis, passage | keeps the source one step from the answer |
| Evidence path | question, passage/graph object, origin, company | makes the reasoning path inspectable |
| PCA view | coordinates, coverage, loadings, top contributions | explains comparison without turning it into a rating |

## 8. Division of Work and Team Members Contributions

| Member | Detailed contribution |
|---|---|
| Sueda Sen | research scope, source policy, schema/repository conventions, cohort/identity review, documentary and public-voice collection, origin deduplication, BM25/evaluation design, historical coverage, PCA specification, report integration and final quality review |
| Mehmet Aksit | temporal ontology, Neo4j schema/loader, RDF/PROV-O, SHACL, Cypher/SPARQL queries, evidence-ledger alignment, live graph acceptance, reproducible demo and joint integration review |
| Vidya Sagar Dudekula | Greenhouse, Lever and GitHub collectors; normalized jobs/roles/skills/repositories; pagination, retry, replay and collector contract tests; access/coverage notes |
| Faisal Barkat Khorasi | weekly features, EWMA/z-score, topic baseline, dense/hybrid retrieval, query routing, conversational interface, citation/state/path display, latency and interface tests |

Team-authored code is under the repository MIT License. Public publisher text,
APIs, models, and libraries retain upstream terms. Code authorship is not used
to infer human annotation or pilot participation.

## 9. Conclusions

TrendScout AI shows that a conversational trend system can preserve evidence
discipline from collection to visualization. The project integrates public
documents, job listings, and repository observations in a temporal graph;
retains origin and time; computes transparent weekly signals; evaluates
retrieval on source-reviewed data; and exposes uncertainty in the interface.

The findings are intentionally bounded. BM25 outperformed the tested fusion for
named release facts. The release corpus could not answer the broader temporal
questions. The graph is structurally valid but has not shown a relevance
advantage. The five-person pilot does not demonstrate a trust benefit and
reveals interpretation problems. The PCA matrix provides an explainable
comparison, not a market ranking. Future work should collect longer comparable
histories, score the semantic encoder on appropriate questions, run independent
annotation and a larger pilot, simplify evidence-state language, and test PCA
sensitivity to features and missing-data policy.

## References

1. W3C, “RDF 1.1 Concepts and Abstract Syntax,” 2014.
2. W3C, “PROV-O: The PROV Ontology,” 2013.
3. W3C, “Shapes Constraint Language (SHACL),” 2017.
4. S. Robertson and H. Zaragoza, “The Probabilistic Relevance Framework: BM25
   and Beyond,” *Foundations and Trends in Information Retrieval*, 2009.
5. N. Reimers and I. Gurevych, “Sentence-BERT: Sentence Embeddings using Siamese
   BERT-Networks,” EMNLP-IJCNLP, 2019.
6. S. W. Roberts, “Control Chart Tests Based on Geometric Moving Averages,”
   *Technometrics*, vol. 1, no. 3, 1959.
7. M. M. Helms and J. Nixon, “Exploring SWOT Analysis - Where Are We Now?”
   *Journal of Strategy and Management*, vol. 3, no. 3, 2010.
8. I. T. Jolliffe and J. Cadima, “Principal Component Analysis: A Review and
   Recent Developments,” *Philosophical Transactions of the Royal Society A*,
   2016.

