# Evaluation & Search Testing Tab
## Beginner-Friendly Guide

This guide explains the **Evaluation & Search Testing** tab of the Indian Citizen Legal Rights Assistant in simple language.

It answers:

- What this tab is for
- What every number and button means
- How search works inside the project
- What BM25, Dense, Hybrid, and Re-ranked mean
- How to run a search test
- How to understand the results
- What Hit Rate, Recall, Precision, MRR, and nDCG mean
- Where the test questions come from
- How the frontend connects to the backend
- What this tab can and cannot prove

---

## 1. The Simple Idea

The chatbot tab answers a citizen's legal question.

The **Evaluation & Search Testing** tab checks whether the search engine can find the correct legal sections before an answer is generated.

Think of it like this:

```text
User question
     |
     v
Search engine looks through stored legal sections
     |
     v
Best matching legal sections are returned
     |
     v
Evaluation checks whether the right sections were found
```

This tab is mainly for:

- Developers
- Testers
- Project managers
- Demonstrations
- Comparing search methods
- Finding search mistakes

It is not mainly a citizen help screen. It is a tool for inspecting and measuring the retrieval system.

---

## 2. Where This Tab Is Located

The tab is created in:

```text
app/static/index.html
```

The browser behavior is implemented in:

```text
app/static/app.js
```

The backend search endpoint is implemented in:

```text
app/api/routes/search.py
```

The backend benchmark endpoints are implemented in:

```text
app/api/routes/evaluation.py
```

The mathematical evaluation code is implemented in:

```text
app/evaluation/retrieval_eval.py
```

The benchmark questions are stored in:

```text
app/evaluation/dataset.py
```

---

## 3. What the Screen Contains

The tab has three main parts:

1. An explanation heading
2. Four performance summary cards
3. A live legal retrieval pipeline tester

The page heading says:

```text
Information Retrieval & RAG Benchmark Dashboard
```

This means the page measures the **information retrieval** part of the RAG system.

### What is information retrieval?

Information retrieval means finding useful documents from a large collection.

In this project, the collection is the legal database containing acts and sections.

For example, if the user asks:

```text
Can traffic police ask to see my driving licence?
```

The search system tries to find sections related to:

- Driving licences
- Producing documents
- Traffic police inspection
- Motor Vehicles Act

The search system must find the correct sections before the answer generator can use them.

---

## 4. The Four Summary Cards

At the top of the tab, the interface displays four cards:

1. Dense-only retrieval
2. BM25 lexical keyword retrieval
3. Hybrid retrieval
4. Legal re-ranker

These cards provide a quick visual comparison of different search approaches.

### Important implementation note

The numbers currently shown on the cards are written directly in the frontend HTML. They are presentation values, not automatically refreshed live values from the backend every time the page opens.

The backend has a separate endpoint that calculates current benchmark values:

```text
GET /api/v1/evaluate/baselines?k=5
```

Therefore, when presenting these cards to a manager, describe them as **displayed benchmark summary values** unless the frontend is changed to load live values from the endpoint.

---

## 5. Card One: Dense-Only Retrieval

The first card represents:

```text
DENSE-ONLY RETRIEVAL
```

It displays a Hit Rate percentage.

### What does dense mean?

Dense retrieval changes text into numbers called vectors. The vector represents the meaning of the text.

For example, these questions have different words but similar meanings:

```text
What documents must I carry while driving?

Can an officer ask me to show my licence and registration?
```

Dense retrieval tries to understand that both questions relate to driving documents.

### How it works in this project

The dense retriever is in:

```text
app/retrieval/dense.py
```

The intended embedding model is:

```text
sentence-transformers/all-MiniLM-L6-v2
```

The system creates vectors for legal sections and for the user query. It compares the vectors to find semantically similar sections.

### What Dense-only is good at

- Different wording with similar meaning
- Natural-language questions
- Questions that do not use exact legal phrases
- Semantic relationships

### What Dense-only may miss

