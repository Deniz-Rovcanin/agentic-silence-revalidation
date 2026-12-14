"""Independent check of the v7 fixed-order scheduling supplement.

Usage: python3 -B schedule_compare.py /path/to/AI-Revalidation-v7
Dependencies: Python 3.10+ and NumPy. No archive code is imported or executed.
Read-only. Print results to standard output. Input comes from schedule/inputs.json
and the supplied machine orders. The plan generator and provenance of the input
instances are outside this audit. Other saved quantities serve as cross-checks.

The matched comparison counts exact plan computations after applying identical
lower and upper bounds, with and without deferring A. These are projected counts,
not elapsed times, costs, model calls or another experiment on human teams.
"""

import argparse
import csv
import json
import platform
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from pathlib import Path

import numpy as np


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def count(mask):
    return int(np.count_nonzero(mask))


def ratio(x, y):
    return f"{100 * x / y:.4f}".replace(".", ",") + "%"


def number(x):
    return f"{x:,}".replace(",", ".")


def completion_times(chains, durations):
    """Kahn propagation over a batch of duration vectors, one per column."""
    edges = [(u, v) for seq in chains for u, v in zip(seq, seq[1:])]
    remaining = set(range(len(durations)))
    ends = np.zeros_like(durations)
    while remaining:
        ready = remaining - {v for _, v in edges}
        check(ready, "Cycle in precedence graph")
        for u in ready:
            ends[u] += durations[u]
            for a, b in edges:
                if a == u:
                    np.maximum(ends[b], ends[u], out=ends[b])
        remaining -= ready
        edges = [(a, b) for a, b in edges if a not in ready]
    return ends.max(axis=0)


