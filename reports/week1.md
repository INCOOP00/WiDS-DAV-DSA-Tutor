# Week 1 Report: Harsh (INCOOP00)

> Tables and numbers are great; "I'm not sure why" is a perfectly good answer if you explain what you tried.

## Setup
- LLM provider and model:
  Grok and openai/gpt-oss-120b
- Embedding model:
  
- Levels completed per task (e.g. T0: 1-2-3, T1: 1-2, ...):

## Task 0: First LLM call
- Best hallucination caught (question / LLM answer / correct answer / why it went wrong):
  
    Question:
  > "Can Dijkstra's algorithm handle negative edge weights if there are no negative cycles?" (python scripts/ask.py "..." --no-rag)

    LLM Answer:
  > It said no, and gave a counterexample to show Dijkstra failing. The conclusion was reasonable, but the counterexample was wrong in both runs I tried:
  >
  >Run 1: it gave a 6-vertex graph where s→b→d→t costs 1+2−5 = −2. Dijkstra's output of −2 is the true shortest distance, so nothing fails. The diagram also put the −5 on b→d while the table   put it on d→t.
  >
  >Run 2: it gave a 3-vertex graph (s→A = 2, A→t = 2, s→t = −1). Its own trace ended with "Dijkstra reports dist(t) = –1 (correct)", which contradicts the heading "Dijkstra fails".

  Correct Answer:
  >   Standard Dijkstra is not guaranteed to work with negative edges, even without negative cycles. A real counterexample is s→a = 2, s→b = 3, b→a = −2. Dijkstra settles a with distance 2, then reaches b and finds a path to a of cost 3−2 = 1. But a is already settled, so it keeps 2, while the true distance is 1. For graphs with negative edges and no negative cycles, use Bellman-Ford.

  Why It Went Wrong:
  > The model reproduced the shape of a counterexample (a small graph, a table, a step-by-step trace) without checking that the numbers actually break the algorithm. A failure needs a vertex that is settled and then improved by a later path through a negative edge, and neither graph has that. Because the two runs gave two different wrong graphs, the model isn't recalling a known example. It builds a plausible one each time. The tables and traces make the answer look more reliable than it is, and the correct first paragraph hides the error. A retrieved passage from the knowledge base would give the model a checked explanation to cite instead.
- What changing the system prompt did:
  
  >The system prompt changed how the answer was written, not what the model knew. With "You are a tutor for a first-year student. Use one small example. Max 5 sentences.", the reply was a short paragraph with one worked example ([1,2,4,5,7], target 9, where the left pointer moves once and finds the pair). It followed the limit only loosely: it had 5 lines, but one line held three sentences, so it was about 7 sentences in total. With "You are a pirate.", the reply used pirate language but also grew into a long tutorial with headings, a table of five patterns, C++ code and a section on when the method fails, and it was cut off before the end. That prompt said nothing about length or level, so the model filled the gap. The facts were correct in both replies, so a system prompt controls tone, length and format, and the more specific it is, the more focused the answer.

- *(Level 3)* average latency, tokens per call, temperature experiment:

## Task 1: Corpus and chunking
| | fixed-size | heading-based |
|---|---|---|
| chunks |1858 |1040 |
| min / median / max size |108/1000/1000 |31/974/15775 |

- A badly cut fixed-size chunk and why it would hurt search:
  
> Line 1175, graph/dijkstra.md#f8 (cut in the middle of code): the text starts at v = j;, halfway through the C++ function. It has no function name and no setup, and it ends in an explanation sentence. A search for Dijkstra code could return half a function.

> Line 1177, graph/dijkstra.md#f10 (mixed topics): the text starts at h.push_back(s); and finishes the path-restoring code. It then runs into ## References and the practice links, so a search match would mostly return unrelated links.
- One design decision you made, and why:
  
> I initially assumed all noise sections would sit at the end of an article, with nothing useful after them. That was true for most articles, but a few had useful ## sections after a noise one. So I couldn't just stop at the first noise heading. I added another variable, inside_corr (inside correct), that tracks whether I'm currently inside a correct (non-noise) ## section. It is reset at every ## heading, so each section is judged on its own, and noise in one section doesn't affect the sections after it.

## Task 2: BM25
- Worked example result (your scores for "negative weights"):
- Queries where BM25 worked / failed, and why:
- *(Level 3)* speed before/after, library comparison, best k1/b:

## Task 3: Embeddings
| query | BM25 good? | embeddings good? |
|---|---|---|
| | | |

- When does each win, in your own words?
- *(Level 3)* cache, model comparison:

## Task 4: Benchmark and evaluation
**All questions:**

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 | | | | | |
| dense | | | | | |

**My 10 questions:** (same table)

**5 failures analyzed:**
1.
2.
3.
4.
5.

*(Level 3)* experiment tables (chunking, k1/b, models, hybrid), failure categories with counts, and your recommendation:

## Task 5: RAG with citations
- Summary line from `compare_baseline.py`:
- RAG clearly better (question + why):
- Plain LLM better or equal (question + why):
- RAG failed (question + why):
- *(Level 3)* refusal rate on unanswerable questions, citation faithfulness (x/10), prompt experiments:

## Reflection
- The most surprising thing this week:
- What still feels fuzzy:
- 3 questions for my mentor:
  1.
  2.
  3.
