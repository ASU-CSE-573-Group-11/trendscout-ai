# TrendScout AI

## Evidence-aware trend discovery over a temporal startup knowledge graph

**CSE 573: Semantic Web Mining — Fall 2026 — Group 11**  
**Sueda Sen · Mehmet Aksit · Vidya Sagar Dudekula · Faisal Barkat Khorasi**  
**Final report draft: 29 November 2026**

---

## Abstract

Trend claims about young AI companies are easy to make and hard to audit. A
single press release can be copied across sites, a job-board snapshot can be
mistaken for actual hiring, and one busy repository week can be described as
company growth. TrendScout AI is a conversational research system designed to
make those shortcuts visible. It integrates dated public documents, official
job listings, and public GitHub activity for a frozen cohort of 18 companies in
agent infrastructure and developer tools. The system normalizes observations
to a shared schema, separates event time from observation time, groups
syndicated copies by origin, represents claims and provenance in a temporal
knowledge graph, computes weekly EWMA trend signals, and returns a cited answer
or an explicit abstention.

The final graph projection contains 866 nodes and 2,308 relationships and
conforms to the project SHACL shapes. Retrieval was evaluated on 45 real public
release documents. The original 28 research questions had no relevant evidence
in that release-only corpus, a measured coverage failure that we keep separate
from retriever quality. A second, source-grounded 28-question release-fact set
contains one directly supporting document per question. On this set, BM25
achieved Recall@5 of 0.9643 and nDCG@5 of 0.9028; the hybrid condition achieved
0.9643 and 0.8561; and a lexical hashing baseline achieved 0.8214 and 0.6954.
A five-participant exploratory display study collected 30 task responses. Its
timing and confidence results are descriptive only, and its low observed state
and action accuracy indicates that the evidence-state interaction still needs
substantial redesign.

We also address final instructor feedback with an evidence-grounded competitive
positioning analysis. Ten structured SWOT features produce 131 observations.
Standardized principal component analysis discovers two dimensions instead of
assuming “strategic potential” and “execution” in advance. PC1 contrasts public
voice/hiring contraction with documentary depth/hiring growth; PC2 contrasts
repository decline/volatility with repository activity/growth. Together they
explain 45.69% of feature variance. Every plotted coordinate retains its
feature-level contributions and evidence paths. The matrix is therefore an
explainable comparison aid, not a ranking or investment recommendation.

**Keywords:** temporal knowledge graph, provenance, evidence ledger, hybrid
retrieval, trend detection, SWOT, principal component analysis, explainable AI

## 1. Introduction

### 1.1 Problem

People researching AI startups usually encounter three incompatible views of a
company. News and company posts describe events in prose. Job boards expose a
temporary operational snapshot. Public repositories expose engineering
activity around open projects. Search results flatten these sources into a list
and hide their different meanings, dates, and degrees of independence. A user
can therefore find many citations while still having weak evidence for the
claim being made.

TrendScout AI asks a stricter question: **what can the retained evidence justify
at a particular time?** We treat a source passage, an operational observation,
and a system-generated trend signal as different objects. We preserve when an
event happened, when a source published it, and when the project observed it.
We also preserve the origin of a claim, because ten copies of the same article
are not ten independent confirmations.

This framing changes the desired answer. A conventional assistant is rewarded
for producing a fluent response. TrendScout must sometimes say that the corpus
does not establish an increase, that two sources disagree, or that a current
snapshot cannot prove a historical change. Abstention is not a fallback error;
it is one of the system's intended outcomes.

### 1.2 Research questions

The project is organized around five questions.

1. **RQ1 — Representation:** Can public documentary and operational signals be
   represented in one temporal graph without erasing their provenance or
   treating different source types as equivalent?
2. **RQ2 — Retrieval:** How do BM25, a dense-style baseline, graph-only
   retrieval, and hybrid retrieval behave on a frozen, source-reviewed corpus?
3. **RQ3 — Decision behavior:** Can a conversational interface expose evidence
   state, time window, citations, and graph path while abstaining when the
   required evidence is missing?
4. **RQ4 — Human interpretation:** In a small exploratory pilot, do added state
   and path panels change task time, confidence, or supported-versus-unsupported
   judgments relative to citations alone?
5. **RQ5 — Comparative analysis:** Can structured SWOT evidence reveal two
   reproducible positioning dimensions whose company coordinates remain
   traceable to the underlying observations?

### 1.3 Contributions

The project contributes the following concrete artifacts:

- a frozen and identity-reviewed cohort of 18 companies;
- collectors and replayable snapshots for public RSS, company sources,
  Greenhouse, Lever, and GitHub;
- a shared JSON contract with content hashes, origin clusters, and three time
  fields;
- a temporal ontology, Neo4j loader, RDF/PROV-O export, SHACL validation, and
  executable Cypher and SPARQL competency queries;
- generic weekly feature construction with an EWMA and rolling residual
  z-score baseline;
- BM25, hashing, semantic-encoder, graph, routing, and hybrid retrieval paths;
- a conversational interface that shows claim-level citations, evidence
  states, time windows, graph paths, and latency;
