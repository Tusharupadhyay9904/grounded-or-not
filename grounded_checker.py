"""A small, deterministic, zero-dependency grounding checker.

This is a lexical baseline, not a semantic entailment model.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Iterable

_WORD_RE = re.compile(r"[a-z0-9]+(?:['’][a-z0-9]+)?", re.IGNORECASE)
_SENTENCE_RE = re.compile(r"(?<=[.!?])\s+|\n+")
_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
    "in", "is", "it", "of", "on", "or", "that", "the", "this", "to",
    "was", "were", "will", "with", "you", "your",
}
_NEGATIONS = {"not", "never", "no", "cannot", "can't", "won't", "isn't", "aren't"}


def _tokens(text: str) -> list[str]:
    return [m.group(0).lower().replace("’", "'") for m in _WORD_RE.finditer(text)]


def _content_tokens(text: str) -> set[str]:
    return {t for t in _tokens(text) if t not in _STOPWORDS and t not in _NEGATIONS}


def split_claims(answer_text: str) -> list[str]:
    """Split an answer into non-empty sentence-like claims."""
    return [part.strip() for part in _SENTENCE_RE.split(answer_text.strip()) if part.strip()]


def _has_negation(text: str) -> bool:
    words = set(_tokens(text))
    return bool(words & _NEGATIONS)


def _verdict(claim: str, policy_text: str) -> tuple[str, float]:
    claim_terms = _content_tokens(claim)
    policy_terms = _content_tokens(policy_text)
    if not claim_terms:
        return "UNSUPPORTED", 0.0

    overlap = len(claim_terms & policy_terms)
    coverage = overlap / max(len(claim_terms), len(policy_terms))

    # Catch the simple, high-overlap polarity flip: "X is allowed" vs
    # "X is not allowed". This intentionally does not infer general logic.
    if coverage >= 0.60 and _has_negation(claim) != _has_negation(policy_text):
        return "CONTRADICTED", round(coverage, 3)
    if coverage >= 0.80:
        return "SUPPORTED", round(coverage, 3)
    if coverage >= 0.40:
        return "PARTIAL", round(coverage, 3)
    return "UNSUPPORTED", round(coverage, 3)


def check_grounding(
    policy_text: str,
    answer_text: str,
    required_facts: Iterable[str] | None = None,
) -> dict:
    """Return per-claim verdicts and any required facts absent from the answer."""
    claims = split_claims(answer_text)
    results = []
    for claim in claims:
        verdict, score = _verdict(claim, policy_text)
        results.append({"claim": claim, "verdict": verdict, "coverage": score})

    missing = []
    answer_terms = _content_tokens(answer_text)
    for fact in required_facts or ():
        fact_terms = _content_tokens(fact)
        if not fact_terms or not fact_terms.issubset(answer_terms):
            missing.append(fact)

    return {
        "claims": results,
        "missing_required_facts": missing,
        "overall": (
            "UNSUPPORTED" if any(x["verdict"] in {"UNSUPPORTED", "CONTRADICTED"} for x in results)
            else "PARTIAL" if any(x["verdict"] == "PARTIAL" for x in results)
            else "SUPPORTED" if results else "NO_CLAIMS"
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Check answer claims against a reference policy.")
    parser.add_argument("--policy-file", required=True, help="UTF-8 text file containing the reference policy")
    parser.add_argument("--answer-file", required=True, help="UTF-8 text file containing the AI answer")
    parser.add_argument(
        "--required", action="append", default=[], metavar="FACT",
        help="Required fact that must appear in the answer (may be repeated)",
    )
    args = parser.parse_args()

    policy = Path(args.policy_file).read_text(encoding="utf-8")
    answer = Path(args.answer_file).read_text(encoding="utf-8")
    print(json.dumps(check_grounding(policy, answer, args.required), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
