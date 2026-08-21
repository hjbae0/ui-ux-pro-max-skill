#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BM25 search for the writing skill (platforms, formulas, tones, formats)."""

import csv
import re
from collections import defaultdict
from math import log
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"
MAX_RESULTS = 3

CSV_CONFIG = {
    "platform": {
        "file": "platforms.csv",
        "search_cols": ["platform", "keywords", "best_for", "hook_rule"],
        "output_cols": [
            "platform", "keywords", "char_limit", "best_length", "hook_rule",
            "structure", "cta_rule", "hashtag_rule", "do", "dont", "best_for",
        ],
    },
    "formula": {
        "file": "formulas.csv",
        "search_cols": ["formula_name", "keywords", "use_case", "best_platforms", "emotion"],
        "output_cols": [
            "formula_name", "keywords", "components", "use_case", "template",
            "emotion", "best_platforms", "source",
        ],
    },
    "tone": {
        "file": "tones.csv",
        "search_cols": ["tone_name", "keywords", "best_for", "voice_traits"],
        "output_cols": [
            "tone_name", "keywords", "voice_traits", "sentence_style",
            "do", "dont", "best_for", "example_openers",
        ],
    },
    "format": {
        "file": "formats.csv",
        "search_cols": ["format_name", "keywords", "best_platforms", "when_to_use"],
        "output_cols": [
            "format_name", "keywords", "structure", "length", "best_platforms",
            "when_to_use", "template", "notes",
        ],
    },
}

AVAILABLE_DOMAINS = list(CSV_CONFIG.keys())

_DOMAIN_KEYWORDS = {
    "platform": [
        "twitter", "tweet", "linkedin", "instagram", "facebook", "threads",
        "tiktok", "youtube", "reddit", "blog", "newsletter", "email", "medium",
        "caption", "subreddit", "substack", "트위터", "엑스", "링크드인",
        "인스타", "페이스북", "틱톡", "유튜브", "레딧", "블로그", "뉴스레터",
        "이메일", "캡션",
    ],
    "formula": [
        "aida", "pas", "fab", "hook", "formula", "proof", "contrarian",
        "cta", "curiosity", "testimonial", "how to", "에이이다", "가이드",
    ],
    "tone": [
        "tone", "voice", "witty", "professional", "casual", "urgent",
        "empathetic", "bold", "playful", "minimal", "스토리", "유머",
        "프로페셔널", "캐주얼", "공감",
    ],
    "format": [
        "thread", "carousel", "launch", "changelog", "waitlist", "hiring",
        "incident", "bio", "poll", "ama", "스레드", "캐러셀", "출시",
        "채용", "프로필", "뉴스레터호",
    ],
}


class BM25:
    def __init__(self, k1=1.5, b=0.75):
        self.k1 = k1
        self.b = b
        self.corpus = []
        self.doc_lengths = []
        self.avgdl = 0
        self.idf = {}
        self.doc_freqs = defaultdict(int)
        self.N = 0

    def tokenize(self, text):
        text = re.sub(r"[^\w\s]", " ", str(text).lower())
        return [w for w in text.split() if len(w) > 1]

    def fit(self, documents):
        self.corpus = [self.tokenize(doc) for doc in documents]
        self.N = len(self.corpus)
        if self.N == 0:
            return
        self.doc_lengths = [len(doc) for doc in self.corpus]
        self.avgdl = sum(self.doc_lengths) / self.N
        for doc in self.corpus:
            for word in set(doc):
                self.doc_freqs[word] += 1
        for word, freq in self.doc_freqs.items():
            self.idf[word] = log((self.N - freq + 0.5) / (freq + 0.5) + 1)

    def score(self, query):
        query_tokens = self.tokenize(query)
        scores = []
        for idx, doc in enumerate(self.corpus):
            score = 0
            doc_len = self.doc_lengths[idx]
            term_freqs = defaultdict(int)
            for word in doc:
                term_freqs[word] += 1
            for token in query_tokens:
                if token in self.idf:
                    tf = term_freqs[token]
                    idf = self.idf[token]
                    denom = tf + self.k1 * (1 - self.b + self.b * doc_len / self.avgdl)
                    score += idf * (tf * (self.k1 + 1)) / denom
            scores.append((idx, score))
        return sorted(scores, key=lambda x: x[1], reverse=True)


