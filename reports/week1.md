# Week 1 Report: Harsh (INCOOP00)

> Tables and numbers are great; "I'm not sure why" is a perfectly good answer if you explain what you tried.

## Setup
- LLM provider and model:
  Groq, `openai/gpt-oss-120b`
- Embedding model:
  `sentence-transformers/all-MiniLM-L6-v2` (runs locally, no query prefix)
- Levels completed per task (e.g. T0: 1-2-3, T1: 1-2, ...):
  T0: 1-2-3, T1: 1-2-3, T2: 1-2-3, T3: 1-2-3, T4: 1-2-3, T5: 1-2 (Level 3 not attempted)

## Task 0: First LLM call
- Best hallucination caught (question / LLM answer / correct answer / why it went wrong):

    Question:
  > "Can Dijkstra's algorithm handle negative edge weights if there are no negative cycles?" (python scripts/ask.py "..." --no-rag)

    LLM Answer:
  > It said no, and gave a counterexample to show Dijkstra failing. The conclusion was reasonable, but the counterexample was wrong in both runs I tried:
  >
  > Run 1: it gave a 6-vertex graph where s→b→d→t costs 1+2−5 = −2. Dijkstra's output of −2 is the true shortest distance, so nothing fails. The diagram also put the −5 on b→d while the table put it on d→t.
  >
  > Run 2: it gave a 3-vertex graph (s→A = 2, A→t = 2, s→t = −1). Its own trace ended with "Dijkstra reports dist(t) = –1 (correct)", which contradicts the heading "Dijkstra fails".

    Correct Answer:
  > Standard Dijkstra is not guaranteed to work with negative edges, even without negative cycles. A real counterexample is s→a = 2, s→b = 3, b→a = −2. Dijkstra settles a with distance 2, then reaches b and finds a path to a of cost 3−2 = 1. But a is already settled, so it keeps 2, while the true distance is 1. For graphs with negative edges and no negative cycles, use Bellman-Ford.

  Why It Went Wrong:
  > The model reproduced the shape of a counterexample (a small graph, a table, a step-by-step trace) without checking that the numbers actually break the algorithm. A failure needs a vertex that is settled and then improved by a later path through a negative edge, and neither graph has that. Because the two runs gave two different wrong graphs, the model isn't recalling a known example. It builds a plausible one each time. The tables and traces make the answer look more reliable than it is, and the correct first paragraph hides the error. A retrieved passage from the knowledge base would give the model a checked explanation to cite instead.

- What changing the system prompt did:

  > The system prompt changed how the answer was written, not what the model knew. With "You are a tutor for a first-year student. Use one small example. Max 5 sentences.", the reply was a short paragraph with one worked example ([1,2,4,5,7], target 9, where the left pointer moves once and finds the pair). It followed the limit only loosely: it had 5 lines, but one line held three sentences, so it was about 7 sentences in total. With "You are a pirate.", the reply used pirate language but also grew into a long tutorial with headings, a table of five patterns, C++ code and a section on when the method fails, and it was cut off before the end. That prompt said nothing about length or level, so the model filled the gap. The facts were correct in both replies, so a system prompt controls tone, length and format, and the more specific it is, the more focused the answer.

- *(Level 3)* average latency, tokens per call, temperature experiment:

  > Over 6 calls to `openai/gpt-oss-120b` on Groq, the average latency was 0.61 s, and the average was about 239 tokens per call (1436 in total).
  >
  > At temperature 0 the three answers were nearly identical: two were word-for-word the same and the third differed by one word ("approach" instead of "method"). At 1.0 all three differed, in wording and in the examples they chose. I use temperature 0 for experiments so that changes in a score come from my code, not from random variation.
  >
  > Long answers were cut off mid-sentence because `chat()` has `max_tokens=800`.

## Task 1: Corpus and chunking
| | fixed-size | heading-based (no size rules) | heading-based + size rules (final) |
|---|---|---|---|
| chunks | 1858 | 1040 | 1120 |
| min / median / max size | 108/1000/1000 | 31/974/15775 | 62/1205/7061 |

- A badly cut fixed-size chunk and why it would hurt search:

