# Mutation-feedback demo (Section 6.2)

Illustrative run of the MutGen/MuTAP protocol on one function (`pricing.py`).
Generator: Claude, acting by hand as the LLM. Round 0 = vanilla coverage prompt, written before running mutants.
Round 1 = written after reading the 14 survivor diffs.

Reproduce (Python 3, venv):
    pip install pytest pytest-cov mutmut
    cp round0_tests/test_pricing.py tests/   # or round1_tests/
    pytest -q --cov=pricing --cov-branch
    mutmut run && mutmut results

Results: round 0 = 8 tests, 100%/100% line/branch, 30/44 killed (68.2%);
round 1 = 17 tests, 100%/100%, 43/44 killed (97.7%); survivor mutmut_23 (`>= 500`) is equivalent.
n=1 function, one run, in-sample mutants: illustration only, not a benchmark.
`figures/` holds crops from the cited papers (credit the authors) and rendered captures of the real logs.
# mutation-feedback-demo
# mutation-feedback-demo
# mutation-feedback-demo
# mutation-feedback-demo
