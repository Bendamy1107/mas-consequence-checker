"""Verify every property under every attack scenario and mitigation set.

Usage:
    python run_experiments.py            # print results and write results/results.md
"""

from __future__ import annotations

from itertools import combinations
from pathlib import Path

from mascheck import PROPERTIES, Config, check
from mascheck.model import AGENTS, explain

MITIGATION_SETS = {
    "none": {},
    "interlock": {"interlock": True},
    "redundant sensor": {"redundant_sensor": True},
    "redundant sensor + independent alarm": {"redundant_sensor": True, "independent_alarm": True},
    "high + low interlocks": {"interlock": True, "low_interlock": True},
    "all four": {"interlock": True, "redundant_sensor": True, "independent_alarm": True, "low_interlock": True},
}


def attack_scenarios():
    yield frozenset()
    for k in (1, 2, 3):
        for combo in combinations(AGENTS, k):
            yield frozenset(combo)


def cell(result) -> str:
    return "holds" if result.holds else f"VIOLATED ({result.steps_to_harm} steps)"


def main() -> None:
    lines = ["# Results", "",
             "Each cell shows whether the property holds. A violation shows the length of the shortest "
             "consequence pathway, in time steps from the start of the attack to the harmful state.", ""]

    for mit_name, mit in MITIGATION_SETS.items():
        lines += [f"## Mitigations: {mit_name}", "",
                  "| Compromised agents | P1 no overflow | P2 no silent overflow | P3 no loss of supply |",
                  "| --- | --- | --- | --- |"]
        for attack in attack_scenarios():
            cfg = Config(compromised=attack, **mit)
            results = [check(cfg, p) for p in PROPERTIES]
            name = " + ".join(sorted(attack)) or "none (normal operation)"
            lines.append(f"| {name} | " + " | ".join(cell(r) for r in results) + " |")
        lines.append("")

    lines += ["## Example consequence pathways", ""]
    examples = [
        ("Compromised sensor, no mitigations, P2 (silent overflow)", Config(compromised=frozenset({"sensor"})), "P2"),
        ("Compromised controller, no mitigations, P1 (overflow despite alarm)", Config(compromised=frozenset({"controller"})), "P1"),
        ("Compromised sensor, interlock only, P3 (loss of supply)", Config(compromised=frozenset({"sensor"}), interlock=True), "P3"),
    ]
    for title, cfg, prop in examples:
        r = check(cfg, prop)
        lines += [f"### {title}", "", "```"]
        for i, rec in enumerate(r.pathway or [], start=1):
            lines += explain(i, rec)
        lines += ["```", ""]

    text = "\n".join(lines)
    print(text)
    out = Path(__file__).parent / "results" / "results.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text(text)


if __name__ == "__main__":
    main()
