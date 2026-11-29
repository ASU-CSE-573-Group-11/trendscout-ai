# Group 11 live demo plan — 23 November 2026

TrendScout AI, Project 5. About 12 minutes on Zoom. One person drives the terminal. Sueda narrates the study. Mehmet narrates the graph.

Rehearsed on this machine the morning of 23 November. Neo4j is currently the clean five-company graph: 170 nodes, 466 relationships. The page is already being served at http://127.0.0.1:8770/demo.html.

The October 28 progress deck is not this demo. Slides come after this run.

## Twelve-minute clock

| Clock | Who | What the audience sees | What to say |
|---|---|---|---|
| 0:00–0:45 | Sueda | Title | Group 11. Evidence-calibrated temporal market intelligence. Members: Sueda Sen, Mehmet Aksit, Vidya Sagar Dudekula, Faisal Barkat Khorasi. |
| 0:45–2:00 | Sueda | Problem | Public signals repeat each other and disagree on dates. The system keeps a claim, its time, and its source separate from the wording of the answer. If the evidence is thin, the answer is qualified or refused. |
| 2:00–3:30 | Mehmet | Architecture | Collectors write normalized records. Claims go into a temporal graph. Passages go into BM25 and a dense index. The answer model is extractive in this demo. It does not choose the evidence state. |
| 3:30–5:00 | Sueda | Data against the proposal | Read the comparison below. Say the misses out loud. |
| 5:00–8:00 | Mehmet | `demo.html` | Scroll the live-match banner, the 170 / 466 counts, and the two charts. |
| 8:00–10:30 | Sueda | Measured findings | Read only the numbers in the findings section. |
| 10:30–11:30 | Mehmet | One fixture question, if time remains | Say that the URLs are the committed fixture, not the 18-company graph. |
| 11:30–12:00 | Sueda | Close | GitHub link. Final report is a separate assignment, due 9 December. |

## Proposal versus what we can defend

The proposal is `TrendScout_AI_Project_Proposal_G11_P5.pdf`. This is the check against that document.

| Proposal | What exists now | Say this |
|---|---|---|
| 15–20 startups in agent infrastructure and developer tools | 18 companies, frozen in `data/registry/cohort.json` | Met |
| Evidence states: emerging, corroborated, stale, disputed | Implemented. The fixture answer below is qualified as emerging. | Met as a mechanism |
| Neo4j, RDF/Turtle, PROV-O, SHACL, Cypher, SPARQL | Built. SHACL passes on the 18-company graph. | Met |
| BM25, hashing dense, graph-only, hybrid, ablations | Four conditions are scored | Met for the lexical comparison |
| Two annotators, agreement reported | Sueda and Mehmet. Cohen's kappa 1.0 on entities and relations in both rounds. | Met |
| Pilot, 5–8 people | 30 of 30 responses. Five people, six tasks each. | Collection met. Do not claim a measured trust effect. |
| 20–40 funding events | 18-company graph has 3 `FundingRound` nodes | Not met |
| 150–300 job observations from Greenhouse and Lever | 147 job-listing nodes, capped at 25 latest unique listings per company. Greenhouse is filled for Browserbase and Sourcegraph only. No Lever board was in the audit. | Partial, and say so |
| 20–35 GitHub repositories | 18 repository nodes, plus weekly history for the cohort | Inside the range at the company level |
| 120–180 news and public-voice documents | The scored release snapshot is 45 documents. The demo page is those five companies. | Smaller than proposed |
| Wikidata and SEC corroboration | Not built | Do not mention it |
| Transformer NER and LDA | Not the running extraction or topic baseline | Do not mention them |
| Dense retrieval with a semantic encoder in the comparison table | The scored `dense` column is hashing. One separate MiniLM run exists: `semantic: true`, 384 dimensions, 45 passages. | Say both facts |
| Higher temporal multi-hop accuracy than the best non-graph baseline | Not measured on the original 28 questions | Do not claim the primary success criterion |
| Trend Precision@5 of at least 0.70 | Not measured | Do not claim it |
| Unsupported claims under 10% and 90% valid evidence | Automatic bookkeeping can print 0.0. That does not prove a source semantically supports the sentence. | Do not treat 0.0 as the success criterion |

Hiring history, separate from the graph: 15 of 18 companies have a paired official job-list population. CrewAI, Replicate, and Weights & Biases do not. A job node is a public listing, not a hire.

## Findings to read

Original 28 project questions, judged against the release corpus: Precision@5 and MRR@5 are 0 for BM25, hashing, and hybrid. The corpus has no passage that establishes those requested facts. Recall@5 is undefined. That is a coverage result.

Separate release-fact lookup, 28 questions, one supporting document each, so Precision@5 cannot exceed 0.2:

| Condition | P@5 | Recall@5 | What it means |
|---|---:|---:|---|
| BM25 | 0.1929 | 0.9643 | 27 of 28 target documents |
| hybrid | 0.1929 | 0.9643 | same 27, ranked later than BM25 |
| hashing dense | 0.1643 | 0.8214 | 23 of 28 |

