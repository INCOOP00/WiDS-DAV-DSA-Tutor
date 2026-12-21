"""Task 2: keyword search, built from scratch.

Level 1: tokenize + overlap_score  -> "how many question words appear in this chunk?"
Level 2: BM25                      -> the three common-sense rules, as a formula
Level 3: BM25 with a fast matrix version + tuning k1 and b (see task2 Level 3)
"""
from __future__ import annotations

import math
import re
from collections import Counter

import numpy as np

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "of", "to", "in", "on", "for",
    "and", "or", "it", "this", "that", "with", "as", "by", "at", "from", "we", "you", "i",
    "how", "what", "why", "when", "which", "do", "does", "can", "if", "then", "so", "its",
    "there", "their", "these", "those", "will", "would", "should", "into", "than", "not", "but",
    "me", "my", "our", "us", "use", "using",
}


# ----------------------------------------------------------------------------
# Level 1
# ----------------------------------------------------------------------------
def tokenize(text: str) -> list[str]:
    """Turn text into a list of lowercase word tokens.

    - lowercase everything
    - a token is a run of letters/digits (regex [a-z0-9]+); everything else separates tokens
    - drop tokens that are in STOPWORDS
    tokenize("What is the Fenwick tree? O(log n)!") -> ["fenwick", "tree", "o", "log", "n"]
    """
    # TODO (Task 2, Level 1)
    # Hint: re.findall(r"[a-z0-9]+", text.lower()) gives you the words. Then filter out STOPWORDS.
    words= re.findall(r"[a-z0-9]+",text.lower())
    tokens=[]
    for word in words:
        if word not in STOPWORDS:
            tokens.append(word)
    return tokens
    raise NotImplementedError("Task 2 Level 1: tokenize")


def overlap_score(query_tokens: list[str], doc_tokens: list[str]) -> int:
    """The simplest possible search score: how many DISTINCT query words appear in the doc."""
    # TODO (Task 2, Level 1)   Hint: Python sets.
    doc_uniq=set(doc_tokens)
    query_uniq=set(query_tokens)
    score=0
    for token in query_uniq:
        if token in doc_uniq:
            score+=1
    return score
    raise NotImplementedError("Task 2 Level 1: overlap_score")


# ----------------------------------------------------------------------------
# Level 2
# ----------------------------------------------------------------------------
class BM25:
    """BM25 scoring over a list of tokenized documents.

    For a query q and a document d:
        score(q, d) = sum over each query token t of   idf(t) * tf_part(t, d)

        idf(t)      = ln(1 + (N - df(t) + 0.5) / (df(t) + 0.5))       # rule 1: rare words matter more
        tf_part     = tf * (k1 + 1) / (tf + k1 * (1 - b + b * len(d) / avgdl))
                      # rule 2: repeats help, but less and less  (controlled by k1)
                      # rule 3: long documents don't win just by being long (controlled by b)
    where
        N      = number of documents
        df(t)  = number of documents containing t at least once
        tf     = how many times t occurs in d
        avgdl  = average document length (in tokens)
    A query token that appears twice in the query counts twice.
    """

    def __init__(self, k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b

    def fit(self, docs_tokens: list[list[str]]) -> "BM25":
        """Precompute everything that does not depend on the query."""
        # TODO (Task 2, Level 2) Compute and store on self:
        #   self.N         number of documents
        #   self.doc_lens  numpy array with the length (in tokens) of every document
        #   self.avgdl     average document length
        #   self.tfs       list of Counter objects, one per document (collections.Counter(tokens))
        #   self.df        dict: token -> number of documents containing it (count each doc once!)
        #   self.idf       dict: token -> self._idf(df)
        # then `return self` so you can write BM25().fit(docs).

        self.N = len(docs_tokens)
        self.doc_lens= np.array([len(doc) for doc in docs_tokens])
        self.avgdl= self.doc_lens.mean() if self.N>0 else 0.0
        self.tfs= [Counter(doc) for doc in docs_tokens]
        self.df= {}
        for tf in self.tfs:
            for token in tf:
                if token in self.df:
                    self.df[token]+=1

                else:
                    self.df[token]=1

        self.idf={}
        for token in self.df:
            self.idf[token]=self._idf(self.df[token])

        #Level 3 implementation{inverted index: "word/token"->([docs containing the "word"],[number of occurences of "word" in the doc at same index in the left array])}
        self.index: dict[str,list]={}
        for i,doc_counter in enumerate(self.tfs):
            for token,count in doc_counter.items():
                if token not in self.index:
                    self.index[token]=[[i],[count]]
                else:
                    self.index[token][0].append(i)
                    self.index[token][1].append(count)
        for token in self.index:
            self.index[token][0] = np.array(self.index[token][0])
            self.index[token][1] = np.array(self.index[token][1])
        return self
        raise NotImplementedError("Task 2 Level 2: BM25.fit")

    def _idf(self, df: int) -> float:
        # TODO (Task 2, Level 2): rule 1, the idf formula from the class docstring. Use math.log.
        idf = math.log(1 + (self.N - df + 0.5) / (df + 0.5))
        return idf
        raise NotImplementedError("Task 2 Level 2: BM25._idf")

    def score(self, query_tokens: list[str]) -> np.ndarray:
        """Return an array of length N with the BM25 score of every document."""
        # TODO (Task 2, Level 2)
        # scores = np.zeros(self.N)
        # for every token t in the query (skip tokens with no idf, they appear in no document):
        #     for every document i: add  idf(t) * tf * (k1 + 1) / (tf + k1 * (1 - b + b * len_i / avgdl))
        # Start with plain Python loops. Level 3 asks you to make it faster with numpy.
        scores= np.zeros(self.N)
        #for token in query_tokens:
        #    if token in self.idf:
        #        for i in range(self.N):
        #            scores[i]+=self.idf[token]*self.tfs[i][token] * (self.k1 + 1) / (self.tfs[i][token] + self.k1 * (1 - self.b + self.b * self.doc_lens[i] / self.avgdl))

        #Level 3-> Exploiting vectorisation property of numpy arrays
        for token in query_tokens:
            if token not in self.index:
                continue
            doc , doc_counter = self.index[token]
            scores[doc]+=self.idf[token]*doc_counter*(self.k1+1) / (doc_counter+self.k1 * (1-self.b+ self.b * self.doc_lens[doc] / self.avgdl))
        
        return scores

        raise NotImplementedError("Task 2 Level 2: BM25.score")

    def top_k(self, query_tokens: list[str], k: int = 5) -> list[tuple[int, float]]:
        """Indices and scores of the k best documents, best first (ties: lower index first)."""
        # TODO (Task 2, Level 2)
        # Hint: scores = self.score(query_tokens); sort the indices by score, highest first;
        #       for equal scores the smaller index comes first.
        scores = self.score(query_tokens)
        result = []
        for i in range(self.N):
            result.append((i, scores[i]))

        result.sort(key=lambda x: (-x[1], x[0]))

        return result[:k]
        raise NotImplementedError("Task 2 Level 2: BM25.top_k")


# ----------------------------------------------------------------------------
# Wrapper used by the rest of the project (given)
# ----------------------------------------------------------------------------
class BM25Retriever:
    name = "bm25"

    def __init__(self, chunks, k1: float = 1.5, b: float = 0.75):
        self.chunks = chunks
        self.bm25 = BM25(k1, b).fit([tokenize(c.index_text()) for c in chunks])

    def search(self, query: str, k: int = 5):
        """Return [(chunk, score), ...] best first."""
        return [(self.chunks[i], s) for i, s in self.bm25.top_k(tokenize(query), k)]