- two source-reviewed retrieval studies, a mixed-source integration round, and
  a five-participant exploratory display pilot; and
- an explainable SWOT-to-PCA competitive positioning matrix with 131
  evidence-linked observations.

The main research contribution is not a new language model. It is the contract
between evidence, graph, retrieval, and answer. The same answer bundle is used
by the interface and the evaluator, which reduces the risk of presenting one
behavior in a demo and scoring another offline.

## 2. Background and design rationale

### 2.1 Provenance and temporal knowledge graphs

RDF gives the project a portable graph representation, while PROV-O provides a
standard vocabulary for entities, activities, and attribution [1, 2]. SHACL is
used to validate structural expectations before a graph is treated as a valid
experiment artifact [3]. TrendScout does not treat provenance as metadata that
can be added later. A `SourceRecord`, its `Publisher`, its `OriginCluster`, and
the `Claim` it supports are separate graph nodes. This makes it possible to ask
which source passage supports an answer, whether two citations share a common
origin, and whether the evidence was observed inside the requested time window.

Temporal modeling matters because the project combines three clocks:

- `event_at`: when the described event or operational window occurred;
- `published_at`: when the source made the statement public; and
- `observed_at`: when our collector retrieved the item.

Substituting one clock for another creates false causal stories. For example, a
page retrieved after a funding announcement is not evidence that the funding
event happened on the retrieval date. The schema preserves missing event dates
instead of inventing them.

### 2.2 Retrieval baselines and conversational answers

BM25 remains a strong lexical baseline for short, specific fact queries [4]. We
therefore evaluate it directly rather than assuming that a dense method must be
better. The repository contains both a hashing encoder and a
Sentence-Transformer path inspired by sentence-level representation learning
[5]. The scored “dense” comparison in the release-fact study uses hashing and
is explicitly reported as a second lexical baseline. A separate closure
artifact demonstrates the semantic encoder and records its provenance, but it
does not replace the frozen scored run.

The graph and document indexes answer different parts of a question. Document
retrieval is useful for exact evidence passages. Graph traversal is useful for
structured relations, provenance paths, and temporal joins. Reciprocal rank
fusion combines compatible ranked results without pretending that graph rows
and passages have the same raw score. Query routing selects company, source,
and time constraints before answer assembly.

### 2.3 Trend detection

Exponentially weighted moving averages (EWMA) emphasize recent observations
while retaining a smoothed history [6]. TrendScout uses an EWMA as a transparent
classical baseline rather than training a predictive model on a small and
uneven cohort. A rolling residual score then measures how unusual an observed
week is relative to recent errors. The model produces `rising`, `falling`,
`flat`, or `insufficient_history`; it does not predict valuation, revenue,
market share, or future company success.

### 2.4 SWOT and principal components

SWOT is often presented as an informal four-box discussion. That is useful for
brainstorming but weak for reproducible comparison, because different reviewers
can place different statements into the boxes and then draw axes that confirm
their expectations. Reviews of SWOT practice similarly note that the method
needs explicit prioritization and evidence to support strategic conclusions [7].

Principal component analysis (PCA) provides a transparent way to discover
orthogonal dimensions that explain variance in a structured feature table [8].
It does not discover universal market laws, and the sign of a component is
arbitrary. In TrendScout, PCA is used only after each SWOT observation has a
numeric definition and an evidence reference. We name each axis from its
largest positive and negative loadings and retain the company-level feature
contributions. This answers the instructor's request for Gartner-like visual
readability without borrowing Gartner's categories or implying an external
rating.

## 3. Cohort and data construction

### 3.1 Inclusion and exclusion criteria

The cohort was frozen before the final experiments. A company was eligible when
it satisfied all of the following conditions at freeze time:

1. its main product belonged to agent infrastructure or developer tools used in
   contemporary AI application development;
2. it had a resolvable official identity and domain;
3. at least one permitted public signal was available from an official company
   page, public repository, public job board, or named documentary source; and
4. the company was specific enough to support alias resolution without merging
   unrelated organizations.

We excluded general-purpose model vendors, consulting firms, projects without a
resolvable company identity, sources that required private credentials or paid
access, and companies whose available material could not support a replayable
coursework snapshot. Cohort membership does not assert a specific funding stage,
YC status, private revenue, or market leadership.

The resulting agent-infrastructure group contains LangChain, LlamaIndex,
CrewAI, E2B, Browserbase, Composio, Letta, Langfuse, and deepset. The developer-
tools group contains Continue, Sourcegraph, Modal, Replicate, Weights & Biases,
Pinecone, Weaviate, Chroma, and Arize. The categories are a study convenience,
not a claim that each company operates in only one market.

The identity review illustrates why these criteria matter. Eleven configured
Y Combinator URLs were checked. Three current profiles matched the frozen name
and official domain, seven returned 404, and one Modal URL referred to a
different company. The incorrect page was excluded; an unavailable page was
not interpreted as evidence that the company had never participated in YC.