> Line 1175, graph/dijkstra.md#f8 (cut in the middle of code): the text starts at v = j;, halfway through the C++ function. It has no function name and no setup, and it ends in an explanation sentence. A search for Dijkstra code could return half a function.

> Line 1177, graph/dijkstra.md#f10 (mixed topics): the text starts at h.push_back(s); and finishes the path-restoring code. It then runs into ## References and the practice links, so a search match would mostly return unrelated links.

- One design decision you made, and why:

> I initially assumed all noise sections would sit at the end of an article, with nothing useful after them. That was true for most articles, but a few had useful ## sections after a noise one. So I couldn't just stop at the first noise heading. I added another variable, inside_corr (inside correct), that tracks whether I'm currently inside a correct (non-noise) ## section. It is reset at every ## heading, so each section is judged on its own, and noise in one section doesn't affect the sections after it.


## Task 2: BM25
- Worked example result (your scores for "negative weights"):

  > IDF("negative") = IDF("weights") = ln(1 + (3 − 2 + 0.5)/(2 + 0.5)) = 0.470. Scores for "negative weights" on the 3-document example: D1 = 0.963, D2 = 1.039, D3 = 0.0. D2 wins narrowly: it says "negative" twice, but saturation stops the second mention from doubling the score, and its longer length holds it back. D3 contains neither word, so it scores 0.

- Queries where BM25 worked / failed, and why:

  > **Worked: "fenwick tree prefix sum".** All 5 results come from `fenwick.md`. The query uses the article's own words: "fenwick" and "tree" are in the title added to every chunk, and "sum" appears in the text. A rare word like "fenwick" gets a high weight, so it pulls the right article to the top.
  >
  > **Failed: "how do I order tasks so each comes after the ones it depends on".** None of the results is relevant, and the topological sort article is missing. The top result is the "Practise Problems" link list in `knapsack.md`, which matched only on "tasks" in its URLs. That section should have been dropped as noise, but it wasn't, because `NOISE_HEADINGS` only matches the exact name "practice problems" and this article spells it "Practise". Most of the query is common words, which are removed as stopwords, and it shares no distinctive word with the right article.
  >
  > **Partly failed: "can I paint a graph with two colours".** The top three results come from `tree_painting.md`, which matched on the rare word "paint" but is about painting tree edges. The right article, `bipartite-check.md`, comes only 4th. It matched on the common words "graph" and "two", but it says "bipartite" and "sides", not "paint" or "colours". The text also says "colored", which doesn't match "colours".
  >
  > **Pattern:** BM25 works when the question uses the article's own words and fails when the same idea is described in different words. Queries 2 and 3 are the ones to compare with embeddings in Task 3.
  >
  > For "negative weights" on the real corpus, BM25 ranked D'Esopo-Pape, Bellman-Ford (negative cycle section), Dijkstra, Kruskal and Floyd-Warshall. The Dijkstra chunk says weights must be *non-negative*, so it states the opposite of what the query is after: BM25 counts the word "negative" and can't see the "non-" in front of it.

- *(Level 3)* speed before/after, library comparison, best k1/b:

  > **Speed:** I timed 100 runs of 60 searches each (3 queries × 20 passes) and averaged them. The original version, which loops over every document for every query word, took 4.60 ms per search. After building an inverted index in `fit()` (`word → (doc indices array, tf array)`) and scoring only the documents that contain each word with NumPy, it took 0.28 ms, about 16× faster. The Task 2 tests still pass.
  >
  > **Library comparison:** I compared my BM25 with `rank_bm25.BM25Okapi` on 5 queries, using the same tokens. The top-5 overlap was 5/5, 4/5, 4/5, 5/5, 5/5, with only small rank swaps. The difference is the IDF: mine is `ln(1 + (N − df + 0.5)/(df + 0.5))`, while the library drops the `+ 1` and replaces negative values with 0.25 × the average IDF. For a rare word like "fenwick" the two are nearly the same (4.219 vs 4.204). For the token `1`, which is in 824 of 1120 chunks (74%), mine gives 0.307 and the library 1.379, so the library over-weights a nearly meaningless word. I prefer my version: it decreases smoothly with document count, is never negative, and is the same formula Lucene uses.
  >
  > **Best k1/b:** I tried k1 ∈ {0.9, 1.2, 1.5, 2.0} and b ∈ {0.3, 0.5, 0.75, 1.0} on 20 questions (recall@5). The scores ranged from 0.508 to 0.592, and the default (1.5, 0.75) scored 0.592, which ties for the best. One question is worth about 0.05, so the differences are within noise, and I kept the defaults. The full table is in Task 4.

