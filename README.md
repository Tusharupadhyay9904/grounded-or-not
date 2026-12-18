# Grounded or not

A tiny, deterministic, zero-dependency Python baseline for checking whether answer
claims overlap with a reference policy. It uses token overlap, not an LLM or paid API.

## Files

- `grounded_checker.py`: `check_grounding()` function, sentence splitter, and CLI.
- `test_grounded_checker.py`: built-in `unittest` tests.

## Run it

Requires Python 3.10+ and only the Python standard library.

```bash
python -m unittest -v
```

Create two UTF-8 text files, for example `policy.txt` and `answer.txt`, then run:

```bash
python grounded_checker.py --policy-file policy.txt --answer-file answer.txt
```

Check for required facts as well (repeat `--required` for each fact):

```bash
python grounded_checker.py --policy-file policy.txt --answer-file answer.txt \
  --required "within 30 days" --required "with a receipt"
```

The CLI prints JSON with each claim, its verdict, a rough coverage score, missing
required facts, and an overall verdict.

## Example cases

Using the policy `Customers may return unused items within 30 days with a receipt.`

| Case | Answer | Expected |
|---|---|---|
| Supported | Customers may return unused items within 30 days with a receipt. | SUPPORTED |
| Partial | Customers may return items within 30 days. | PARTIAL |
| Unsupported | We offer free international shipping. | UNSUPPORTED |
| Contradiction (stretch) | Customers may not return unused items within 30 days with a receipt. | CONTRADICTED |
| Off-topic (stretch) | The moon is made of cheese. | UNSUPPORTED |

## Where this checker gets it wrong

This is a lexical heuristic. It can mark a paraphrase as unsupported when it uses
different words, or mark a claim as supported just because it repeats policy words
while changing their meaning. Its contradiction check only catches a simple negation
flip when most claim terms overlap. It does not understand numbers, dates, exceptions,
scope, or multi-sentence reasoning.

## One concrete next improvement

Add a small, explicit rule layer for numeric and date constraints. For example, detect
numbers and units in a claim and flag a mismatch when the policy states a different
limit. This would address a common policy-grounding failure without adding dependencies.