def _load_csv(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _search_csv(filepath, search_cols, output_cols, query, max_results):
    if not filepath.exists():
        return []
    data = _load_csv(filepath)
    documents = [" ".join(str(row.get(col, "")) for col in search_cols) for row in data]
    bm25 = BM25()
    bm25.fit(documents)
    ranked = bm25.score(query)
    results = []
    for idx, score in ranked[:max_results]:
        if score > 0:
            row = data[idx]
            results.append({col: row.get(col, "") for col in output_cols if col in row})
    return results


def detect_domain(query):
    query_lower = query.lower()
    scores = {
        domain: sum(1 for kw in keywords if kw in query_lower)
        for domain, keywords in _DOMAIN_KEYWORDS.items()
    }
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "formula"


def search(query, domain=None, max_results=MAX_RESULTS):
    auto = domain is None
    if domain is None:
        domain = detect_domain(query)
    config = CSV_CONFIG.get(domain, CSV_CONFIG["formula"])
    filepath = DATA_DIR / config["file"]
    if not filepath.exists():
        return {"error": f"File not found: {filepath}", "domain": domain}
    results = _search_csv(
        filepath, config["search_cols"], config["output_cols"], query, max_results
    )
    return {
        "domain": domain,
        "query": query,
        "file": config["file"],
        "count": len(results),
        "results": results,
        "auto_detected": auto,
    }


def search_all(query, max_results=2):
    found = {}
    for domain in AVAILABLE_DOMAINS:
        result = search(query, domain, max_results)
        if result.get("count", 0) > 0:
            found[domain] = result
    return found


def _first(result):
    rows = result.get("results") or []
    return rows[0] if rows else {}


def _first_or_fallback(result, fallback_query, domain):
    hit = _first(result)
    if hit:
        return hit
    return _first(search(fallback_query, domain, 1))


def generate_brief(query, platform=None, tone=None, max_results=1):
    """Combine top platform / formula / tone / format hits into a writing brief."""
    platform_q = platform or query
    tone_q = tone or query
    platform_hit = _first_or_fallback(
        search(platform_q, "platform", max_results), "twitter post x", "platform"
    )
    formula_hit = _first_or_fallback(
        search(query, "formula", max_results), "aida launch cta", "formula"
    )
    tone_hit = _first_or_fallback(
        search(tone_q, "tone", max_results), "professional", "tone"
    )
    format_hit = _first_or_fallback(
        search(query, "format", max_results), "single post", "format"
    )

    return {
        "query": query,
        "platform": platform_hit,
        "formula": formula_hit,
        "tone": tone_hit,
        "format": format_hit,
    }


def format_brief(brief):
    p = brief.get("platform") or {}
    f = brief.get("formula") or {}
    t = brief.get("tone") or {}
    fmt = brief.get("format") or {}

    lines = [
        "## Writing Brief",
        f"**Query:** {brief.get('query', '')}",
        "",
        "### Platform",
        f"- Name: {p.get('platform', '(no platform match — ask the user)')}",
        f"- Limit: {p.get('char_limit', 'n/a')}",
        f"- Best length: {p.get('best_length', 'n/a')}",
        f"- Hook: {p.get('hook_rule', 'n/a')}",
        f"- Structure: {p.get('structure', 'n/a')}",
        f"- CTA: {p.get('cta_rule', 'n/a')}",
        f"- Hashtags: {p.get('hashtag_rule', 'n/a')}",
        f"- Do: {p.get('do', 'n/a')}",
        f"- Don't: {p.get('dont', 'n/a')}",
        "",
        "### Formula",
        f"- {f.get('formula_name', '(no formula match)')}: {f.get('components', '')}",
        f"- Use: {f.get('use_case', 'n/a')}",
        f"- Template: {f.get('template', 'n/a')}",
        f"- Emotion: {f.get('emotion', 'n/a')}",
        "",
        "### Tone",
        f"- {t.get('tone_name', '(no tone match)')}: {t.get('voice_traits', '')}",
        f"- Sentences: {t.get('sentence_style', 'n/a')}",
        f"- Openers: {t.get('example_openers', 'n/a')}",
        f"- Don't: {t.get('dont', 'n/a')}",
        "",
        "### Format",
        f"- {fmt.get('format_name', '(no format match)')}: {fmt.get('structure', '')}",
        f"- Length: {fmt.get('length', 'n/a')}",
        f"- Template: {fmt.get('template', 'n/a')}",
        f"- Notes: {fmt.get('notes', 'n/a')}",
        "",
        "### Draft rules",
        "- Write 2-3 labeled options (Proof-led / Story-led / Contrarian).",
        "- Obey the character limit. Strongest line first.",
        "- Do not invent metrics, quotes, or customer names.",
        "- Match the user's language.",
    ]
    return "\n".join(lines)