Graph-only does not cite those release documents, so it does not win this lookup. No graph advantage is established here.

Local latency on the 28-question fixture run is a few milliseconds. The eight-second target is not a meaningful result for the extractive provider.

## Rehearsal, 23 November morning

Every `python -m` command was run from `/Users/suedasen/Desktop/trendscout-ai` with `.venv` active.

| Step | Result |
|---|---|
| `python -m evaluation.real_graph_integration check` | `status: ok` |
| Five-company live demo | `offline_and_live_demo_complete`, `live_matches_offline: true`, 170 / 466 |
| http://127.0.0.1:8770/demo.html | Green banner: live Neo4j matches the committed offline graph. Charts render. LangChain has 24 source-excerpt claims. The right-hand chart shows LangChain with 17 observed records. |
| 18-company load | `payload_verified: true`, 866 nodes, 2,308 edges. Label counts matched the payload only after the database was emptied first. |
| 18-company live demo | `live_matches_offline: true` |
| One hybrid fixture question | Intent `mixed_temporal`, window 14 September 2026 through 2 November 2026, evidence state `emerging`, qualified because the strongest claim has one independent origin. Total latency about 8 ms. Citations use `boards.example.com` and `techcrunch.example.com`. |

The loader merges by id. It does not delete leftover nodes. After the 18-company load, loading the five-company file left the old nodes in Neo4j. The database was cleared and the five-company graph was loaded again, so the room is back at the start of the script.

## Commands for the live run

Terminal A, repository root:

```bash
cd /Users/suedasen/Desktop/trendscout-ai
source .venv/bin/activate
python -m evaluation.real_graph_integration check
docker compose up -d neo4j
```

Empty Neo4j, then load. Do this even if Neo4j is already up.

```bash
python - << 'PY'
from neo4j import GraphDatabase
driver = GraphDatabase.driver("bolt://localhost:7687", auth=("neo4j", "trendscout-dev"))
with driver.session() as session:
    session.run("MATCH (n) DETACH DELETE n")
driver.close()
PY
python -m graph.neo4j --graph-payload evaluation/mixed/real-graph-integration/graph.json
python -m evaluation.real_graph_demo --live --out evaluation/mixed/real-graph-integration/demo-results.json
```

Required strings: `payload_verified: true`, `payload_node_matches: 170`, `payload_edge_matches: 466`, `live_matches_offline: true`. The label block must show `Claim: 45` and `Startup: 5`. A `Claim` count of 294 means the 18-company graph is still in the database.

Terminal B, leave it running:

```bash
cd /Users/suedasen/Desktop/trendscout-ai/evaluation/mixed/real-graph-integration
python -m http.server 8770 --bind 127.0.0.1
```

Open http://127.0.0.1:8770/demo.html. Do not open the file from Finder.

While the page is up, say: these charts describe the frozen snapshot. They are not a ranking. A listing is not a hire. An announcement date is not a funding-event date.

Only if the page has already been shown, and only from the repository root:

```bash
cd /Users/suedasen/Desktop/trendscout-ai
python - << 'PY'
from neo4j import GraphDatabase
driver = GraphDatabase.driver("bolt://localhost:7687", auth=("neo4j", "trendscout-dev"))
with driver.session() as session:
    session.run("MATCH (n) DETACH DELETE n")
driver.close()
PY
python -m graph.neo4j --graph-payload evaluation/cohort-real-graph-integration/graph.json
python -m evaluation.real_graph_demo \
  --graph "$PWD/evaluation/cohort-real-graph-integration/graph.json" \
  --live \
  --out "$PWD/evaluation/cohort-real-graph-integration/demo-results.json"
```

Required: `payload_verified: true`, 866 and 2308, `live_matches_offline: true`, `Startup: 18`, `JobPosting: 147`.

Optional last command, still at the repository root. Skip it if the clock is past 11 minutes.

```bash
python -m interface --demo --question \
  "Which agent-infrastructure startups show both rising GitHub activity and new MLOps hiring during the last eight weeks?" \
  --mode hybrid
```

Say: this replays the committed fixture. It does not query the Neo4j database on screen. The hashing encoder in this command is lexical. The separate sentence-transformer run is one saved answer, not this comparison.

## If a command fails

| What you see | What you do |
|---|---|
| `No module named evaluation` or `No module named interface` | `cd /Users/suedasen/Desktop/trendscout-ai` and run it again |
| `live_matches_offline` is false, or `Claim` is 294 during the five-company load | Run the `DETACH DELETE` block, then load that graph again |
| Docker is down | Show the page. Say the live match was rehearsed this morning. |
| Blank charts | Use http://127.0.0.1:8770/demo.html while Terminal B is still serving |

## Sentences we will not say

- Weekly hiring for CrewAI, Replicate, or Weights & Biases.
- A listing is a hire.
- Temporal accuracy on the original 28 questions has been measured.
- The scored dense column used a sentence transformer.
- Greenhouse or Lever is mapped for all 18 companies.
- The fixture answer is a finding about the real cohort.
- Automatic unsupported-claim rate 0.0 proves the answers are correct.