### 3.2 Named public sources

The core system is intentionally independent of LinkedIn and paid databases.
It uses public organization-level information from:

- the GitHub REST API for registered public repositories;
- the Greenhouse Job Board API and Lever Postings API;
- official company newsrooms and public career pages;
- TechCrunch AI and company topic RSS feeds;
- VentureBeat AI RSS;
- DeepLearning.AI's *The Batch*;
- Latent Space;
- Simon Willison's public feed;
- Interconnects, Ahead of AI, One Useful Thing, The Pragmatic Engineer,
  Lilian Weng, Chip Huyen, Eugene Yan, Hamel Husain, Jason Liu, Benedict Evans,
  Stratechery, and Import AI public feeds; and
- public YouTube metadata only when an API quota and reproducible public video
  identifier were available.

The named-source registry records the page URL, feed or API endpoint, refresh
expectation, planned use, and access note. Public accessibility is not treated
as a redistribution license. Cached publisher bodies remain subject to their
original terms.

### 3.3 Source populations and coverage

Different artifacts intentionally use different populations. The real release
study contains 45 public software-release documents: 15 each from LangChain,
LlamaIndex, and CrewAI. The larger documentary delivery archive contains 584
records and a 136-document dated study slice. The final full-cohort graph uses
294 retained source records and adds official job and repository observations
where their semantics are supportable.

Historical job comparison is accepted only when the population is comparable.
The strongest case is a complete official ATS board or complete official career
list at two dates. Restricted YC employer channels and explicitly branded roles
within an acquired parent's ATS are retained as separate, limited populations.
A role disappearing from a board is described as “no longer listed,” not as a
layoff. A new listing is not a completed hire.

Fifteen of the 18 companies have paired complete official-list coverage in the
final hiring follow-up. Replicate and Weights & Biases have restricted directory
or parent-brand comparisons. CrewAI has a current complete board and dated
advertisement pages but no historical complete-board baseline. These gaps are
shown in coverage fields and are not replaced with zeros.

### 3.4 Normalized source record

Every accepted observation passes the same JSON schema. The minimum record
contains a stable `record_id`, normalized `company_id`, `source_type`, public
URL, publisher, title, text, content hash, origin cluster, collector version,
the three available time fields, and source-specific metadata. The content hash
supports replay checks. The origin cluster prevents syndicated copies from
inflating corroboration. Raw collector responses and normalized records are
kept distinct so a normalization change can be audited.

Collection gaps are first-class values. An unavailable week is recorded as
unknown and does not update the EWMA. An unavailable job baseline produces
unknown growth, not zero growth. This policy is repeated in the graph, trend,
PCA, and interface layers.

## 4. System architecture

### 4.1 End-to-end flow

TrendScout has nine stages:

1. collect permitted public signals;
2. normalize them to the shared record schema;
3. deduplicate exact and near-duplicate origins;
4. extract candidate entities, events, relations, claims, and passages;
5. resolve aliases and validate source and ontology constraints;
6. store structured objects in the graph and passages in retrieval indexes;
7. compute weekly signals and structured SWOT features;
8. retrieve passages and graph paths for a time-bounded question; and
9. assemble a cited, qualified, disputed, or abstaining answer.

The boundaries are deliberate. Collectors do not assign evidence states.
Retrievers do not change source timestamps. The answer provider does not invent
graph edges. This allows a failure to be localized: corpus coverage, entity
resolution, graph construction, retrieval, or answer decision.

### 4.2 Temporal ontology and graph

The ontology contains `Startup`, `SourceRecord`, `Publisher`, `OriginCluster`,
`Claim`, `FundingRound`, `Investor`, `JobPosting`, `Repository`, `Skill`,
`Technology`, `Voice`, and trend-signal classes. Relations include `ABOUT`,
`PUBLISHED_BY`, `MEMBER_OF_ORIGIN`, `DOCUMENTS`, `SUPPORTS`, `CLAIM_SUBJECT`,
`HAS_JOB_POSTING`, `REQUIRES_SKILL`, `HAS_REPOSITORY`, `USES_TECHNOLOGY`,
`FUNDING_OF`, and carefully constrained investor links.

RDF export uses project vocabulary terms together with PROV-O attribution. The
SHACL shapes require key identifiers, link claims to provenance, constrain time
and state values, and validate the expanded semantic node classes. Cypher and
SPARQL competency queries cover provenance, company-source paths, job skills,
repositories, funding, and evidence state.

The final cohort projection contains:

| Node or relation | Count |
|---|---:|
| All nodes | 866 |
| All relationships | 2,308 |
| Startups | 18 |
| Source records / claims | 294 / 294 |
| Job postings | 147 |
| Repositories | 18 |
| Origin clusters / publishers | 48 / 18 |
| Skills / technologies | 14 / 8 |

The RDF graph conforms to the project SHACL shapes. A live Neo4j validation
matched all payload identifiers and relationships for the frozen projection,
and the five-company live demo matched its offline summary. These are structural
integration checks, not evidence that graph retrieval is more accurate.

### 4.3 Evidence ledger

