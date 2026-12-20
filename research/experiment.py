"""Replay frozen model candidates. No inference or execution of model-written code."""

import ast
import csv
import json
from itertools import permutations
from pathlib import Path

from .fixtures import TASKS
from .predicate import value

ROOT = Path(__file__).resolve().parent
SRS = json.loads((ROOT.parent / "requirements.json").read_text())
ARMS = ("control", "raw", "reminder", "guided")
EDITS = {
    "lowercase": lambda y: y.lower(),
    "reverse": lambda y: y[::-1],
    "pad": lambda y: " " + y,
    "offset_small": lambda y: y + 0.005,
    "prefix": lambda y: "X" + y,
    "drop_first": lambda y: y[1:],
    "offset_large": lambda y: y + 0.1,
}


def outcomes(task, code, outputs):
    (statement,) = ast.parse(code).body
    if not isinstance(statement, ast.Assert):
        raise TypeError(code)
    return tuple(
        bool(
            value(statement.test, {"task": task, "actual": y, "expected": task.target})
        )
        for y in outputs
    )


def load_pool(log):
    rows = [json.loads(line) for line in (ROOT / log).read_text().splitlines()]
    pool = {(r["name"], r["strict"], r["arm"]): r["code"] for r in rows}
    if len(pool) != len(rows) or len(rows) != len(TASKS) * 2 * len(ARMS):
        raise ValueError("Incomplete or duplicate candidate records")
    return pool


def select(scores, order, paired, protect=False):
    # Equal cost per mistaken feedback label. Ties retain the earlier candidate.
    def loss(arm):
        missed_fault, wrong_change = scores[arm]
        return (2 if protect else 1) * int(missed_fault) + int(paired and wrong_change)

    return min(order, key=loss)


def evaluate(task, strict, pool):
    rule = SRS["outputs"][task.kind]
    expected, change, *probes = task.values()
    if EDITS[rule["variation"]](expected) != change:
        raise ValueError("SRS and archived prompt disagree")
    fault = EDITS[rule["violation"]](expected)
    if fault in [expected, change, *probes]:
        raise ValueError("Overlapping output probes")
    candidates = {arm: pool[task.name, strict, arm] for arm in ARMS}
    feedback = {
        arm: outcomes(task, code, [expected, fault, change])
        for arm, code in candidates.items()
    }
    eligible = [arm for arm in ARMS if feedback[arm][0]]
    if not eligible:
        raise ValueError("No reference-passing candidate")
    scores = {
        arm: (fault_ok, change_ok == strict)
        for arm, (_, fault_ok, change_ok) in feedback.items()
    }
    # Under strict rules both edits are faults and both policies use both labels.
    choices = {
        "control": "control",
        "raw": "raw",
        "violations": select(scores, eligible, strict),
        "paired": select(scores, eligible, True),
        "protected": select(scores, eligible, True, not strict),
    }
    for policy, arm in choices.items():
        usable = feedback[arm][0]
        checks = outcomes(task, candidates[arm], probes) if usable else (True,) * 4
        target = (not strict, not strict, False, False)
        yield {
            "name": task.name,
            "family": task.kind,
            "strict": strict,
            "requirement": SRS["strict"]["id"] if strict else rule["id"],
            "policy": policy,
            "selected": arm,
            "usable": int(usable),
            "rejected_changes": checks[:2].count(False),
            "caught": checks[2:].count(False),
            "success": int(usable and checks == target),
            "assertion": candidates[arm],
        }
    # Re-run both selectors under every common candidate order.
    for index, order in enumerate(permutations(ARMS)):
        rank = [a for a in order if a in eligible]
        for policy, paired in [
            ("violations", strict),
            ("paired", True),
            ("protected", True),
        ]:
            arm = select(scores, rank, paired, policy == "protected" and not strict)
            checks = outcomes(task, candidates[arm], probes)
            yield {"order": index, "policy": policy, "success": int(checks == target)}


def run():
    rows = []
    sensitivity = {}
    for log in ["run", "hidden"]:
        pool = load_pool(log + ".jsonl")
        for task in TASKS:
            for strict in (False, True):
                for row in evaluate(task, strict, pool):
                    if "order" in row:
                        key = (log, row["order"], row["policy"])
                        sensitivity[key] = sensitivity.get(key, 0) + row["success"]
                    else:
                        rows.append(dict(log=log, **row))
    with (ROOT / "decisions.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    with (ROOT / "orders.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["log", "order", "policy", "complete"])
        ranks = list(permutations(ARMS))
        for (log, index, policy), count in sensitivity.items():
            writer.writerow([log, " ".join(ranks[index]), policy, count])
    for log in ["run", "hidden"]:
        for policy in ["control", "raw", "violations", "paired", "protected"]:
            subset = [r for r in rows if r["log"] == log and r["policy"] == policy]
            flex = [r for r in subset if not r["strict"]]
            print(
                log,
                policy,
                "usable",
                sum(r["usable"] for r in subset),
                "accepted errors",
                80 - sum(r["caught"] for r in subset),
                "false rejections",
                sum(r["rejected_changes"] for r in flex),
                "flex errors caught",
                sum(r["caught"] for r in flex),
                "success",
                sum(r["success"] for r in subset),
                "flex success",
                sum(r["success"] for r in flex),
            )
        gains = [
            sensitivity[log, i, "paired"] - sensitivity[log, i, "violations"]
            for i in range(24)
        ]
        print("Paired gains over all 24 orders:", gains)
        protected = [
            sensitivity[log, i, "protected"] - sensitivity[log, i, "violations"]
            for i in range(24)
        ]
        print("Protected gains over all 24 orders:", protected)
    return rows


if __name__ == "__main__":
    run()
