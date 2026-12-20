# Requirements-driven mutation feedback

A test should catch a missing product and accept a reordered product list when the contract allows any order. This demo uses both kinds of evidence to repair a shipping test suite and to select among archived LLM-generated assertions.

[Research paper](paper/paper.pdf) · [Typst source](paper/paper.typ) · [Structured SRS](requirements.json) · [Shipping trace](research/shipping.json)

## Run from the repository root

Use Python 3.12 and pytest. All model outputs are archived. Replay runs offline with no inference.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install pytest==9.2.0
python feedback.py
python -m pytest -q
python -m research.experiment
```

The first script regenerates test_repaired.py and research/shipping.json. The experiment regenerates research/decisions.csv and research/orders.csv. The full pytest run covers the two original rounds, the repaired suite and regression checks. To run only the 21 repaired tests, use `python -m pytest -q test_repaired.py`.

## Shipping demonstration

1. Read the ten rules in requirements.json. Each gives a witness input, expected price or exception, and a reviewed source substitution. VAL-1 also allows an alternative error message. The SRS contains executable source fragments and should be reviewed like Python code.
2. feedback.py applies one edit at a time in memory. It checks the named witness and evaluates all ten SRS examples. The original 17-test suite catches five violations and rejects the valid wording change.
3. The repair excludes the reviewed exact-message assertion while retaining exception-type checks. It adds five assertions using expected values supplied by the SRS. It verifies each result against the reference and all 11 edits before writing the generated suite.
4. Inspect MEM-2 in research/shipping.json. The faulty implementation charges EUR 13.50 for an express member order that should cost EUR 11.50. The generated test_mem_2 catches it.

The SRS and mutation plans were written with Codex. The runtime uses deterministic transformations and templates. The in-sample replay illustrates the mechanism. Each rule covers one example. Passing every example provides limited evidence about other inputs.

## Candidate selection study

The original Qwen2.5-Coder-0.5B-Instruct Q4_K_M logs are research/run.jsonl and research/hidden.jsonl. Each contains 160 prompts, completions and usage records. The second setting hides the starting non-null check. The package interprets assertion predicates over fixture outputs using a restricted syntax tree walker.

The experiment uses four candidates in a fixed order per function and contract. The labels control and raw refer to individual candidates. Violations, paired and protected refer to the three selectors called violations only, equal weighting and priority in the paper. All three selectors use the same pool. For flexible contracts, protected prioritizes detecting an invalid change and then accepting a permitted variation. Under exact contracts both changes are violations. The evaluation outputs are withheld from selection.

| Starting test | Selector | Allowed outputs rejected | Content errors caught | Complete cases |
|---|---|---:|---:|---:|
| Shown | Violations only | 16/40 | 34/40 | 29/40 |
| Shown | Equal weighting | 6/40 | 28/40 | 31/40 |
| Shown | Priority | 12/40 | 34/40 | 31/40 |
| Hidden | Each selector | 30/40 | 40/40 | 25/40 |

The two output counts cover flexible rules. Complete cases include both contracts. See decisions.csv for each selected assertion and orders.csv for all 24 tie orders. The priority rule was developed after examining the equal-weight results. Both gains in the default order come from list-order examples.

## Original coverage and mutation example

The original files remain in pricing.py, round0_tests, round1_tests, figures and logs. The archived coverage suite killed 30/44 mutmut mutants. The feedback suite killed 43/44. These totals concern a different set of mutants from the 11 SRS edits. Run either suite with `python -m pytest -q round0_tests` or `python -m pytest -q round1_tests`.

## Paper build

With the Typst 0.15.2 Python package installed, run the following from the repository root.

```sh
python -c "import typst; typst.compile('paper/paper.typ', output='paper/paper.pdf')"
```