The ledger records why a claim is accepted, qualified, disputed, stale, or
rejected. Its working rules are:

| State | Operational rule | Interface behavior |
|---|---|---|
| Emerging | one independent origin or one operational signal, with no stronger contradiction | qualify |
| Corroborated | two independent origins, or one documentary plus one operational signal | answer with path |
| Disputed | credible independent origins disagree materially | show both sides |
| Stale | superseded snapshot, two missed refresh windows, or expired `valid_to` | mark temporal limit |
| Insufficient | evidence cannot justify the requested fact | abstain and name the gap |

A disagreement is material when normalized amounts differ by more than 10%,
dates differ by more than seven days, or independent sources assert incompatible
categorical entities or relationships. Unit normalization occurs before numeric
comparison. Copies in the same origin cluster cannot create a dispute or a
corroboration by themselves.

Staleness applies to operational observations and validity intervals. A past
funding event does not become false because it is old. A job-board count can
become stale when a newer complete snapshot supersedes it or the source misses
two expected refresh windows. The interface reports the reason and the time
anchor rather than silently dropping the claim.

### 4.4 Weekly signals and mathematical specification

For an observed weekly value \(x_t\), the baseline is the EWMA level from weeks
strictly before \(t\). If \(s_{t-1}\) is available,

> rₜ = xₜ − sₜ₋₁,   sₜ = αxₜ + (1 − α)sₜ₋₁.

The default \(\alpha\) is 0.3. A trailing window of at most eight residuals is
used to estimate dispersion. With sample standard deviation \(\hat\sigma_t\),

> zₜ = clip(rₜ / max(σ̂ₜ, 1.0), −10, 10).

The default trend threshold is 1.5. A week is `rising` when \(z_t\ge1.5\),
`falling` when \(z_t\le-1.5\), and otherwise `flat`. It remains
`insufficient_history` for the first observed week, with fewer than four
observed weeks, with fewer than three residual points, or when the current value
is unknown. The implementation can substitute a MAD-based robust scale, but the
method and configuration fingerprint are stored with every trend signal.

The current residual is included in its dispersion window. This bounds the
influence of a single isolated spike; with \(n\) residuals one isolated outlier
cannot exceed approximately \(\sqrt{n}\) before clipping. Unknown weeks neither
update the level nor enter the residual window, so a collection outage cannot
manufacture a decline.

### 4.5 Retrieval and answer assembly

The query parser extracts company names, requested source families, time
language, and whether the question asks for a comparison, explanation, or fact.
Rules or a TF-IDF logistic router choose the retrieval path. BM25 retrieves
lexical passages; the dense interface can use hashing or a semantic encoder;
the graph backend executes parameterized competency queries; and hybrid mode
fuses compatible rankings.

The answer provider receives only selected, time-valid evidence. The default
provider is extractive, which makes experiments reproducible without an API
key. An optional model provider must return claim-level citation markers. A
sentence without a citation is counted as unsupported rather than accepted.
Every answer bundle includes the question, parsed route, ranked citations,
claim assessments, overall state, time window, graph paths, provider provenance,
latency by stage, and an abstention reason or qualification.

### 4.6 Conversational interface

The Streamlit interface exposes the same answer bundle used by evaluation. It
shows evidence state, citation count, unsupported-claim count, total latency,
time window, snapshot anchor, query intent, claim-level state reasons, source
passages, graph paths, and trend signals. The sidebar exposes retrieval and
ablation choices. The final version also includes the competitive positioning
matrix. Selecting a company reveals its PC coordinates, feature coverage, and
largest evidence-linked contributions.

## 5. Competitive positioning from SWOT evidence

### 5.1 Structured feature extraction

The positioning analysis uses ten defined features rather than free-form SWOT
sentences. Strength-side features are documentary evidence depth, source
diversity, repository activity scale, and public hiring scale. Opportunity-side
features are repository growth, hiring growth, and public-voice attention.
Repository volatility is treated as a weakness-side uncertainty signal;
repository decline and hiring contraction are threat-side signals. The labels
describe the analysis role of the feature, not an objective judgment of the
company.

Documentary depth is `log1p` of distinct retained origin clusters. Source
diversity counts represented source types. Public-voice attention is `log1p` of
distinct commentary origins. Repository scale is `log1p` of mean weekly
default-branch commits across the eight observed weeks. Repository growth is
the positive part of the relative change from the first four to the last four
weeks; decline is the magnitude of the negative part. Volatility is the
population standard deviation divided by mean plus one. Hiring features use the
latest and baseline counts only for a comparable complete official career
population.

Each observation stores company, category, SWOT category, feature identifier,
raw value, a plain-language statement, evidence file, record identifiers,
source URLs where available, and a note defining the population. This produced
131 observations for the 18-company cohort.

### 5.2 PCA procedure

Let \(X\) be the company-by-feature matrix. Missing public observations remain
missing during extraction. For PCA, each feature's missing values are replaced
with the observed cohort mean so the company remains visible; the system also
publishes a per-company feature-coverage fraction. Each feature is then
standardized:

