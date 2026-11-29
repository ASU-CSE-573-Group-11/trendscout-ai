# TrendScout AI: presenter script

Group 11, Project 5. November 23, 2026. Target: approximately twelve minutes, including browser actions.

Mehmet presents the technical sections, datasets and experimental results. Sueda opens the presentation, explains the problem, operates the live demo and closes. Parentheses are pronunciation notes, not spoken text. Brackets describe actions, not spoken text. Setup commands and Q&A follow the timed script and are not part of the twelve minutes.

## Timing and handoffs

| Clock | Slide | Speaker | Time |
| --- | --- | --- | --- |
| 0:00 | 1 Cover | Sueda | 30 s |
| 0:30 | 2 Problem definition | Sueda | 65 s |
| 1:35 | 3 System architecture | Mehmet | 75 s |
| 2:50 | 4 Evidence rules and trends | Mehmet | 75 s |
| 4:05 | 5 Datasets and preprocessing | Mehmet | 60 s |
| 5:05 | 6 Release lookup experiment | Mehmet | 110 s |
| 6:55 | 7 Preliminary findings | Mehmet | 85 s |
| 8:20 | 8 Demo interface | Sueda | 30 s |
| 8:50 | 9 Live graph demonstration | Sueda | 140 s |
| 11:10 | 10 Plan and responsibilities | Sueda | 50 s |
| 12:00 | Questions | Both | |

The clock is a rehearsal guide. Speak at a comfortable pace, around 110-125 words per minute. Demo time includes clicks and pauses. At 11:10, return to the final slide even if one graph action remains. If ahead of time, pause on a result or let the audience read the graph rather than adding new claims.

## Slide 1: Cover - Sueda

Hi everyone. We're Group 11, and our project is TrendScout AI.

Our team is Sueda Sen, Mehmet Aksit, Vidya Sagar Dudekula, and Faisal Barkat Khorasi. Mehmet will explain the system, and I'll show the demo.

Our question is simple: what evidence supports a claim about a startup?

## Slide 2: Problem definition - Sueda

We collect information from company announcements, job boards, and GitHub. The challenge is understanding what that information actually proves.

For example, a company announces a funding round. A news article and a job description repeat it. These three documents share one original source. Repetition does not make the claim stronger.

The announcement date may differ from when the funding actually closed. And a job listing shows that a company advertised a role, not that it hired someone.

Users should see the source and timing behind a statement. If there is too little evidence, the system explains the limit or leaves the question unanswered.

Mehmet will explain how we built this.

## Slide 3: System architecture - Mehmet

The system follows these five steps.

First, we save each source with its address, observation time, and a content hash. The hash is a fingerprint for spotting repeated content.

Second, the evidence ledger is our record of claims and their support. Rules assign each claim a state before we write an answer.

Third, Neo4j stores the graph, connecting companies to job listings and funding announcements. RDF is an export format, SHACL checks the structure, and Cypher and SPARQL query the connections.

Fourth, the index searches text using BM25, hashing, and hybrid retrieval.

Finally, the demo answer selects source passages and cites them. It can also abstain, meaning it leaves unsupported questions unanswered.

The browser demo uses a saved graph. The database check is a separate step.

## Slide 4: Evidence rules and trends - Mehmet

Four evidence states describe a claim's support.

Emerging means we have one independent origin. Corroborated means two independent origins, or a document plus an operational signal. Two copies of one announcement still count as one origin.

Disputed means the sources disagree. Our rules flag amount differences above ten percent or date differences above seven days.

Stale means newer information has replaced an older observation. Historical facts can remain valid.

EWMA smooths weekly activity to reduce the influence of unusual weeks. The formula gives forty percent weight to this week and sixty percent to the previous level.

The z-score measures how unusual this week is compared with the previous eight weeks. An alert requires a score of at least two, a rising level, and two independent source groups.

## Slide 5: Datasets and preprocessing - Mehmet

We study eighteen companies in agent infrastructure and developer tools, using official pages, job boards, and GitHub.

The full graph has two hundred ninety-four source records and eight hundred sixty-six nodes. The demo has forty-five mixed-source records across five companies, with one hundred seventy nodes.

We standardize names and dates, remove duplicates, and group repeated origins. The release experiment uses a separate set of forty-five documents.

We reviewed hiring histories in pairs for fifteen companies. Three remain open. Cohen's kappa measures agreement between reviewers. Our one point zero score means full agreement in completed rounds, not overall system accuracy.