## Task 3: Embeddings
| query | BM25 good? | embeddings good? |
|---|---|---|
| fenwick tree prefix sum | yes: all 5 results from fenwick.md | yes: all 5 results from fenwick.md |
| how do I order tasks so each comes after the ones it depends on | no: topological sort missing | no: returned scheduling articles (related words, wrong topic) |
| can I paint a graph with two colours | partly: bipartite-check only 4th | partly: bipartite-check 4th, and only as a "Practice problems:" link list |

- When does each win, in your own words?

  > Both found the right article when the query used the article's own words ("fenwick tree prefix sum"). On the two queries that described an idea in everyday words, neither found the right article. BM25 failed because the query shared no distinctive word with it. Embeddings did better at matching related meaning ("tasks" led to scheduling and jobs), but drifted to a nearby topic and could not tell dependency ordering from scheduling, and for the paint query they were pulled by the word "color" in code. So BM25 wins when the exact term is in the question, and embeddings are better for paraphrases, but a small model like MiniLM can still pick the wrong topic. On the benchmark (Task 4), dense also won clearly over BM25 on questions that do not name the algorithm, and BM25 won on a question that used an exact term ("prime numbers").

- *(Level 3)* cache, model comparison:
  - **Cache:** embedding all 1120 chunks took 11.4 s on the first run, and loading the saved matrix took 1.7 s on the second (about 6.7× faster; most of the remaining time is loading the model). The cache file name is built from the model name and the chunk text, so changing either creates a new file. Without that, an old cache would silently return results for the old chunks or the old model.
  - **Model comparison (MiniLM vs bge-small with the query prefix):** bge-small (with its query prefix) scored recall@1 0.37, recall@5 0.67, recall@10 0.86 and MRR 0.62, against 0.42, 0.72, 0.77 and 0.65 for MiniLM. It was a little worse at the top ranks and better at k=10. On 20 questions these gaps are about one question each, so neither model clearly wins. MiniLM stays: it is faster and its embeddings are already cached.
  - **Hybrid (RRF):** on 20 questions it was not better than dense at recall@5 (0.62 vs 0.72), but it was the best at recall@10 (0.81 vs 0.77). Ranks are easier to combine than raw scores because BM25 scores (about 5 to 17) and cosine similarities (0 to 1) have very different ranges.

## Task 4: Benchmark and evaluation
**All questions** (the mentors' 10 plus my 10, so 20 in total; the other students' questions are not in my clone):

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 | 0.24 | 0.53 | 0.59 | 0.63 | 0.51 |
| dense | 0.42 | 0.58 | 0.72 | 0.77 | 0.65 |
| hybrid | 0.34 | 0.55 | 0.62 | 0.81 | 0.61 |

**My 10 questions:** (same table)

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 | 0.10 | 0.43 | 0.43 | 0.48 | 0.38 |
| dense | 0.33 | 0.53 | 0.72 | 0.77 | 0.58 |
| hybrid | 0.18 | 0.53 | 0.58 | 0.77 | 0.50 |

(While checking the misses I found that my gold list for INCOOP00-06 was incomplete: it was missing `sequences/rmq.md`. I fixed the file, and the table above is from after the fix.)