> Zᵢⱼ = (Xᵢⱼ − μⱼ) / σⱼ.

The eigendecomposition of \(Z^TZ/n\) produces loadings and component scores.
Features with near-zero cohort variance are removed. Component sign is oriented
deterministically toward strength/opportunity features, but sign has no quality
meaning. The displayed label joins the two largest negative loadings and the two
largest positive loadings. A company's contribution from feature \(j\) to
component \(k\) is \(Z_{ij}v_{kj}\). The three largest absolute contributions
are retained with their evidence.

### 5.3 Discovered axes and interpretation

The analysis discovers:

| Axis | Negative-loading anchor ↔ positive-loading anchor | Explained variance |
|---|---|---:|
| PC1 | public voice + hiring contraction ↔ documentary depth + hiring growth | 25.03% |
| PC2 | repository decline + repository volatility ↔ repository activity + repository growth | 20.66% |

PC1 is not simply “strategy.” Its strongest negative loading is public-voice
attention, followed by hiring contraction; its strongest positive loadings are
documentary depth and hiring growth. This pattern reflects the frozen public
evidence, including which companies had complete comparable hiring histories.
PC2 is more operational: repository decline and volatility oppose repository
scale and growth, with hiring scale and source diversity providing secondary
positive loading.

The zero lines are cohort-centered component scores, not pass/fail thresholds.
Pinecone, Sourcegraph, and Replicate appear on the positive side of PC1 in this
snapshot, while LangChain, Weaviate, and LlamaIndex appear on its negative side.
LangChain and several infrastructure companies are positive on PC2, whereas
Letta, Chroma, and LlamaIndex are negative. These positions should only be read
through the loadings and their source statements. They are not league-table
scores.

Feature coverage ranges from 40% to 100%. Point size and opacity show this
coverage. Mean imputation prevents a missing public job history from pushing a
company to an artificial zero, but it also pulls that feature toward the cohort
center. The visible coverage measure is therefore essential to interpretation.

## 6. Evaluation design

### 6.1 Frozen retrieval studies

The real release corpus contains 45 documents and two 28-question sets. The
first set preserves the original project questions about hiring, activity,
funding, evidence states, and temporal comparisons. Source review assigned a
grade to every question-document pair: 1,260 judgments. Under the strict rubric,
none of the release notes answered those questions. This is a valid result: the
corpus lacked the necessary source types.

The second set was written against named releases before retrieval was run. It
contains ten LangChain, nine LlamaIndex, and nine CrewAI questions. Every
question has exactly one grade-2 source with an exact supporting quotation and
44 grade-0 sources. The same three document retrieval conditions are evaluated
at rank five. Precision@5, Recall@5, reciprocal rank, and nDCG@5 are computed
from actual saved rankings.

Four answer conditions produced 224 bundles across the two studies. A separate
mixed-source follow-up added funding, current job, and weekly repository
evidence and produced 196 additional bundles and three ablations. Because its
component-level rubric differs from the strict release rubric, its numbers are
not merged with the release-fact table.

### 6.2 Graph and schema evaluation

Graph evaluation includes JSON schema validation, RDF serialization, SHACL
conformance, payload identifier and relationship matching in Neo4j, competency
query execution, and offline/live demo parity. This tests whether data survives
the end-to-end path. It does not by itself demonstrate that graph retrieval
improves relevance.

Unit and integration tests cover collectors, deduplication, schemas, historical
series, EWMA scoring, graph export, Cypher/SPARQL, evidence decisions, retrieval
routing, answer bundles, evaluation metrics, pilot analysis, and the new PCA
pipeline. Frozen hashes are retained for important inputs and generated
artifacts.

### 6.3 Exploratory trust pilot

Five participants completed six tasks each, with three tasks in each display
condition. Condition A showed citations. Condition B showed citations plus the
evidence-state and graph-path panels. Assignment order was counterbalanced. The
server recorded elapsed time and confidence on a 1–5 scale.

Tasks required participants to inspect a displayed answer and choose the
evidence state or appropriate action. The objective rubric compared the chosen
state to a source-assisted adjudicated task key. For tasks in which an action
was assessable, the action was scored against the expected answer-or-abstain
behavior. The planned explanation criterion could not be scored because the
interface did not collect a free-text explanation. It is reported as unmeasured,
not as incorrect.

The pilot is exploratory for four reasons: only five participants were used;
different task items appeared across conditions; the same evidence-state
vocabulary was visible to all participants; and no external independent assessor
confirmed the final task key. We report counts and descriptive differences, not
hypothesis tests or causal effects.

### 6.4 Positioning validation

The PCA build is deterministic over hashed frozen inputs. Tests verify that
axes are derived from loadings rather than hard-coded strategic/execution names,
all 18 companies receive coordinates, at least 100 structured observations are
retained, and top feature contributions preserve evidence references. Every
observation validates against `schemas/swot_observation.schema.json`. The SVG,
JSON, CSV, and JSONL outputs are regenerated by one command.

## 7. Results

