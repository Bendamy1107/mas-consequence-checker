# mas-consequence-checker

**Verifying security properties and attack-consequence pathways in a multi-agent cyber-physical system.**

A small, self-contained explicit-state model checker written in Python (standard library only). It models a water-storage process as a set of interacting agents, lets an attacker compromise any of them, and exhaustively checks whether the attack can lead to physical harm. Every violation comes with a *consequence pathway*: the shortest sequence of agent actions that carries the attack from the compromised component to the harmful outcome.

This is a prototype I built while preparing my MSc Cybersecurity dissertation at the University of Aberdeen, which applies formal verification to security properties of multi-agent systems.

## Why this matters

In industrial control systems, the question is not only *can an attacker get in?* but *what harm follows if they do, and how does it spread?* A compromised sensor, controller or alarm system rarely causes harm on its own; harm emerges from how the agents interact. Exhaustive state-space exploration finds those interaction paths, including subtle ones a tester might miss, and lets designers compare mitigations before a system is built.

## The model

| Agent | Honest behaviour | When compromised |
| --- | --- | --- |
| Sensor | Reports the true tank level | Reports any value the attacker chooses |
| Controller | Opens the inflow valve at reading ≤ 3, closes it at ≥ 8 | Opens or closes the valve at will |
| Supervisor (SCADA) | Raises a high-level alarm at reading ≥ 9 | Suppresses the alarm |
| Operator | Stops the inflow one step after an alarm appears | (not attackable in this model) |
| Plant | Open valve adds 2 units; demand removes 1 per step; overflow at 10 | — |

Optional mitigations:

- **M1 high-level interlock:** an independent switch closes the valve when the *true* level reaches 9.
- **M2 redundant sensor:** the controller uses the higher of two independent readings.
- **M3 independent alarm:** the supervisor reads the second sensor instead of the first.
- **M4 low-level interlock:** an independent switch opens the valve when the true level falls to 1.

## Properties

All three are safety properties (a bad state must never be reachable):

| ID | Property | Temporal logic |
| --- | --- | --- |
| P1 | No overflow | AG ¬(level ≥ 10) |
| P2 | No silent overflow (overflow without any alarm) | AG ¬(overflow ∧ ¬alarm_seen) |
| P3 | No loss of supply (empty tank) | AG ¬(level = 0) |

## Key findings

Full tables are in [`results/results.md`](results/results.md).

1. **A compromised sensor alone causes a silent overflow in 5 steps.** The controller and the alarm both trust the same sensor, so a single spoofed value defeats control and detection at once.
2. **A compromised controller causes an overflow even though the alarm fires.** The one-step operator response is too slow, which shows how human response time is part of the consequence pathway.
3. **A compromised supervisor alone causes no physical harm**, so not every compromise needs the same priority.
4. **The high-level interlock blocks every overflow, but not loss of supply.** The checker found a stealthy attack against it: the sensor reports a plausible value (4) inside the controller's normal band, so the valve stays closed until the tank runs dry.
5. **Independent interlocks at both ends make all three properties hold, even with every software agent compromised.** Mitigations chosen by the consequence they prevent outperform mitigations added to individual components.

## Run it

Requires Python 3.10 or later. No external packages.

```bash
python run_experiments.py         # verify all scenarios and write results/results.md
python -m unittest -v             # run the tests
```

## Limitations and next steps

- The plant is deliberately small (11 levels, one tank) so that every state can be explored and every result explained.
- Properties are checked as reachability of bad states; liveness and timed properties (for example "the alarm is raised within *k* steps") are a natural extension.
- Next step: re-express the model in a dedicated tool, such as PRISM for probabilistic attack behaviour or MCMAS for multi-agent and epistemic properties, and scale it to a multi-stage process based on a public testbed such as SWaT.

## References

- C. Baier and J.-P. Katoen. *Principles of Model Checking.* MIT Press, 2008.
- A. Lomuscio, H. Qu and F. Raimondi. MCMAS: an open-source model checker for the verification of multi-agent systems. *International Journal on Software Tools for Technology Transfer*, 19, 2017.
- A. P. Mathur and N. O. Tippenhauer. SWaT: a water treatment testbed for research and training on ICS security. *CySWater*, 2016.
- J. Jaskolka and J. Villasenor. An approach for identifying and analyzing implicit interactions in distributed systems. *IEEE Transactions on Reliability*, 66(2), 2017.

## Author

Benedict Ekene Okafor, MSc Cybersecurity, University of Aberdeen. Released under the MIT Licence.