**5 failures analyzed:**
1. **INCOOP00-01 (grid maze, fewest steps, wanted BFS):** BM25 returned unrelated articles (profile DP, tortoise and hare), and dense returned only `min_cost_flow` chunks. The question never says "breadth-first", so there was no word to match, and "smallest number of steps" pulled dense toward cost-flow. Only hybrid got it right.
2. **INCOOP00-02 (list all primes), dense only:** dense returned factorization and Garner's algorithm, which are about primes but not about this task. BM25 found the sieve because the question says "prime numbers", an exact word match. Here BM25 wins.
3. **INCOOP00-04 (longest palindrome, wanted Manacher):** all three retrievers returned `suffix-automaton`. I described a palindrome as "reads the same forwards and backwards", and the article says "palindrome", so there is a synonym gap.
4. **INCOOP00-06 (static range minimum):** the question has 3 gold articles, and every retriever found only `sequences/rmq.md` (the overview). Recall counts all gold articles, so it shows as a miss even though retrieval was reasonable. Partly a labelling choice.
5. **mentors-06 (order tasks by dependency, wanted topological sort):** all three retrievers missed it (BM25: knapsack, Bellman-Ford and LIS; dense: scheduling articles). The question never uses "topological" or "acyclic", so there is a vocabulary gap.

*(Level 3)* experiment tables (chunking, k1/b, models, hybrid), failure categories with counts, and your recommendation:

- **Chunking (heading-based vs fixed-size, 20 questions):**

  | chunking | retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
  |---|---|---|---|---|---|---|
  | heading-based (1120 chunks) | bm25 | 0.24 | 0.53 | 0.59 | 0.63 | 0.51 |
  | heading-based (1120 chunks) | dense | 0.42 | 0.58 | 0.72 | 0.77 | 0.65 |
  | fixed-size (1858 chunks) | bm25 | 0.27 | 0.50 | 0.55 | 0.57 | 0.49 |
  | fixed-size (1858 chunks) | dense | 0.48 | 0.57 | 0.70 | 0.88 | 0.74 |

  Heading-based chunking helped BM25 a little (recall@5 0.59 vs 0.55), but for dense the result is mixed: about the same at recall@5 (0.72 vs 0.70), and fixed-size is better at recall@10 (0.88 vs 0.77) and MRR (0.74 vs 0.65). So heading-based chunks are not clearly better. A possible reason, which I have not tested, is that MiniLM only reads about 256 tokens (roughly 1000 characters) per chunk, so long heading-based chunks (median 1205 characters, up to 7061) are partly cut off, while fixed-size chunks are exactly 1000 characters.
- **k1/b (BM25 recall@5, 20 questions):** scores ranged from 0.508 to 0.592, and the default (1.5, 0.75) scored 0.592, which ties for the best. One question is worth about 0.05, so the differences are within noise and I kept the defaults. The only trend was that a higher b (0.75 to 1.0) did slightly better than a low b (0.3 to 0.5), possibly because my chunks vary a lot in length.

  | k1 \ b | 0.3 | 0.5 | 0.75 | 1.0 |
  |---|---|---|---|---|
  | 0.9 | 0.525 | 0.525 | 0.542 | 0.592 |
  | 1.2 | 0.525 | 0.525 | 0.542 | 0.592 |
  | 1.5 | 0.525 | 0.525 | 0.592 | 0.592 |
  | 2.0 | 0.508 | 0.525 | 0.592 | 0.542 |
- **Embedding models (MiniLM vs bge-small):** bge-small (with its query prefix) scored recall@1 0.37, recall@5 0.67, recall@10 0.86 and MRR 0.62, against 0.42, 0.72, 0.77 and 0.65 for MiniLM. It was a little worse at the top ranks and better at k=10. On 20 questions these gaps are about one question each, so neither model clearly wins. MiniLM stays: it is faster and its embeddings are already cached.
- **Hybrid:** see the main table. Hybrid was not better than dense at recall@5 (0.62 vs 0.72) and MRR (0.61 vs 0.65), but it was the best at recall@10 (0.81 vs 0.77).
- **Failure categories (dense, 8 of 20 questions had recall@5 below 1; from the output, not yet checked chunk by chunk):**
  - Vocabulary gap, where the question describes the task and the article uses a technical name: 4 (mentors-06, mentors-08, INCOOP00-01, INCOOP00-04)
  - Only some of several gold articles found: 2 (mentors-07, INCOOP00-06)
  - Chunks of one article crowd the top 5 (e.g. three Bellman-Ford chunks), so the second article is missing: 1 (mentors-01)
  - Similar but wrong topic (factorization instead of the sieve): 1 (INCOOP00-02)