### 7.1 Release-fact retrieval

| Condition | P@5 | Recall@5 | MRR@5 | nDCG@5 |
|---|---:|---:|---:|---:|
| BM25 | 0.1929 | 0.9643 | 0.8821 | 0.9028 |
| Hashing baseline | 0.1643 | 0.8214 | 0.6530 | 0.6954 |
| Hybrid | 0.1929 | 0.9643 | 0.8196 | 0.8561 |

With one relevant document per query, the maximum possible P@5 is 0.2. BM25
and hybrid found 27 of 28 target documents in the top five; hashing found 23.
BM25 ranked the relevant document earlier than hybrid on average. This result
does not show that lexical retrieval is always superior. It shows that exact
release names and version facts favor a strong lexical baseline and that the
tested hybrid fusion did not improve their ordering.

For the original questions, all three raw document retrievers have zero P@5 and
MRR@5 because every retained release document was grade 0. Recall and nDCG are
undefined, not zero, because there are no positives. Calling this a retriever
failure would be misleading: there was no relevant document to retrieve. The
result instead demonstrates why corpus coverage must be measured before model
comparison.

The separate semantic-encoder closure successfully produced a 384-dimensional
`all-MiniLM-L6-v2` representation over 45 mixed records. It proves the path can
run and records `semantic: true`; it is not substituted into the frozen ranking
table. The live Neo4j closure also ran and returned an `insufficient` answer.
The system records that result instead of converting connectivity into a pass.

### 7.2 Graph and integration results

The 18-company semantic projection validates all 866 nodes and 2,308 edges
against the graph contract. RDF/SHACL validation conforms. The live Neo4j load
matches the payload, and the reproducible demo gives identical company summaries
online and offline. These results answer RQ1 positively at the structural level:
documentary records, job listings, repositories, claims, origin clusters, and
provenance can coexist without losing their source identities.

The study does not establish a graph relevance advantage. On the release-fact
set, graph-only retrieval has zero Recall@5 for the target release documents
because its structured rows do not cite those documents. This is expected from
the graph's coverage and should not be hidden behind a combined score.

### 7.3 Trend and coverage findings

The full historical series contains eight complete GitHub weeks for 17 of 18
companies; Sourcegraph is excluded from that particular series when the public
history does not meet the observation contract. Six company-weeks cross the
z-score threshold in the demo analysis, but each has only one independent
source group. Because an alert requires the evidence policy's corroboration,
the system produces zero corroborated alerts. This is conservative by design.

Historical hiring evidence is more uneven. Complete paired official populations
cover 15 companies, but the intervals differ and several companies require
carefully scoped populations. TrendScout therefore supports bounded comparisons
such as “the complete official list changed from 13 to 14 between these two
dates.” It does not claim a uniform eight-week hiring-growth measure for all 18
companies.

### 7.4 Human pilot

| Display | Responses | Mean time (s) | Median time (s) | Mean confidence |
|---|---:|---:|---:|---:|
| Citations only | 15 | 13.63 | 10.73 | 3.60 |
| Citations + state/path | 15 | 13.07 | 13.43 | 3.73 |

The state/path condition was 0.56 seconds faster on the participant-level mean
difference and 0.13 points higher in mean confidence. Individual differences
varied in both directions, so these values do not establish improvement.

More importantly, final observed state accuracy was 1/30 (3.33%). The expected
action was correct for 1/17 assessable responses (5.88%); 13 responses had no
assessable action key. Evidence explanations were unmeasured for all 30 tasks.
The low accuracy suggests that the state labels or task framing were not clear
enough. The interface should present a short decision rule next to the answer,
use simpler state language, and collect a one-sentence rationale in a larger
follow-up. Confidence alone would have hidden this usability problem.

### 7.5 Competitive positioning

The PCA artifacts include all 18 companies and 131 observations. PC1 explains
25.03% of variance and PC2 explains 20.66%. The combined 45.69% is useful for a
two-dimensional overview but leaves more than half of standardized variance
outside the plot. The matrix should therefore be accompanied by loadings,
coverage, and feature explanations rather than shown alone.

The main value of the matrix is traceability. If a user selects Pinecone, for
example, the interface does not merely display a point. It lists the features
that contribute most to each coordinate, the underlying raw values and
statements, whether a cohort mean was imputed, and the relevant review file or
source URL. This makes disagreement productive: a reviewer can challenge the
population definition or feature transformation instead of arguing about an
opaque quadrant label.

## 8. Discussion

### 8.1 What worked

The strongest project result is the evidence contract. Source type, origin,
time, and coverage survive collection, graph construction, retrieval, answer
assembly, and evaluation. The graph is large enough to exercise real structural
constraints, yet each result is replayable from frozen artifacts. The strict
source review also prevented the system from reporting a flattering retrieval
metric on questions the corpus could not answer.

BM25 performed very well on named release facts and remains a necessary
baseline. The hybrid design is still useful for broader questions, but the
evaluation shows that combining methods does not automatically improve ranking.
Likewise, a semantic model being available does not justify relabeling a
hashing run as semantic.

