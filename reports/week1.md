# Week 1 Report: Harsh (INCOOP00)

> Tables and numbers are great; "I'm not sure why" is a perfectly good answer if you explain what you tried.

## Setup
- LLM provider and model:
  Grok and openai/gpt-oss-120b
- Embedding model:
  
- Levels completed per task (e.g. T0: 1-2-3, T1: 1-2, ...):

## Task 0: First LLM call
- Best hallucination caught (question / LLM answer / correct answer / why it went wrong):
- What changing the system prompt did:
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
