"""Replay each shipping suite on the same SRS edits. Run python demo.py [1|2|3]."""

import argparse
import runpy

from feedback import ROOT, failures, repair, variants
from pricing import shipping_cost

STAGES = {
    1: ("Coverage only", "round0_tests/test_pricing.py"),
    2: ("Mutation feedback", "round1_tests/test_pricing.py"),
    3: ("Requirements-driven repair", "test_repaired.py"),
}


def demonstrate(stage):
    title, filename = STAGES[stage]
    path = ROOT / filename
    if stage == 3:
        source, _ = repair()
        if source != path.read_text():
            raise SystemExit("Run python feedback.py to refresh the repaired suite.")
    tests = {
        name: fn
        for name, fn in runpy.run_path(str(path)).items()
        if name.startswith("test_")
    }
    if not tests or failures(tests, shipping_cost):
        raise SystemExit(f"Check the reference suite in {filename}")
    print(f"\n{stage}. {title}  |  {len(tests)} tests pass on the original")
    caught = faults = accepted = allowed = 0
    for rule, kind, function in variants():
        failed = failures(tests, function)
        if kind == "fault":
            faults += 1
            caught += bool(failed)
            result = "CAUGHT" if failed else "MISSED"
        else:
            allowed += 1
            accepted += not failed
            result = "FALSE ALARM" if failed else "ACCEPTED"
        print(f"  {rule['id']:<7} {kind:<8} {result:<12} {rule['shall']}")
        if failed and (kind == "allowed" or rule["id"] in {"MEM-2", "TIER-2"}):
            print(" " * 31 + ", ".join(sorted(failed)))
    print(
        f"  Violations caught {caught}/{faults}  |  Allowed changes accepted {accepted}/{allowed}"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", nargs="?", type=int, choices=STAGES)
    args = parser.parse_args()
    for number in [args.stage] if args.stage else STAGES:
        demonstrate(number)