The PCA feedback produced a useful extension because it connects descriptive
comparison to the same evidence discipline. Instead of manually choosing two
impressive-sounding axes, the system publishes exactly which signals create the
axes and why each company moves.

### 8.2 What did not work yet

The original research questions are broader than the release corpus. They need
paired job histories, dated funding events, independent documentary origins,
and consistent operational windows. The mixed-source round improves coverage
but does not establish all requested temporal or causal claims.

The trust pilot does not support a claim that panels improve user judgment.
Timing and confidence changed only slightly, and the accuracy result is poor.
The system's detailed labels may be technically precise but cognitively heavy.
The next iteration should test plain-language alternatives such as “one source,”
“independently confirmed,” “sources conflict,” “out of date,” and “not enough
evidence.”

The PCA uses a small cohort and feature definitions chosen by the team. Mean
imputation and unequal source coverage affect the geometry. A future analysis
should report sensitivity to feature removal, robust scaling, and alternative
missing-data policies, and should not compare positions across two matrix
versions without a common frozen feature definition.

### 8.3 Threats to validity

**Construct validity.** Commits are not company productivity; job listings are
not hires; documentary attention is not product adoption; a PCA coordinate is
not strategic quality. We restrict labels and keep these distinctions visible.

**Internal validity.** The pilot has no external independent assessor, uses a
small convenience sample, and does not fully separate item effects from display
effects. No causal claim is made.

**External validity.** The cohort focuses on two AI-tooling categories and 18
companies. Results do not generalize to all startups or market periods.

**Measurement validity.** Public sources disappear, feeds have uneven history,
and ATS populations change. Hashes, observation times, population notes, and
unknown values reduce but do not remove this risk.

**Evaluation validity.** The release-fact set is intentionally narrow and has
one relevant document per query. It evaluates known-release lookup, not the
full temporal multi-hop goal. The original-question coverage failure and mixed
study are therefore reported separately.

## 9. Ethics, access, and reproducibility

TrendScout stores organization-level public information. It excludes applicant
data, private profiles, credentials, cookies, and restricted content. LinkedIn
and paid databases are optional and cannot be required by the core demo.
Collectors respect documented public endpoints and preserve access notes.

The system avoids personal or investment recommendations. Job and repository
signals can be misleading when detached from context, so the interface reports
their population and time bounds. The competitive matrix is labeled descriptive
and exploratory. It should not be used to allocate capital, rank employees, or
infer private financial performance.

Reproduction begins with the committed frozen artifacts. The main commands are:

```bash
python -m pytest
python -m analysis build
python -m analysis check
python -m interface --demo --seed-questions --validate
```

Live collection and Neo4j checks require the respective public access and local
database configuration, but the core report results do not require private
credentials. Generated artifacts include input hashes and method provenance.

## 10. Team contributions

The table distinguishes module ownership from shared integration. Repository
commit hashes and account mappings are recorded in
`evaluation/submission/contribution-audit.json` and
`evaluation/submission/contributor-identities.json`.

| Member | Detailed contribution |
|---|---|
| **Sueda Sen** | Research scope and proposal consistency; source and access policy; shared schema and repository conventions; frozen cohort and identity review; news, company, and public-voice collection; replay and origin-aware deduplication; documentary corpus and BM25 baseline; relevance-review and evaluation design; historical coverage follow-up; pilot preparation and grading artifacts; final evidence integration, competitive-positioning specification, report assembly, and quality review. |
| **Mehmet Aksit** | Temporal ontology and property contracts; Neo4j schema, constraints, and loader; RDF and PROV-O export; SHACL shapes and validation; Cypher and SPARQL competency queries; graph/evidence-ledger alignment; live graph acceptance and offline/live parity; joint integration and review of dependency-heavy evidence, graph, evaluation, positioning, and final-demo work. |
| **Vidya Sagar Dudekula** | Greenhouse, Lever, and GitHub API collectors; normalized public job, role, skill, and repository records; pagination, retries, replay, and schema-facing collector tests; access and coverage notes for the collection layer. |
| **Faisal Barkat Khorasi** | Weekly feature pipeline; EWMA and rolling z-score baseline; topic baseline; hashing/dense retrieval infrastructure; query routing and hybrid fusion; conversational answer pipeline; citation, evidence-state, graph-path, and latency display; interface and retrieval tests. |

All members share responsibility for reviewing results, licenses, access limits,
presentation, and the final contribution record. The report does not infer human
annotation or pilot participation from code authorship.

## 11. Team-authored and third-party components

Team-authored code is released under the repository's MIT License. This includes
collectors, schemas, normalization, ontology extensions, graph loaders and
queries, feature construction, evidence decisions, retrieval orchestration,
interface, evaluation, PCA analysis, tests, and project documentation.