def evaluate(folder, name, jobs):
    machine = [m for job in jobs for m, _ in job]
    lengths = np.array([d for job in jobs for _, d in job], dtype=np.int64)
    n = len(lengths)
    check(np.all(lengths > 0), "Positive durations required")
    ids = iter(range(n))
    job_chains = [[next(ids) for _ in job] for job in jobs]
    i, j, x, y = np.array([
        (a, b, p, q) for a, b in combinations(range(n), 2)
        for p, q in product(range(1, 5), repeat=2)
    ]).T
    # Column 0 is the base schedule. For each node, a bonus greater than
    # the sum of all durations forces a longest path through that node.
    # Subtract the bonus to recover its original through-length.
    bonus = int(lengths.sum()) + 1
    times = np.repeat(lengths[:, None], 1 + n + len(i), axis=1)
    times[np.arange(n), 1 + np.arange(n)] += bonus
    times[i, n + 1 + np.arange(len(i))] += x
    times[j, n + 1 + np.arange(len(j))] += y

    with (folder / f"{name}_plans.csv").open(encoding="utf-8", newline="") as file:
        plans = list(csv.DictReader(file))
    groups = defaultdict(list)
    exact, shortcut, unresolved, signatures = {}, {}, {}, {}
    witnesses = {}
    for row in plans:
        key = int(row["id"])
        order = json.loads(row["machine_order"])
        check(key not in signatures, "Duplicate plan id")
        check(len(order) == 1 + max(machine), "Machine count differs")
        for m, chain in enumerate(order):
            check(sorted(chain) == [u for u in range(n) if machine[u] == m],
                  f"Invalid machine order in plan {key}")
        end = completion_times(job_chains + order, times)
        base = int(end[0])
        through = end[1:1 + n] - bonus
        joint = end[1 + n:]
        check(base == int(row["makespan"]) and through.tolist() == json.loads(row["through"]),
              f"Saved base or through profile disagrees for plan {key}")
        low = np.maximum(base, np.maximum(through[i] + x, through[j] + y))
        high = np.maximum(low, np.minimum(through[i], through[j]) + x + y)
        check(np.all((low <= joint) & (joint <= high)), "Bound violation")
        limit = base + np.arange(5)[:, None]
        signatures[key] = (base, tuple(through))
        groups[base].append(key)
        exact[key] = joint <= limit
        shortcut[key] = low <= limit
        unresolved[key] = (low <= limit) & (limit < high)
        answer = (high <= limit) | (unresolved[key] & exact[key])
        check(np.array_equal(answer, exact[key]), "Decision differs after fallback")

        if name == "mini" and key in (2, 12):
            witness = np.repeat(lengths[:, None], 4, axis=1)
            witness[1, [1, 3]] += 2
            witness[7, [2, 3]] += 1
            witnesses[key] = completion_times(job_chains + order, witness).tolist()

    totals = Counter()
    grouped_pairs = defaultdict(list)
    for group in groups.values():
        for h, a in permutations(group, 2):
            grouped_pairs[signatures[h], signatures[a]].append((h, a))
            offer = ~exact[h] & exact[a]
            naive = ~shortcut[h] & shortcut[a]
            h_check = count(unresolved[h])
            a_check = count(unresolved[a])
            required_a_check = count(~exact[h] & unresolved[a])
            totals.update(
                ordered_pairs=1,
                cases=offer.size,
                eligible=count(offer),
                missed=count(offer & ~naive),
                unsafe=count(naive & ~offer),
                wrong_retire=count(shortcut[h] & ~exact[h]),
                policy_disagreements=count((exact[h] != shortcut[h]) | (offer != naive)),
                settled=count(~unresolved[h] & (exact[h] | ~unresolved[a])),
                unbounded_deferred=offer.size + count(~exact[h]),
                bounded_eager=h_check + a_check,
                bounded_deferred=h_check + required_a_check,
                saved=count(exact[h] & unresolved[a]),
            )
    # The best decision given only the ordered pair of profiles, slack and
    # changes chooses the modal exact label in each group on this finite grid.
    for pairs in grouped_pairs.values():
        if len(pairs) < 2:
            continue
        decisions = np.stack([np.where(exact[h], 0, np.where(exact[a], 1, 2))
                              for h, a in pairs])
        modal = np.maximum.reduce([(decisions == label).sum(axis=0) for label in range(3)])
        totals.update(forced_errors=int((len(pairs) - modal).sum()),
                      mixed_cells=count(modal < len(pairs)),
                      mixed_rows=len(pairs) * count(modal < len(pairs)))
    expected = read_json(folder / "summary.json")[name]
    check(len(plans) == expected["acyclic"], "Plan count mismatch")
    check(totals["ordered_pairs"] == expected["ordered_pairs"], "Pair count mismatch")
    for key in ("cases", "eligible", "missed", "unsafe", "wrong_retire", "policy_disagreements"):
        check(totals[key] == expected["2"][key], f"Mismatch for {key}")
    saved = read_json(folder / "information.json")[name]
    for key in ("forced_errors", "mixed_rows", "mixed_cells"):
        check(totals[key] == saved["overall"][key], f"Profile mismatch for {key}")
    if name == "mini":
        check(witnesses == {2: [19, 20, 20, 21], 12: [19, 20, 20, 20]}
              and signatures[2] == signatures[12], "Table S1 mismatch")
    check(totals["bounded_eager"] - totals["bounded_deferred"] == totals["saved"],
          "Inconsistent savings")
    check(totals["settled"] == {"mini": 279427, "ft06": 145744838}[name],
          "Table S2 settled count mismatch")
    return totals, witnesses


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Path to extracted AI-Revalidation-v7")
    args = parser.parse_args()
    schedule = args.archive / "schedule"
    inputs = read_json(schedule / "inputs.json")
    print("Nezavisna provjera dodatka o rasporedima, verzija 7")
    print("Pokretanje  python3 -B schedule_compare.py /putanja/do/AI-Revalidation-v7")
    print(f"Okruženje  Python {platform.python_version()} i NumPy {np.__version__}")
    print("Ulaz su poslovi i sačuvani redoslijedi operacija na mašinama.")
    print("Provjera koristi vlastiti proračun i ne pokreće kod iz arhive.")
    print("Nije ponovljeno generisanje skupa rasporeda.")
    print()
    print("Svaki uređeni par različitih rasporeda s istim početnim trajanjem")
    print("testira se za dva kašnjenja od 1 do 4 i produženje roka od 0 do 4.")
    print("Ako donja granica S prelazi rok, plan pada. Ako gornja granica U")
    print("stane u rok, plan prolazi. Inače treba puni proračun.")
    for name in ("mini", "ft06"):
        t, witnesses = evaluate(schedule / "results", name, inputs[name]["jobs"])
        print(f"\n{name.upper()}    {number(t['ordered_pairs'])} uređenih parova")
        for key, outcomes in witnesses.items():
            print(f"Plan {key}  početno, prvo, drugo, oba kašnjenja    {outcomes}")
        for label, key, denominator in [
            ("Pogrešne odluke uz samo S", "policy_disagreements", "cases"),
            ("Propuštene opravdane ponude uz samo S", "missed", "eligible"),
            ("Neopravdane ponude uz samo S među svim odlukama", "unsafe", "cases"),
            ("Odluke riješene granicama uz odgodu", "settled", "cases"),
            ("Najmanji broj grešaka iz pojedinačnih profila", "forced_errors", "cases"),
        ]:
            a, b = t[key], t[denominator]
            print(f"{label}    {number(a)} / {number(b)}    {ratio(a, b)}")
        print("Puni proračuni rasporeda                   Oba odmah       A tek kad H padne")
        for label, eager, deferred in [
            ("Bez granica", 2 * t["cases"], t["unbounded_deferred"]),
            ("Uz iste granice S i U", t["bounded_eager"], t["bounded_deferred"]),
        ]:
            print(f"{label:<37} {number(eager):>14} {number(deferred):>22}")
        print(f"Dodatna ušteda odgode uz S i U    {number(t['saved'])} / "
              f"{number(t['bounded_eager'])}    {ratio(t['saved'], t['bounded_eager'])}")
    print("\nTabele S1 i S2 i uključeni brojevi iz summary.json i information.json su potvrđeni.")
    print("Upareno poređenje je izvedeno za ovu provjeru. Ušteda broji slučajeve")
    print("u kojima H prolazi, a granice same ne bi riješile provjeru A.")
    print("Jedna odluka može tražiti dva puna proračuna. Brojevi su vezani za ove")
    print("mreže i ne mjere vrijeme odziva, pozive modela, cijenu ili korist za tim.")
    print("Minimum grešaka važi na ovoj mreži ako se mogu koristiti samo profili")
    print("oba plana, rok i promjene. Identitet i struktura plana nisu dostupni.")


if __name__ == "__main__":
    main()
