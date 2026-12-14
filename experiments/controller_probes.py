"""Independent, read-only probes for the whitepaper's v7 controller.

Run with Python 3.12:
    python3 -B controller_probes.py /path/to/extracted/AI-Revalidation-v7

Only the pinned controller.py is imported. The scenarios below are reviewer's
diagnostics. They are outside the 96 reported observations. No model, network,
participant, external delivery, clock measurements or file writes are involved.
"""

import argparse
import hashlib
import importlib.util
import math
import random
import sys
from collections import Counter
from pathlib import Path


CONTROLLER_SHA256 = "fd4968c4eed9432123cff9664698debf1d4cbaa64b726e6f4bc11b73ef72c25c"
MIGRATION = dict(cap=60, h1=41, h2=17, hg="yes", a1=24, a2=33, ag="yes", note=0)
ELIGIBLE = dict(MIGRATION, hg="no")
EDGES = (("h.budget", "cap"), ("h.gate", "hg"), ("a.gate", "ag"))


def load_controller(folder):
    path = folder / "controller.py"
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != CONTROLLER_SHA256:
        raise ValueError("This script targets only the reviewed v7 controller.py")
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("reviewed_v7_controller", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    print("Reviewed controller.py SHA-256", digest)
    return module


def cap_probe(v7):
    print("\n1. Missing dependency (deliberate fault injection)")
    print("H takes 58 minutes, A takes 57. Only the cap changes from 60 to 57.")
    for mode, missing in [("full", None), ("selective", None), ("selective", EDGES[0])]:
        engine = v7.Controller(v7.base_rules(), mode, omit=missing)
        before = engine.update(0, MIGRATION)
        after = engine.update(1, dict(MIGRATION, cap=57))
        print(f"  {mode}, omitted edge {missing}: {before} -> {after}")
        assert before == "retire" and after == ("retire" if missing else "offer")
    print("The intact controllers agree. This extra case exposes the seeded fault")
    print("that was invisible on the paper's original trace (Table 10).")


def cue(engine, version, texts=("A", "B"), **overrides):
    options = dict(permission=True, floor_open=True, idle_turns=2)
    options.update(overrides)
    return engine.send(version, texts, **options)


def delivery_probes(v7):
    print("\n2. Local handoff contract (no transport or acknowledgements)")
    engine = v7.Controller(v7.base_rules())
    assert engine.update(0, ELIGIBLE) == "offer"
    assert engine.update(1, ELIGIBLE) == "offer"
    assert cue(engine, 0) is None
    assert cue(engine, 1, permission=False) is None
    assert cue(engine, 1, floor_open=False) is None
    assert engine.cursor == 0
    print("  Stale revision, denied permission and closed floor all block handoff.")
    first = cue(engine, 1)
    retry = cue(engine, 1)  # Imagine the caller lost A after accepting it.
    assert engine.update(2, ELIGIBLE) == "offer"
    second = cue(engine, 2)
    action = engine.update(3, ELIGIBLE)
    empty = cue(engine, 3)
    assert (first, retry, second, action, empty) == ("A", None, "B", "offer", None)
    print(f"  First handoff {first!r}, same-version retry {retry}, next version {second!r}.")
    print(f"  With both cues consumed, update={action}, send={empty}.")
    print("  By design the cursor advances on handoff. A lost cue requires external recovery.")

    engine = v7.Controller(v7.base_rules())
    engine.update(0, ELIGIBLE)
    engine.update(1, dict(ELIGIBLE, a1=26))
    stale_text = cue(engine, 1, ("24 + 33",))
    assert stale_text == "24 + 33"
    print("  Caller violation: old text '24 + 33' is accepted under the current revision")
    print("  even though A is now 26 + 33. The caller must regenerate the text.")

    print("\n3. Two-turn threshold (constructed short opportunity)")
    engine = v7.Controller(v7.base_rules())
    received = []
    for version, (facts, idle) in enumerate([(ELIGIBLE, 0), (ELIGIBLE, 1), (MIGRATION, 2)]):
        decision = engine.update(version, facts)
        result = cue(engine, version, idle_turns=idle)
        received.append((decision, result))
        print(f"  Revision {version}, idle turns {idle}, decision {decision}, handoff {result}")
    assert received == [("offer", None), ("offer", None), ("retire", None)]
    print("  The opportunity closed before delivery was allowed. This is intended behavior.")
    print("  Idle counts are supplied here. A study update need not be one conversational turn.")

    print("\n4. Malformed inputs (robustness gap outside intended types)")
    for invalid in (dict(permission="false"), dict(floor_open="closed"), dict(idle_turns=math.nan)):
        engine = v7.Controller(v7.base_rules())
        engine.update(0, ELIGIBLE)
        result = cue(engine, 0, **invalid)
        print(f"  {invalid!r} releases {result!r}.")
        assert result == "A"
    print("  Require actual booleans and a nonnegative integer idle count at the interface.")


def equality_probe(v7):
    print("\n5. Field equality (custom deterministic rule, outside the paper's base rules)")
    rules = v7.base_rules()

    def sign_rule(get):
        return v7.PASS if math.copysign(1.0, get("offset")) > 0 else v7.FAIL

    rules["h"]["sign"] = sign_rule
    for mode in ("full", "selective"):
        engine = v7.Controller(rules, mode)
        before = engine.update(0, dict(MIGRATION, offset=0.0))
        after = engine.update(1, dict(MIGRATION, offset=-0.0))
        print(f"  {mode}, +0.0 -> -0.0: {before} -> {after}, changed={engine.record['changed']}")
        assert before == "retire" and after == ("offer" if mode == "full" else "retire")
    print("  Both floats are finite and compare equal in Python, but the rule sees the sign.")
    print("  Require rules to treat equal field values alike or strengthen change detection.")


def reference(facts):
    """Table 2, with no calls to controller.py and no previously stored results."""
    def valid(role):
        gate = facts.get(role + "g")
        first, second, cap = (facts.get(key) for key in (role + "1", role + "2", "cap"))
        if gate == "no":
            return False
        if None in (first, second, cap):
            return None
        if first + second > cap:
            return False
        return True if gate == "yes" else None

    team = valid("h")
    if team is True:
        return "retire"
    if team is None:
        return "check"
    return {True: "offer", False: "replan", None: "check"}[valid("a")]


def history(rng, steps):
    """Each snapshot stands alone. Absent keys mean missing evidence, never a delta."""
    absent = object()
    domains = {
        "cap": (54, 56, 57, 58, 60, 65, None, absent),
        "h1": (39, 41, 43, None, absent),
        "h2": (12, 17, 19, None, absent),
        "a1": (22, 24, 27, None, absent),
        "a2": (30, 33, 35, None, absent),
        "hg": ("yes", "no", "?", None, absent),
        "ag": ("yes", "no", "?", None, absent),
        "note": (0, 1, 2, absent),
    }
    current = MIGRATION.copy()
    yield current.copy()
    for _ in range(steps - 1):
        for key in rng.sample(list(domains), rng.choice((0, 1, 1, 2, 3, 8))):
            value = rng.choice(domains[key])
            if value is absent:
                current.pop(key, None)
            else:
                current[key] = value
        yield current.copy()


def stress_probe(v7, seed=20261213, sessions=512, steps=64):
    print("\n6. Post-hoc randomized check of the integer base rules")
    print(f"  Seed {seed}, {sessions} sessions x {steps} snapshots = {sessions * steps}.")
    print("  Every session starts from migration v0. The reference implements Table 2 directly.")
    print("  Histories include absent fields, None, '?', repeated states and batch changes.")
    rng = random.Random(seed)
    discrepancies = Counter()
    classes = Counter()
    for _ in range(sessions):
        engines = {
            "full": v7.Controller(v7.base_rules(), "full"),
            "selective": v7.Controller(v7.base_rules(), "selective"),
        }
        for edge in EDGES:
            engines["selective missing " + "/".join(edge)] = v7.Controller(
                v7.base_rules(), "selective", omit=edge
            )
        for step, facts in enumerate(history(rng, steps)):
            expected = reference(facts)
            classes[expected] += 1
            actual = {name: engine.update(step, facts) for name, engine in engines.items()}
            for name, action in actual.items():
                discrepancies[name] += int(action != expected)
            discrepancies["full vs selective"] += int(actual["full"] != actual["selective"])
    print("  Reference actions", dict(sorted(classes.items())))
    for name, count in discrepancies.items():
        print(f"  {name} discrepancies: {count}")
    assert discrepancies["full"] == discrepancies["selective"] == discrepancies["full vs selective"] == 0
    assert all(discrepancies["selective missing " + "/".join(edge)] > 0 for edge in EDGES)
    print("  Only deliberate omissions cause disagreement in this sampled domain.")
    print("  Counts describe correlated synthetic cases. They cannot establish deployment risk.")


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so checks remain active.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive_folder", type=Path)
    v7 = load_controller(parser.parse_args().archive_folder)
    print("Reviewer diagnostics on v7. No new model inference or live messages.")
    cap_probe(v7)
    delivery_probes(v7)
    equality_probe(v7)
    stress_probe(v7)
    print("\nAll v7 observations above reproduced, including the documented limitations.")


if __name__ == "__main__":
    main()
