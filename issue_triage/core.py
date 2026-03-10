from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from typing import Any, Iterable


_WORD_RE = re.compile(r"[a-zA-Z0-9_]{2,}")


@dataclass(frozen=True)
class Issue:
    idx: int
    issue_id: str
    title: str
    body: str

    @property
    def text(self) -> str:
        return f"{self.title}\n\n{self.body}".strip()


LABEL_RULES: dict[str, list[str]] = {
    "bug": ["bug", "crash", "error", "exception", "stacktrace", "traceback", "regression"],
    "docs": ["docs", "documentation", "readme", "typo"],
    "feature": ["feature", "enhancement", "request", "support", "add"],
    "question": ["question", "how do i", "help", "usage", "is it possible"],
    "security": ["security", "vulnerability", "cve", "xss", "csrf", "injection", "rce"],
    "performance": ["performance", "slow", "latency", "memory", "cpu", "optimize"],
}


def _coerce_issues(payload: Any) -> list[Issue]:
    if isinstance(payload, dict) and "issues" in payload:
        raw = payload["issues"]
    else:
        raw = payload

    if not isinstance(raw, list):
        raise ValueError("Input must be a JSON array or an object with an 'issues' array")

    issues: list[Issue] = []
    for i, item in enumerate(raw):
        if not isinstance(item, dict):
            continue
        issue_id = str(item.get("id", item.get("number", i)))
        title = str(item.get("title", "")).strip()
        body = str(item.get("body", item.get("description", ""))).strip()
        if not title and not body:
            continue
        issues.append(Issue(idx=i, issue_id=issue_id, title=title, body=body))

    if not issues:
        raise ValueError("No usable issues found in input")
    return issues


def suggest_labels(issue: Issue) -> list[str]:
    text = issue.text.lower()
    labels: list[str] = []
    for label, needles in LABEL_RULES.items():
        if any(n in text for n in needles):
            labels.append(label)
    return labels


def _tokenize(text: str) -> list[str]:
    return _WORD_RE.findall(text.lower())


def _build_tfidf_vectors(texts: list[str]) -> list[dict[str, float]]:
    # Document frequency
    docs_tokens = [set(_tokenize(t)) for t in texts]
    df: Counter[str] = Counter()
    for toks in docs_tokens:
        df.update(toks)

    n = len(texts)

    def idf(term: str) -> float:
        # Smooth IDF
        return math.log((n + 1) / (df[term] + 1)) + 1.0

    vectors: list[dict[str, float]] = []
    for t in texts:
        toks = _tokenize(t)
        tf = Counter(toks)
        length = sum(tf.values()) or 1
        vec: dict[str, float] = {}
        for term, count in tf.items():
            vec[term] = (count / length) * idf(term)
        vectors.append(vec)

    return vectors


def _cosine_sparse(a: dict[str, float], b: dict[str, float]) -> float:
    if not a or not b:
        return 0.0
    # dot
    if len(a) > len(b):
        a, b = b, a
    dot = sum(v * b.get(k, 0.0) for k, v in a.items())
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return dot / (na * nb)


def find_duplicates(issues: Iterable[Issue], threshold: float = 0.55, top_k: int = 20) -> list[dict[str, Any]]:
    issues = list(issues)
    texts = [i.text for i in issues]
    vecs = _build_tfidf_vectors(texts)

    pairs: list[tuple[float, int, int]] = []
    n = len(issues)
    for a in range(n):
        for b in range(a + 1, n):
            score = float(_cosine_sparse(vecs[a], vecs[b]))
            if score >= threshold:
                pairs.append((score, a, b))

    pairs.sort(reverse=True, key=lambda t: t[0])
    pairs = pairs[:top_k]

    out: list[dict[str, Any]] = []
    for score, a, b in pairs:
        ia, ib = issues[a], issues[b]
        out.append(
            {
                "score": round(score, 3),
                "a": {"id": ia.issue_id, "title": ia.title},
                "b": {"id": ib.issue_id, "title": ib.title},
            }
        )
    return out


def analyze_issues(payload: Any, *, threshold: float = 0.55, top_k: int = 20) -> dict[str, Any]:
    issues = _coerce_issues(payload)

    duplicates = find_duplicates(issues, threshold=threshold, top_k=top_k)
    labeled = [
        {
            "id": i.issue_id,
            "title": i.title,
            "labels": suggest_labels(i),
        }
        for i in issues
    ]

    label_counts: dict[str, int] = {}
    for row in labeled:
        for lab in row["labels"]:
            label_counts[lab] = label_counts.get(lab, 0) + 1

    return {
        "issue_count": len(issues),
        "duplicate_suggestions": duplicates,
        "label_suggestions": labeled,
        "label_counts": dict(sorted(label_counts.items(), key=lambda kv: (-kv[1], kv[0]))),
        "params": {"threshold": threshold, "top_k": top_k},
    }