- Exact section identifiers
- Rare legal abbreviations
- Very specific statutory wording
- Cases where exact words are more important than general meaning

---

## 6. Card Two: BM25 Lexical Keyword Search

The second card represents:

```text
BM25 LEXICAL KEYWORD
```

BM25 is a keyword-based search method.

### What does lexical mean?

Lexical means based on the actual words that appear in the query and document.

If the user searches:

```text
Section 185 drunken driving
```

BM25 looks for legal sections containing words such as:

- 185
- drunken
- driving
- alcohol
- penalty

### How it works in this project

The BM25 implementation is in:

```text
app/retrieval/bm25.py
```

The system tokenizes legal text, indexes the tokens, calculates BM25 scores, and returns the sections with the strongest keyword matches.

The title, chapter, body, and section number are included in the indexed text. Exact section-number queries receive an additional boost.

### What BM25 is good at

- Exact section searches
- Statutory terms
- Legal abbreviations
- Names of Acts
- Numbered sections
- Queries containing the same words as the legal corpus

### What BM25 may miss

- Questions using completely different wording
- Implicit meaning
- Synonyms not present in the legal text
- Misspellings or informal phrasing

---

## 7. Card Three: Hybrid Retrieval

The third card represents:

```text
HYBRID (DENSE + BM25)
```

Hybrid retrieval combines both search methods.

### Why combine them?

BM25 is precise with words.

Dense retrieval is flexible with meaning.

Together they provide a balance:

```text
BM25 = exact wording
Dense = similar meaning
Hybrid = exact wording + similar meaning
```

### Formula

The project combines normalized scores approximately like this:

```text
hybrid_score = BM25 weight * normalized BM25 score
              + Dense weight * normalized dense score
```

The default weights are:

```text
BM25 weight  = 0.5
Dense weight = 0.5
```

So the default system gives both methods equal influence.

### Example

Suppose a legal section receives:

```text
Normalized BM25 score  = 0.80
Normalized dense score = 0.60
```

Then:

```text
hybrid score = 0.5 * 0.80 + 0.5 * 0.60
             = 0.70
```

### Why Hybrid usually performs better

A citizen may ask a question in casual language, while the statute uses formal language. Dense retrieval helps connect the meanings, and BM25 helps preserve exact section and keyword matches.

---

## 8. Card Four: Legal Re-Ranker

The fourth card represents:

```text
LEGAL RE-RANKER
```

This measures the quality of the later ranking stage, commonly shown with nDCG.

### What is reranking?

Reranking is a second inspection stage.

The first search stage may return 20 possible sections. The reranker examines those candidates more carefully and chooses the best five.

```text
Database
   |
   v
Retrieve many possible results
   |
   v
Rerank the candidates
   |
   v
Keep the strongest final results
```

### Why not use the expensive reranker on the entire database?

The database may contain many sections. Running a complex model on every section would be slow.

The faster design is:

1. Retrieve a manageable candidate set.
2. Rerank only those candidates.

### Reranker implementation

The code is in:

```text
app/retrieval/reranker.py
```

The intended model is:

```text
cross-encoder/ms-marco-MiniLM-L-6-v2
```

If the model is not available, the project uses a heuristic fallback based on token overlap, exact query matching, and section matching.

### What reranking improves

- Result ordering
- Top-result relevance
- Reduction of loosely related sections
- Selection of the most useful evidence for the answer generator

---

## 9. The Live Legal Retrieval Pipeline Tester

Below the cards is a section called:

```text
Live Legal Retrieval Pipeline Tester
```

This is an interactive tool. It lets you enter a question and inspect the legal sections returned by the search engine.

The tester contains three controls:

1. Query text box
2. Search mode selector
3. Run Retrieval Test button

---

## 10. Query Text Box

The query box contains an example question such as:

```text
Is it legal for traffic police to ask to see my driving licence?
```

You can replace it with any legal search question.

Good test examples include:

```text
What is Section 185 of the Motor Vehicles Act?
```