## Slide 6: Release lookup experiment - Mehmet

Can search find the release document that answers a question?

We test twenty-eight questions against forty-five documents, with one relevant document per question.

BM25 is our keyword search baseline. It finds the correct document in the first five results for twenty-seven of the twenty-eight questions. That gives ninety-six point four percent recall at five. Recall at five asks whether the correct document appears in those five results.

Hashing compares numerical word features. Here, it is a lexical method. It finds twenty-three targets, or eighty-two point one percent recall.

Hybrid combines retrieval signals and also finds twenty-seven targets.

Precision at five measures how many of the first five results are relevant. Since each question has only one relevant document, the maximum is one out of five, or zero point two zero.

BM25 and hybrid score about zero point one nine three. Hashing scores about zero point one six four.

MRR measures how early the correct document appears. BM25 ranks it earlier on average.

These results support release lookup. Evaluating the graph on changes over time needs separate tests.

## Slide 7: Preliminary findings - Mehmet

We have three preliminary findings.

First, we checked evidence coverage for twenty-eight original questions. Fifteen have partial evidence, six support leaving the question unanswered, five concern policy, and two allow limited calculations. This checks coverage, not answer accuracy over time.

Second, our trend run covers seventeen companies. Six company-weeks pass the z-score threshold, but each has only one independent source group. Since alerts require two groups, we produce zero alerts. Trend precision still needs labeled examples.

Third, five people completed six pilot tasks each. Average confidence changes from three point six zero to three point seven three when evidence states and paths are shown. Paths connect claims to supporting records.

Different tasks and four team participants prevent a causal conclusion. Only one of thirty state answers matches the task key. We need clearer explanations.

Sueda will now show the interface.

## Slide 8: Demo interface - Sueda

This is our demo interface. It opens with the search results Mehmet just explained.

Next, I'll show the frozen graph. Frozen means we saved the data at one point in time. We use this saved version so we can repeat the demo with the same information.