- **Is the best retriever really better?** Counting questions where one retriever found all its gold articles in the top 5 and the other did not (20 questions): dense beat BM25 on 4 and lost on 1; dense beat hybrid on 4 and lost on 2; hybrid beat BM25 on 2 and lost on 1. Dense over BM25 (4 vs 1) is a reasonable lead but only 5 questions differ, so it is suggestive and not conclusive. Dense over hybrid (4 vs 2) is weaker still.
- **Recommendation:** use dense (MiniLM) as the main retriever, since it wins at recall@1, recall@5 and MRR. Hybrid's higher recall@10 suggests it would work well as a first stage followed by a reranker. Three fixes would help the most: show only a few chunks per article so one article cannot fill the top 5, add variants such as "Practise Problems" and "Practice problems:" to the noise list, and check whether longer chunks are being cut off by the embedding model.

## Task 5: RAG with citations
- Summary line from `compare_baseline.py` (BM25, 10 questions): RAG cited at least one source in 5/10 by the checker (7/10 once odd bracket styles such as `【S2】` and zero-width characters are normalised). 0/10 cited a source that doesn't exist. 3/10 answered "not in my notes". The plain LLM named the correct algorithm on every question, but 8 of its 10 answers were cut off by the token limit. RAG better or equal on 5/10, plain LLM better on 5/10.
- RAG clearly better (question + why): INCOOP00-03 (recomputed subproblems). A short correct answer grounded in `intro-to-dp.md`, the gold note. The plain answer is long and cut off mid-code.
- Plain LLM better or equal (question + why): INCOOP00-07 (strongly connected groups), also 01 and 04. RAG refused because BM25 never retrieved the right note (`graph/strongly-connected-components.md`). The question never uses the words "strongly connected", so keyword search had nothing to match. The plain LLM answered correctly.
- RAG failed (question + why): INCOOP00-09 (many words in one pass). The Aho-Corasick note was not retrieved, so the model answered from the wrong notes (suffix automaton, rolling hash) with valid but unhelpful citations. This is worse than a refusal because it looks grounded. All five weak RAG answers (01, 04, 06, 07, 09) were retrieval misses.
- *(Level 3)* refusal rate on unanswerable questions, citation faithfulness (x/10), prompt experiments:
  - Refusal rate (5 questions the notes can't answer): not attempted.
  - Citation faithfulness (10 cited sentences checked by hand): 8 / 10 supported by the cited note. One is supported but answers a different problem (06, offline DSU instead of the sparse table). One is weak (09, rolling hash only works for equal-length words). An earlier Dijkstra answer also had a mechanism sentence citing [S4][S5] that did not support it, so a valid citation is not always a faithful one.
  - Prompt experiments (one change at a time: remove the "not found" rule; k = 2 and 10): not attempted.

## Reflection
- The most surprising thing this week:
  The plain LLM was right on all 10 of my questions, so RAG's real advantage was grounding and short answers, not correctness. Every weak RAG answer came from retrieval, not from the model. Two other surprises: the LLM's wrong counterexamples looked rigorous, with tables and step-by-step traces, but the numbers did not break the algorithm; and heading-based chunking did not clearly beat plain fixed-size chunks for dense search.
- What still feels fuzzy:
  Three things. Why BM25 refuses on paraphrased questions when the notes are clearly there, since the question never uses the algorithm's name. The difference between a valid and a faithful citation: the checker only confirms that `[S#]` exists, not that the note supports the sentence. And how to choose k and the retriever, since hybrid helped recall@10 but hurt recall@1 and it is unclear whether that holds on a bigger benchmark.
- 3 questions for my mentor:
  1. Should the noise list match variants like "Practise Problems" by pattern instead of exact names, or is it better to keep it short and strict?
  2. `rank_bm25` floors negative IDFs while our formula uses `ln(1 + ...)`. Is there a reason to prefer one when the corpus has many very common tokens like `1`?
  3. MiniLM only reads about 256 tokens, but some of our chunks are thousands of characters long. Should we cap chunk size lower for dense search, and does that explain why fixed-size chunks scored as well as heading-based ones?