```text
Can a woman be arrested after sunset in India?
```

```text
Police refused to register my FIR. What should I do?
```

```text
I received a digital arrest video call. Is it real?
```

```text
What can I do if an online shop refuses a refund?
```

### What this test does not do

The tester does not generate the full chatbot response. It only shows the retrieved legal candidates.

This is useful because it separates two questions:

1. Did search find the correct legal evidence?
2. Did the answer generator explain that evidence correctly?

If search finds the wrong section, the answer generator cannot reliably fix the problem.

---

## 11. Search Mode Selector

The selector provides three choices:

- Hybrid (Dense + BM25)
- BM25 Keyword Only
- Dense Vector Only

Each mode shows a different retrieval strategy.

### Hybrid mode

Hybrid mode:

1. Runs BM25.
2. Runs dense retrieval.
3. Combines their scores.
4. Retrieves a larger candidate set.
5. Runs the reranker.
6. Shows the final ranked results.

This is closest to the full production retrieval path.

### BM25 Keyword Only mode

BM25 mode uses only exact and related keyword matching.

Use it when you want to test:

- Section-number searches
- Act names
- Exact legal terms
- Keyword-heavy questions

### Dense Vector Only mode

Dense mode uses only vector similarity.

Use it when you want to test:

- Casual questions
- Meaning-based searches
- Different wording
- Semantic matching

---

## 12. Run Retrieval Test Button

When you click:

```text
Run Retrieval Test
```

the browser sends a request to:

```text
POST /api/v1/search
```

The request looks conceptually like:

```json
{
  "query": "Can police ask to see my driving licence?",
  "mode": "hybrid",
  "top_k": 5
}
```

The backend performs the selected search and sends results back as JSON.

The JavaScript that sends this request is in:

```text
app/static/app.js
```

The route that receives it is in:

```text
app/api/routes/search.py
```

---

## 13. Understanding One Search Result

Each candidate result can contain information such as:

- Rank
- Section number
- Section title
- Act title
- Ministry
- Section text excerpt
- Search score

Example layout:

```text
#1 Section 130: Duty to produce licence
Motor Vehicles Act, 1988
Score: 0.8421

A short excerpt from the legal section appears here.
```

### Rank

Rank tells you the result's position.

```text
#1 = first result
#2 = second result
#3 = third result
```

For a legal assistant, higher-ranked results are normally preferred because they are passed forward as stronger evidence.

### Section number

This identifies the provision inside an Act.

For example:

```text
Section 130
```

The section number is especially important for legal research and exact lookup tests.

### Section title

The title gives a quick description of the provision.

### Act title

This tells you which Act contains the section, such as:

```text
Motor Vehicles Act, 1988
Information Technology Act, 2000
Consumer Protection Act, 2019
```

### Text excerpt

The excerpt lets you inspect whether the returned legal material actually relates to the query.

This is one of the most useful parts of the tester. Do not rely only on a high score. Read the excerpt and confirm that it answers the legal topic.

### Score

The score is an internal ranking value. It is useful for comparing candidates in the same search, but it is not a percentage and not a guarantee of legal correctness.

A score of `0.90` does not mean “90% legally correct.” It means the retrieval system ranked that candidate strongly according to its scoring method.

---

## 14. What Happens After Search

The search tester stops after retrieval and displays candidates.

The full chatbot uses additional stages:

```text
Search candidates
       |
       v
Rerank candidates
       |
       v
Build evidence context
       |
       v
Generate answer
       |
       v
Add citations and disclaimer
```

Therefore, the Evaluation tab is useful for debugging the foundation of the chatbot.

---

## 15. What Is a Benchmark?

A benchmark is a fixed collection of test questions with expected results.

The project benchmark is stored in:

```text
app/evaluation/dataset.py
```

Each benchmark item generally contains:

- An ID
- A category
- A question
- Expected Act
- Expected section numbers
- A reference answer
- Difficulty

Example conceptually:

```json
{
  "question": "What is Section 185 of the Motor Vehicles Act?",
  "expected_act": "Motor Vehicles Act, 1988",
  "expected_sections": ["185"],
  "difficulty": "easy"
}
```

The evaluator runs every search strategy against these questions and compares the returned sections with the expected sections.

### Benchmark categories

The dataset includes categories such as:

- Exact section lookup
- Keyword lookup
- Semantic questions
- Procedures
- Penalties
- Definitions
- Exceptions
- Multi-section questions

### Why use a fixed dataset?

Without fixed questions, it is difficult to know whether a code change improved or damaged search quality.

A benchmark provides a repeatable comparison.

---

## 16. Live Baseline Evaluation Endpoint

The backend exposes:

```text
GET /api/v1/evaluate/baselines?k=5
```

This endpoint runs four pipelines:

1. Dense-only
2. BM25-only
3. Hybrid
4. Hybrid plus reranker

The `k=5` parameter means the evaluator examines the top five results for each question.

The endpoint returns metrics for each mode.

Conceptual response:

```json
{
  "k": 5,
  "baselines": {
    "dense_only": {
      "hit_rate_at_k": 0.78,
      "recall_at_k": 0.72,
      "precision_at_k": 0.28,
      "mrr": 0.65,
      "ndcg_at_k": 0.71
    }
  }
}
```

The exact numbers depend on the current database, index implementation, installed models, and benchmark dataset.

---

## 17. What Does K Mean?

`K` means how many top results are considered.

Examples:

- `K=1`: only the first result
- `K=5`: the first five results
- `K=10`: the first ten results

When the interface says:

```text
Hit Rate @ 5
```

it means:

> Did the correct section appear in the first five results?

The project commonly uses `K=5` for final result quality.

---

## 18. Hit Rate@K

### Simple meaning

Hit Rate asks:

> Did the search find at least one correct section within the first K results?

For one question:

```text
Correct section appears in top K = hit
Correct section does not appear = miss
```

For many questions:

```text
Hit Rate = questions with at least one hit
           -------------------------------
           total questions
```

### Example

Suppose there are 10 benchmark questions.

- 8 questions have at least one correct section in the top five.
- 2 questions do not.

Then:

```text
Hit Rate@5 = 8 / 10 = 80%
```

### Why it matters

Hit Rate is an easy manager-friendly measure. It tells you how often the system finds something useful within the allowed result range.

### Limitation

Hit Rate does not show whether the correct result was first or fifth. Both count as a hit.

---

## 19. Recall@K

### Simple meaning

Recall asks:

> Of all the sections expected for this question, how many did the system find?

Formula:

```text
Recall@K = relevant expected sections retrieved in top K
           -------------------------------------------
           total expected relevant sections
```

### Example

A question expects four relevant sections:

```text
Expected: 2, 9, 43, 66
```

The system retrieves:

```text
2, 9, 12, 30, 43
```

It found three of the four expected sections:

```text
Recall@5 = 3 / 4 = 75%
```

### Why it matters

High recall means the system is not missing important legal provisions.

This matters for questions that require multiple sections, exceptions, penalties, or procedures.

### Limitation in the current implementation

The evaluator compares section numbers and does not always include the Act identity in the match. If two different Acts have the same section number, a result can be counted as correct even if it came from the wrong Act.

---

## 20. Precision@K

### Simple meaning

Precision asks:

> Of the results returned, how many were relevant?

Formula:

```text
Precision@K = relevant retrieved results
              --------------------------
              K
```

### Example

The top five results are returned.

- 3 are relevant.
- 2 are unrelated.

```text
Precision@5 = 3 / 5 = 60%
```

### Why it matters

High precision means the answer generator receives less irrelevant material.

Low precision means the search returns too much noise.

### Difference between precision and recall

```text
Recall asks: Did we find all important material?
Precision asks: How much of what we found is useful?
```

A system can have:

- High recall but low precision: finds many things, including noise.
- High precision but low recall: finds only a few things, but they are useful.
- High precision and high recall: ideal behavior.

### Current implementation detail

The evaluator divides by K. If fewer than K results exist, precision may appear lower because the denominator remains K.

---

## 21. MRR: Mean Reciprocal Rank

MRR means **Mean Reciprocal Rank**.

### Simple meaning

MRR asks:

> How high was the first correct result?

For one question:

```text
Reciprocal rank = 1 / rank of first correct result
```

Examples:

| First correct result | Reciprocal rank |
|---:|---:|
| 1st | 1.00 |
| 2nd | 0.50 |
| 3rd | 0.33 |
| 4th | 0.25 |
| 5th | 0.20 |

MRR averages these values across all benchmark questions.

### Why it matters

Users usually trust and read the first few results. MRR tells us whether the first useful legal section appears early.

### Manager explanation

> MRR measures how quickly the search puts the first correct answer in front of the user.

---

## 22. nDCG@K

nDCG means **Normalized Discounted Cumulative Gain**.

It is a ranking-quality metric.

### Simple meaning

nDCG asks:

> Are the most relevant results near the top, instead of being buried lower down?

It gives more credit when relevant results appear at higher ranks and less credit when they appear lower.

### Example

Ranking A:

```text
1. Relevant
2. Relevant
3. Irrelevant
4. Irrelevant
5. Relevant
```

Ranking B:

```text
1. Irrelevant
2. Irrelevant
3. Relevant
4. Relevant
5. Relevant
```

Both rankings contain three relevant results, but Ranking A is better because the useful sections appear earlier. nDCG reflects that difference.

### Value interpretation

nDCG generally ranges from 0 to 1:

- Close to 1: ranking is close to ideal.
- Close to 0: relevant results are missing or ranked poorly.

### Manager explanation

> nDCG measures whether the search engine places the best legal evidence at the top of the result list.

---

## 23. How to Read All Metrics Together

Do not look at only one number.

Use the metrics together:

| Metric | Main question |
|---|---|
| Hit Rate | Did we find at least one correct section? |
| Recall | Did we find enough of the expected material? |
| Precision | How much of the returned material is relevant? |
| MRR | How early did the first correct section appear? |
| nDCG | Is the overall ordering good? |

### Example interpretation

Suppose a system has:

```text
Hit Rate@5 = 92%
Recall@5   = 88%
Precision@5 = 36%
MRR        = 0.84
nDCG@5     = 0.875
```

A reasonable explanation is:

> The system usually finds at least one correct section and generally places useful sections near the top. However, precision is lower because the search returns additional related sections that may not all be necessary.

This is more accurate than saying “the system is 92% legally correct.” Retrieval metrics do not directly prove legal correctness.

---

## 24. Comparing the Four Pipelines

The evaluator compares these modes:

### Dense-only

```text
Question -> vectors -> semantic similarity -> results
```

### BM25-only

```text
Question -> tokens -> keyword ranking -> results
```

### Hybrid

```text
Question -> BM25 + dense -> score fusion -> results
```

### Hybrid plus reranker

```text
Question -> BM25 + dense -> fusion -> reranker -> final results
```

### Expected behavior

In many legal-search situations:

- Dense-only helps with natural language.
- BM25-only helps with exact law and section names.
- Hybrid improves overall coverage.
- Hybrid plus reranking improves the order of the final results.

These are expectations, not guarantees. The actual benchmark should decide which pipeline performs best on the current dataset.

---

## 25. How to Perform a Good Manual Test

Use this process when demonstrating the tab.

### Test 1: Exact section lookup

Enter:

```text
What is Section 185 of the Motor Vehicles Act?
```

Choose each mode one by one.

Expected observation:

- BM25 should perform well because the section number and Act name are exact.
- Dense search may also find it, but it is not relying primarily on exact matching.
- Hybrid should combine the evidence.

### Test 2: Natural-language question

Enter:

```text
What papers do I need to show if a traffic officer stops me?
```

