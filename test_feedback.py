from pathlib import Path

from feedback import repair
from research.experiment import evaluate, load_pool, select
from research.fixtures import TASKS


def test_committed_suite_matches_repair():
    source, trace = repair()
    assert source == Path(__file__).with_name("test_repaired.py").read_text()
    faults = [r for r in trace if r["kind"] == "fault"]
    assert sum(bool(r["before"]) for r in faults) == 5
    assert sum(bool(r["after"]) for r in faults) == 10
    (allowed,) = [r for r in trace if r["kind"] == "allowed"]
    assert allowed["before"] == ["test_error_message_is_exact"]
    assert not allowed["after"]


def test_priority_prevents_replacing_good_detection_with_non_null():
    scores = {"weak": (True, False), "exact": (False, True)}
    assert select(scores, scores, paired=True) == "weak"
    assert select(scores, scores, paired=True, protect=True) == "exact"


def test_same_edit_changes_status_when_contract_changes():
    pool = load_pool("run.jsonl")
    task = next(t for t in TASKS if t.name == "positives")
    for strict in (True, False):
        policies = {
            row["policy"]: row
            for row in evaluate(task, strict, pool)
            if "selected" in row
        }
        chosen = policies["protected"]
        assert chosen["success"] == 1
        assert chosen["rejected_changes"] == (2 if strict else 0)
        assert chosen["caught"] == 2