[Switch to the prepared browser tab at http://127.0.0.1:8770/demo.html.]

## Slide 9: Live graph demonstration - Sueda

[8:50-9:10. Point briefly to the three retrieval results.]

Here are the three search results: twenty-seven, twenty-three, and twenty-seven correct documents in the top five. These results come from the separate release experiment.

[9:10-9:35. Click Graph or See the graph.]

This graph connects five companies to the evidence we collected. Each node represents an item, such as a company or a job listing. The lines show their connections. The counts cover the whole saved graph.

[9:35-10:00. Select LangChain. Drag empty space, then zoom slightly.]

I'll select LangChain to focus on its connections. I can drag to move around and scroll to zoom. This makes the evidence easier to explore.

[10:00-10:25. Click a job-listing or repository node. Point to its details.]

Clicking a node shows its type and saved text below. Here we can inspect job listings, funding information, and a code repository. A job listing shows an advertised role. It does not confirm a hire.

[10:25-10:45. Click Show claims, then Hide claims.]

These extra nodes show statements from our sources. They help connect a statement to its evidence. I'll hide them again to keep the view clear.

[10:45-11:00. Scroll to Where the evidence sits.]

These bars show how much evidence we saved for each company. A longer bar means more coverage, not faster company growth.

[11:00-11:10. Return to slide 10. If behind schedule, skip the bars.]

## Slide 10: Project plan and responsibilities - Sueda

Next, we will finish labels for questions about changes over time, label trends, and complete the experiments and report.

I worked on the corpus, retrieval, evaluation, and demo preparation. Mehmet worked on the temporal graph, ontology, and database integration. We shared integration and evaluation. Vidya contributed the source collectors, and Faisal contributed activity features and interface modules.

We aim to finish the labels by December second, then the final experiments, team review, and report by December ninth.

Our GitHub repository is linked here. Thank you. We're happy to take questions.

## Likely questions - Mehmet answers technical questions

[Only for Q&A. Not part of the timed script.]


**Does the graph beat BM25?** This release lookup doesn't establish that. BM25 and hybrid find the same twenty-seven targets, and BM25 ranks them earlier on average. We need labeled temporal questions to evaluate the graph's intended advantage.

**Is hashing semantic retrieval?** The scored condition is lexical hashing. A separate MiniLM (mini el em) run exists, but it isn't the condition in this comparison.

**What does kappa one mean?** Agreement within the completed paired annotation rounds. It doesn't prove full-corpus accuracy.

**Why no alerts?** Six company-weeks pass the statistical threshold, but each lacks a second independent origin cluster. Trend precision needs a labeled reference set.

**Did the evidence labels improve trust?** Confidence is descriptively a little higher. The pilot is too small, uses different tasks, and includes team members, so it doesn't establish a causal improvement.

**Is this querying Neo4j as we click?** The web page reads the committed JSON snapshot. A separate command queries Neo4j and compares that graph with the file. We keep those two steps distinct.

**Are job postings hires?** They're observed listings. They don't establish completed hiring or headcount.

## Before the talk: commands and checks - not spoken

Bu bölüm sunum süresine dahil değil. Komutları dersten önce çalıştır. Sunum sırasında yalnızca hazır tarayıcı ve slaytlar arasında geç.

### A. Etkileşimli arayüzü aç - en kısa yol

Terminal'de aşağıdakileri çalıştır ve bu pencereyi açık bırak:

```bash
cd /Users/suedasen/Desktop/Trendscout/trendscout-ai
.venv/bin/python -m http.server 8770 --bind 127.0.0.1 \
  --directory evaluation/mixed/real-graph-integration
```

Tarayıcıda http://127.0.0.1:8770/demo.html adresini aç. Findings kartlarının dolduğunu, Graph bölümünde grafiğin göründüğünü ve LangChain filtresinin çalıştığını kontrol et. Grafikte bir düğüme tıklayınca alttaki açıklama değişmeli. İnternet bağlantısını açık tut: sayfa grafik kütüphanesini ve bazı stilleri CDN'den alıyor.

Port zaten kullanılıyorsa önce mevcut adresi aç. Yanlış sayfa gelirse farklı port kullan:

```bash
.venv/bin/python -m http.server 8780 --bind 127.0.0.1 \
  --directory evaluation/mixed/real-graph-integration
```

Bu durumda tarayıcı adresi http://127.0.0.1:8780/demo.html olur.

### B. Neo4j'yi yeniden doğrula - sunum öncesinde, isteğe bağlı

Yeni bir Terminal penceresinde, proje kökünde çalıştır:

```bash
cd /Users/suedasen/Desktop/Trendscout/trendscout-ai
source .venv/bin/activate
docker compose up -d neo4j
docker compose ps neo4j
python -m graph.neo4j \
  --graph-payload evaluation/mixed/real-graph-integration/graph.json
python -m evaluation.real_graph_demo --live \
  --out evaluation/mixed/real-graph-integration/demo-results.json
```

Bu hazırlığı dersten en az on dakika önce yap. İlk Python doğrulaması bağımlılıkları yüklerken birkaç dakika sürebilir. Docker Desktop açık olmalı. Konteyner yeni başladıysa bağlantıya hazır olduktan sonra son iki komutu çalıştır. Yükleyici kimliğe göre birleştirir, mevcut kayıtları silmez. Kontrol, demoya ait düğüm ve bağlantıları karşılaştırır. Veritabanında başka kayıtlar varsa toplam veritabanı sayıları daha yüksek olabilir.

Yüklemede payload_verified true, payload_node_matches 170 ve payload_edge_matches 466 beklenir. Doğrulama başarılıysa offline_and_live_demo_complete görünür. Sonucu ayrıca kontrol et:

```bash
python - <<'PY'
import json
path = "evaluation/mixed/real-graph-integration/demo-results.json"
with open(path) as handle:
    result = json.load(handle)
print(result["status"], result["live_matches_offline"])
PY
```

Beklenen son değer True. Ardından tarayıcıyı yenile. Sayfadaki eşleşme mesajı bu doğrulamanın kaydıdır; tarayıcı her tıklamada Neo4j'ye sorgu göndermiyor.

### C. Zoom ve prova

Sunum PDF'ini ve demo sekmesini önceden aç. Zoom'da doğru pencereyi paylaştığını kontrol et. Süeda, sekizinci slayttan sonra tarayıcıya geçsin. Mehmet teknik soruları alsın. Konuşma metnini mümkünse ikinci cihazda tut. Son slayda 11:10'da dön.

## Demo fallback - only if needed

If Neo4j cannot be reached but the page works: "I can still show the saved graph. The database check is a separate step, and the interface lets us inspect the same snapshot."

If the graph library or page fails: "I'll use the slide view instead. It summarizes the five companies and the evidence types in our saved graph." Then explain the company list, job listings, funding announcements and repositories on slide nine. Return to slide ten on time.

Do not debug, clear the database, or switch to the larger graph during the presentation.