Expected observation:

- Dense retrieval may help because the wording may differ from the statute.
- BM25 may find documents if terms such as licence or registration appear.
- Hybrid should balance both.

### Test 3: Cyber scam question

Enter:

```text
Someone called me on video and said I am under digital arrest. What is this?
```

Expected observation:

- Query rewriting may add cybercrime and fraud-related terms in the full chatbot path.
- Search should return IT Act or cyber-related sections from the corpus.
- Read the excerpts to confirm that they actually relate to the query.

### Test 4: Consumer problem

Enter:

```text
An online store sent a damaged product and refuses a refund.
```

Expected observation:

- Consumer Protection Act sections should appear.
- Check whether the returned Act and section text match the issue.

### Test 5: Noisy or unrelated question

Enter something unrelated to the legal corpus.

Expected observation:

- Scores may be low.
- Results may be weak or empty.
- The full chatbot should eventually use its evidence threshold and avoid an overconfident answer.

---

## 26. How the Tab Connects to the Backend

The connection path is:

```text
Browser tab
    |
    | POST /api/v1/search
    v
FastAPI search route
    |
    v
Retrieval system
    |
    +--> BM25
    |
    +--> Dense
    |
    +--> Hybrid fusion
    |
    +--> Reranker, for hybrid mode
    |
    v
JSON response
    |
    v
Browser displays candidates
```

### Backend route

The route is:

```text
app/api/routes/search.py
```

It receives a `SearchRequest` containing:

- `query`
- `mode`
- `top_k`
- Optional `act_id`

### Response behavior

For BM25 mode, the route returns BM25 results.

For dense mode, it returns dense results.

For other modes, it runs hybrid retrieval and reranking.

The search response includes the query, selected mode, result list, and hybrid metrics where available.

---

## 27. How the Benchmark Connects to the Backend

The baseline evaluation path is:

```text
GET /api/v1/evaluate/baselines?k=5
    |
    v
RetrievalEvaluator
    |
    v
Benchmark dataset
    |
    v
Run dense, BM25, hybrid, reranked pipelines
    |
    v
Calculate metrics
    |
    v
Return averages
```

The evaluator is not testing only one question. It loops through the complete benchmark dataset and averages the results.

---

## 28. Search Testing Versus Full Chat Testing

These two activities are different.

### Search testing

Checks:

- Which sections were retrieved?
- What scores did they receive?
- Which method found them?
- Was the correct section ranked near the top?

### Full chatbot testing

Checks:

- Was the answer factually supported?
- Were citations present?
- Was the disclaimer present?
- Was the answer understandable?
- Did the system refuse when evidence was insufficient?
- Was the legal advice safe and balanced?

### Why separate them?

If a chatbot answer is wrong, you need to know whether:

1. Search retrieved the wrong evidence.
2. The prompt was wrong.
3. Gemini generated unsupported content.
4. The fallback logic selected the wrong category.
5. The frontend displayed the response incorrectly.

The Evaluation tab mainly helps investigate item 1.

---

## 29. Current Limitations of This Tab

### Summary values are hardcoded

The four visible cards are currently initialized with fixed values in the frontend. They are not automatically loaded from the live evaluator endpoint.

### Search response mismatch

The frontend currently expects fields such as:

```text
total_results
retrieval_latency_ms
```

The search route does not return those fields consistently for every mode. This can cause the tester to fail when it tries to format a missing latency value.

### Ministry field may be absent

The frontend displays `doc.ministry`, but retrieval document dictionaries may not always include ministry. The UI should safely handle missing metadata.

### Section-number matching

The evaluator mainly matches section numbers. The same section number can exist in multiple Acts, so evaluation should compare:

```text
Act identity + section number
```

rather than section number alone.

### Retrieval is not legal verification

A high retrieval score does not prove that the section is current, authoritative, correctly interpreted, or legally applicable to every fact pattern.

### Dataset limitations