| Third-party component or content | Role | License / boundary |
|---|---|---|
| Python, NumPy | runtime and PCA linear algebra | PSF / BSD-3-Clause |
| Requests, feedparser, jsonschema | collection and validation | Apache-2.0 / BSD-2-Clause / MIT |
| RDFLib, pySHACL | RDF and SHACL | BSD-3-Clause / Apache-2.0 |
| Neo4j and Python driver | graph database path | upstream community/commercial terms; driver Apache-2.0 |
| Streamlit | interface | Apache-2.0 |
| sentence-transformers and all-MiniLM-L6-v2 | optional semantic encoder | upstream Apache-2.0/model terms |
| FAISS, Anthropic SDK | optional vector/provider paths | MIT / MIT |
| Public publisher and company content | evidence only | original publisher terms; not relicensed by team MIT license |
| GitHub, Greenhouse, Lever APIs | public operational data | provider terms and rate limits |

The repository license does not grant permission to redistribute cached
publisher text. Public URLs, hashes, derived measurements, and limited quoted
evidence are separated from full cached bodies where possible.

## 12. Conclusion

TrendScout AI demonstrates that a conversational trend system can be built
around evidence discipline rather than fluent synthesis. The project integrates
documents, job listings, and repository observations in a temporal graph;
preserves origin and time; computes transparent weekly signals; compares
retrieval methods on source-reviewed data; and exposes uncertainty in the user
interface.

The evaluation also identifies clear limits. The release corpus cannot answer
the original temporal questions. BM25 is stronger than the tested fusion for
named release facts. The graph is structurally valid but has not demonstrated a
retrieval advantage. The five-person pilot does not show a trust benefit and
reveals serious interpretation problems. These are more useful conclusions than
an unsupported success claim because they define the next experiments.

The final competitive positioning extension turns SWOT evidence into a
reproducible matrix without hiding the assumptions. Its axes are discovered
from the observed feature table, each coordinate is decomposable, and missing
coverage stays visible. This is the direction we would continue: broader
comparable histories, clearer user decisions, independent evaluation, semantic
retrieval scored on appropriate questions, and sensitivity analysis for the
positioning model.

## References

1. W3C. *RDF 1.1 Concepts and Abstract Syntax*. 2014.
   https://www.w3.org/TR/rdf11-concepts/
2. W3C. *PROV-O: The PROV Ontology*. 2013.
   https://www.w3.org/TR/prov-o/
3. W3C. *Shapes Constraint Language (SHACL)*. 2017.
   https://www.w3.org/TR/shacl/
4. Robertson, S., and Zaragoza, H. “The Probabilistic Relevance Framework:
   BM25 and Beyond.” *Foundations and Trends in Information Retrieval*, 2009.
   https://doi.org/10.1561/1500000019
5. Reimers, N., and Gurevych, I. “Sentence-BERT: Sentence Embeddings using
   Siamese BERT-Networks.” EMNLP-IJCNLP, 2019.
   https://arxiv.org/abs/1908.10084
6. Roberts, S. W. “Control Chart Tests Based on Geometric Moving Averages.”
   *Technometrics* 1(3), 1959. https://doi.org/10.1080/00401706.1959.10489860
7. Helms, M. M., and Nixon, J. “Exploring SWOT Analysis — Where Are We Now?”
   *Journal of Strategy and Management* 3(3), 2010.
   https://doi.org/10.1108/17554251011064837
8. Jolliffe, I. T., and Cadima, J. “Principal Component Analysis: A Review and
   Recent Developments.” *Philosophical Transactions of the Royal Society A*,
   2016. https://doi.org/10.1098/rsta.2015.0202

## Appendix A. Primary reproducibility artifacts

| Purpose | Repository artifact |
|---|---|
| Cohort and identities | `data/registry/cohort.json`; `evaluation/cohort-identity-review/` |
| Named sources and policy | `data/registry/named_sources.json`; `docs/source-policy.md` |
| Shared record contract | `schemas/record.schema.json` |
| Evidence-state rules | `docs/evidence-ledger.md`; `interface/evidence.py` |
| Ontology and validation | `ontology/`; `evaluation/cohort-real-graph-integration/` |
| Retrieval qrels and scores | `evaluation/real/`; `evaluation/mixed/` |
| Pilot protocol and results | `evaluation/real/pilot-session/` |
| Historical operations | `evaluation/cohort-history-v2/`; `evaluation/cohort-ats-history/` |
| Competitive positioning | `analysis/`; `evaluation/competitive-positioning/` |
| Contribution evidence | `evaluation/submission/contribution-audit.json` |

## Appendix B. Positioning artifact contract

`swot-observations.jsonl` is the auditable input. `positioning.json` records the
input hashes, feature means and scales, loadings, explained variance, company
coordinates, coverage, and explanations. `positioning.csv` is a compact review
table. `competitive-positioning.svg` is the rendered matrix. Rebuilding the
analysis does not fetch the network and does not modify the frozen evidence.

The following caveats must accompany reuse of the matrix:

1. the cohort contains 18 companies and is exploratory;
2. feature choice and transformations affect loadings;
3. mean imputation retains incomplete companies but does not create evidence;
4. job listings, commits, and attention are proxies, not company value; and
5. quadrant position is not an investment recommendation or Gartner rating.