The benchmark is manually authored and may not represent all Indian languages, jurisdictions, amendments, or real user behavior.

---

## 30. Simple Explanation for a Manager

You can explain this tab like this:

> The Evaluation & Search Testing tab is our quality-control dashboard for the search engine. The chatbot cannot produce a reliable evidence-based answer unless it first retrieves the right legal sections. The dashboard compares four approaches: semantic vector search, BM25 keyword search, their hybrid combination, and a final reranking stage. The live tester lets us enter a question and inspect which Act sections were returned, in what order, and with what score. The benchmark metrics measure whether the correct sections were found, how much relevant material was found, and whether the best material appeared near the top. This tab measures retrieval quality; it does not by itself prove that a legal answer is correct or that the source text is current.

---

## 31. Short Definitions

### Retrieval
Finding relevant legal sections from the stored database.

### Candidate
A section returned as a possible match for the query.

### Ranking
Ordering candidates from strongest match to weakest match.

### BM25
Keyword-based search.

### Dense search
Meaning-based vector search.

### Hybrid search
BM25 and dense search combined.

### Reranking
A second, more focused ordering stage.

### Benchmark
A fixed list of test questions and expected sections.

### Hit Rate
How often at least one correct section appears in the top results.

### Recall
How much of the expected relevant material was found.

### Precision
How much of the returned material was relevant.

### MRR
How early the first correct result appeared.

### nDCG
How well relevant results were ordered near the top.

### K
The number of top results being considered.

---

## 32. Recommended Demonstration Script

Use this script during a presentation:

1. Open the Evaluation & Search Testing tab.
2. Explain that it tests search before answer generation.
3. Point to Dense-only and explain meaning-based matching.
4. Point to BM25 and explain exact keyword matching.
5. Point to Hybrid and explain that both are combined.
6. Point to the reranker and explain second-stage ordering.
7. Enter:

```text
Can traffic police ask to see my driving licence?
```

8. Run Hybrid search.
9. Show the returned section number, title, Act, text excerpt, and score.
10. Change to BM25 and run the same test.
11. Change to Dense and run the same test.
12. Compare which method puts the most relevant section first.
13. Explain that the benchmark repeats this process across many fixed questions.
14. Explain Hit Rate, Recall, Precision, MRR, and nDCG.
15. Finish by saying that search quality is necessary but does not replace legal review or source verification.

---

## 33. What a Good Result Looks Like

For a question about a driving licence, a good result should have:

- A relevant Motor Vehicles Act section
- The correct section number
- A title related to licence or document production
- Text that actually discusses the user's question
- A strong rank near the top
- A score higher than unrelated candidates

A bad result may have:

- The wrong Act
- An unrelated section with a similar word
- A high score but irrelevant text
- A correct section number from the wrong Act
- Too many unrelated candidates

Always inspect the text excerpt. Scores alone are not enough.

---

## 34. Evaluation Checklist

Before presenting results to a manager, check:

- Is the database populated?
- Are the current legal source files loaded?
- Was ingestion completed?
- Were the indexes built?
- Is the benchmark dataset available?
- Is the API server running?
- Does `/api/v1/health` return healthy?
- Does the search tester return results?
- Does each result show the correct Act?
- Are section numbers correct?
- Are the excerpts relevant?
- Are the benchmark numbers live or hardcoded?
- Are model dependencies installed?
- Are current legal versions verified?

---

## 35. Final Takeaway

The Evaluation & Search Testing tab answers one central question:

> Before the chatbot writes a legal response, did the system find the right legal evidence?

It uses two levels of testing:

1. **Manual testing:** Enter a custom question and inspect returned sections.
2. **Benchmark evaluation:** Run a fixed dataset and calculate retrieval metrics.

The best way to understand the tab is:

```text
Search quality first
Answer quality second
Legal source verification always
```

The tab is an engineering measurement tool. It helps improve retrieval, but its scores should not be confused with legal certainty, legal correctness, or a guarantee that every answer is suitable for a real case.
